#!/usr/bin/env python3
"""
signal_adapter.py - read new messages from one Signal Desktop chat.

macOS only for the native path. The reading part works anywhere on an
already-decrypted copy of the database (--plaintext-db).

Contract: a cursor goes in, normalized records and a new cursor come out.
Nothing is stored here; the caller keeps the cursor.

Usage:
    # Native (macOS): decrypt a snapshot of the Signal database and read a chat.
    # Disappearing messages are printed without their text unless
    # --include-disappearing is given.
    python3 signal_adapter.py --conversation-id ID --since-cursor 0 --out tail.jsonl

    # Read an already-decrypted copy (skips Keychain and sqlcipher)
    python3 signal_adapter.py --plaintext-db plain.sqlite --conversation "a group"

    # Self-test on a synthetic database (runs anywhere)
    python3 signal_adapter.py --self-test

Cursor: --since-cursor is sent_at in milliseconds (0 = from the start);
--since-msgid breaks ties between messages sent in the same millisecond.

Native steps (verify on your Mac):
    - The database key is stored encrypted in Signal's config.json. Its
      password is the Keychain item "Signal Safe Storage". The scheme is the
      one Chromium-based apps use on macOS ("safe storage"): PBKDF2-HMAC-SHA1
      with salt "saltysalt" and 1003 rounds gives a 16-byte AES-128-CBC key;
      the IV is 16 spaces; the ciphertext starts with "v10" or "v11".
    - The sqlcipher command-line tool exports a plain copy of the database.
      That copy lives in a temp folder which is removed before this module
      returns, on success, on error and on SIGTERM / SIGHUP. Leftovers from a
      hard stop (kill -9, power loss) are removed at the start of the next
      run. The caller gets an in-memory copy.
    - Column names change between Signal versions; all SQL that depends on
      them is in resolve_conversation_id(), build_sender_lookup() and
      read_messages().
"""

import argparse
import binascii
import contextlib
import hashlib
import json
import os
import re
import shutil
import signal
import sqlite3
import stat
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

# ---------------------------------------------------------------------------
# Defaults

SIGNAL_DIR = Path.home() / "Library" / "Application Support" / "Signal"
URL_RE = re.compile(r"https?://[^\s<>\"')\]]+", re.IGNORECASE)
KEYCHAIN_SERVICE = "Signal Safe Storage"
KEYCHAIN_ACCOUNT = "Signal Key"
SQLCIPHER_EXTRA_DIRS = ("/opt/homebrew/bin", "/usr/local/bin")
TEMP_PREFIX = "signal-snap-"
STALE_TEMP_SECONDS = 10 * 60  # older leftover temp folders are removed at the next run
MESSAGE_TYPES = ("incoming", "outgoing")  # other rows are group or timer changes, calls

# Columns read from `messages`; a column missing in an older database reads as NULL.
MESSAGE_COLUMNS = ("id", "sent_at", "conversationId", "json", "body", "type",
                   "sourceServiceId", "expireTimer", "expirationStartTimestamp",
                   "hasAttachments")
REQUIRED_MESSAGE_COLUMNS = ("id", "sent_at", "conversationId")


# ---------------------------------------------------------------------------
# Normalization (works on any database backend; fully testable)

def extract_links(text):
    """URLs in a message body, in order, without duplicates or trailing punctuation."""
    if not text:
        return []
    seen = []
    for m in URL_RE.findall(text):
        url = m.rstrip(".,;:!?")
        if url not in seen:
            seen.append(url)
    return seen


def _attachments_from_json(msg):
    out = []
    for a in (msg.get("attachments") or []):
        if not isinstance(a, dict):
            continue
        out.append({
            "file_name": a.get("fileName") or a.get("file_name"),
            "content_type": a.get("contentType") or a.get("content_type"),
            "path": a.get("path"),
        })
    return out


def normalize(row, conversation_name, sender_lookup=None):
    """Turn one messages row into a record dict.

    row = (id, sent_at, conversationId, json, body, type, sourceServiceId,
           expireTimer, expirationStartTimestamp, hasAttachments); a shorter
    row (first four only) is accepted for very old databases.

    Dedicated columns win over the JSON blob; the blob is the fallback.
    """
    row = tuple(row) + (None,) * (10 - len(row))
    (msg_id, sent_at, _conv_id, json_text, body_col, type_col,
     src_col, timer_col, _exp_start_col, has_att_col) = row[:10]

    try:
        msg = json.loads(json_text) if json_text else {}
    except (ValueError, TypeError):
        msg = {}
    if not isinstance(msg, dict):
        msg = {}

    body = body_col or msg.get("body") or ""

    msg_type = type_col or msg.get("type")
    if msg_type == "outgoing":
        sender = "self"
    else:
        sid = (src_col or msg.get("sourceServiceId") or msg.get("sourceUuid")
               or msg.get("source"))
        sender = (sender_lookup or {}).get(sid) if sid else None
        sender = sender or sid or "unknown"

    # A message disappears only when it has a timer. Signal also stamps an
    # expiration start on some outgoing rows without a timer; that alone does
    # not make a message disappearing.
    timer = timer_col or msg.get("expireTimer") or 0

    attachments = _attachments_from_json(msg)
    has_attachments = bool(has_att_col) or bool(attachments)

    return {
        "msg_id": str(msg_id),
        "sent_at": int(sent_at) if sent_at is not None else 0,
        "sender": sender,
        "conversation": conversation_name,
        "body": body,
        "links": extract_links(body),
        "attachments": attachments,
        "has_attachments": has_attachments,
        "expires": bool(timer),
        "expire_timer": int(timer) if timer else None,
    }


def high_water_mark(records, fallback):
    if not records:
        return fallback
    last = records[-1]
    return {"sent_at": last["sent_at"], "msg_id": last["msg_id"]}


# ---------------------------------------------------------------------------
# Read path (standard sqlite3; works on any plain copy)

def table_columns(conn, table):
    try:
        return [r[1] for r in conn.execute("PRAGMA table_info(%s)" % table)]
    except sqlite3.DatabaseError:
        return []


def resolve_conversation_id(conn, conversation_name):
    """Find a conversation id by stored name. Depends on the Signal schema."""
    if not conversation_name:
        return None
    cols = table_columns(conn, "conversations")
    for col in ("name", "profileName"):
        if col not in cols:
            continue
        hit = conn.execute("SELECT id FROM conversations WHERE %s = ?" % col,
                           (conversation_name,)).fetchone()
        if hit:
            return hit[0]
    return None


def build_sender_lookup(conn):
    """serviceId or id -> display label, best effort. Safe if the schema differs."""
    lookup = {}
    cols = table_columns(conn, "conversations")
    rows = []
    wanted = ("id", "serviceId", "name", "profileName", "e164")
    if "id" in cols and any(c in cols for c in wanted[1:]):
        sel = ", ".join(c if c in cols else "NULL" for c in wanted)
        rows = conn.execute("SELECT %s FROM conversations" % sel).fetchall()
    elif "id" in cols and "json" in cols:
        for cid, j in conn.execute("SELECT id, json FROM conversations").fetchall():
            try:
                d = json.loads(j) if j else {}
            except ValueError:
                d = {}
            rows.append((cid, d.get("serviceId") or d.get("uuid"),
                         d.get("name"), d.get("profileName"), d.get("e164")))
    for cid, sid, name, profile, e164 in rows:
        label = name or profile or e164 or cid
        if sid:
            lookup[sid] = label
        if cid:
            lookup[cid] = label
    return lookup


def read_messages(conn, conversation_name, cursor, conversation_id=None):
    """Return (records, new_high_water_mark) for messages after `cursor`.

    With conversation_id the chat is selected directly (needed for chats whose
    name does not resolve, such as the chat with yourself); otherwise the chat is
    found by its stored name. Only incoming and outgoing messages are read
    (group changes, timer changes and call rows are skipped).

    Known gap: the cursor is the sender's sent_at time. A message that reaches
    Signal Desktop after a run but carries an older sent_at is not read.
    """
    conv_id = conversation_id or resolve_conversation_id(conn, conversation_name)
    if conversation_id and "id" in table_columns(conn, "conversations"):
        if conn.execute("SELECT 1 FROM conversations WHERE id = ?",
                        (conversation_id,)).fetchone() is None:
            conv_id = None  # a mistyped id would otherwise look like a quiet chat
    if conv_id is None:
        raise SystemExit("conversation not found (check conversation_id or "
                         "conversation in the stream state note)")
    cols = table_columns(conn, "messages")
    missing = [c for c in REQUIRED_MESSAGE_COLUMNS if c not in cols]
    if missing:
        raise SystemExit("messages table lacks required column(s): %s"
                         % ", ".join(missing))
    sel = ", ".join(c if c in cols else "NULL" for c in MESSAGE_COLUMNS)
    sender_lookup = build_sender_lookup(conn)
    sent_at = int(cursor.get("sent_at") or 0)
    msg_id = str(cursor.get("msg_id") or "")
    type_filter = ""
    if "type" in cols:
        type_filter = " AND (type IS NULL OR type IN (%s))" % ", ".join(
            "'%s'" % t for t in MESSAGE_TYPES)
    rows = conn.execute(
        "SELECT " + sel + " FROM messages "
        "WHERE conversationId = ? AND (sent_at > ? OR (sent_at = ? AND id > ?))"
        + type_filter + " ORDER BY sent_at ASC, id ASC",
        (conv_id, sent_at, sent_at, msg_id)).fetchall()
    records = [normalize(r, conversation_name, sender_lookup) for r in rows]
    return records, high_water_mark(records, {"sent_at": sent_at, "msg_id": msg_id})


# ---------------------------------------------------------------------------
# Native decrypt (macOS only)

class StopSignal(BaseException):
    """Raised by the SIGTERM / SIGHUP handler. Not an Exception and not a
    SystemExit, so per-stream error handling does not swallow it; `finally`
    blocks run on the way out. `code` is the usual 128 + signal number."""

    def __init__(self, code):
        BaseException.__init__(self, code)
        self.code = code


STOP_SIGNALS = tuple(getattr(signal, n) for n in ("SIGTERM", "SIGHUP")
                     if hasattr(signal, n))


@contextlib.contextmanager
def exit_on_signals():
    """While active, SIGTERM and SIGHUP raise StopSignal (launchd sends SIGTERM
    at logout, shutdown and bootout; by default Python would stop without
    running `finally`). Yields a state dict: set state["cleanup"] = True while
    cleaning up, and a signal arriving then is kept in state["pending"]."""
    state = {"cleanup": False, "pending": None}
    if threading.current_thread() is not threading.main_thread():
        yield state
        return

    def handler(signum, frame):
        if state["cleanup"]:
            state["pending"] = signum
            return
        raise StopSignal(128 + signum)

    old = {}
    for sig in STOP_SIGNALS:
        try:
            old[sig] = signal.signal(sig, handler)
        except (ValueError, OSError):
            pass
    try:
        yield state
    finally:
        for sig, h in old.items():
            signal.signal(sig, h)


def leftover_temp(tmp_root=None):
    """Names of temp folders this tool made that are still there."""
    root = tmp_root or tempfile.gettempdir()
    try:
        names = os.listdir(root)
    except OSError:
        return []
    return sorted(n for n in names if n.startswith(TEMP_PREFIX)
                  and os.path.isdir(os.path.join(root, n))
                  and not os.path.islink(os.path.join(root, n)))


def sweep_stale_temp(tmp_root=None, max_age=STALE_TEMP_SECONDS):
    """Remove this tool's temp folders older than max_age seconds, owned by
    this user (left by kill -9 or power loss). Returns how many were removed."""
    root = tmp_root or tempfile.gettempdir()
    uid = os.getuid() if hasattr(os, "getuid") else None
    now = time.time()
    removed = 0
    for name in leftover_temp(root):
        path = os.path.join(root, name)
        try:
            st = os.lstat(path)
        except OSError:
            continue
        if not stat.S_ISDIR(st.st_mode):
            continue
        if uid is not None and st.st_uid != uid:
            continue
        if now - st.st_mtime < max_age:
            continue
        shutil.rmtree(path, ignore_errors=True)
        removed += 1
    return removed


def require_macos():
    if sys.platform != "darwin":
        raise SystemExit("the native Signal read is built for macOS only; on other "
                         "systems use --plaintext-db with a decrypted copy")


def find_sqlcipher():
    """Path to the sqlcipher tool, or None. Looks on PATH, then in Homebrew folders."""
    hit = shutil.which("sqlcipher")
    if hit:
        return hit
    for d in SQLCIPHER_EXTRA_DIRS:
        p = Path(d) / "sqlcipher"
        if p.exists():
            return str(p)
    return None


def keychain_secret():
    """The Signal Safe Storage password from the macOS Keychain. Never printed."""
    out = subprocess.run(
        ["security", "find-generic-password", "-s", KEYCHAIN_SERVICE,
         "-a", KEYCHAIN_ACCOUNT, "-w"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
    if out.returncode != 0:
        raise SystemExit("could not read the Keychain item '%s' (run once by hand "
                         "and choose Always Allow)" % KEYCHAIN_SERVICE)
    return out.stdout.strip()


def _aes_cbc_decrypt(key, iv, data):
    try:
        from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    except ImportError:
        raise SystemExit("the Python package 'cryptography' is missing: install it "
                         "for this Python (%s -m pip install cryptography)"
                         % sys.executable)
    dec = Cipher(algorithms.AES(key), modes.CBC(iv)).decryptor()
    return dec.update(data) + dec.finalize()


def decrypt_config_key(encrypted_hex, password):
    """Decrypt Signal's encryptedKey with the safe-storage scheme -> key text."""
    blob = binascii.unhexlify(encrypted_hex)
    if blob[:3] not in (b"v10", b"v11"):
        raise SystemExit("unknown encryptedKey format in config.json")
    aes_key = hashlib.pbkdf2_hmac("sha1", password.encode("utf-8"), b"saltysalt",
                                  1003, dklen=16)
    fail = "could not decrypt the database key (wrong Keychain item?)"
    if len(blob) < 19 or (len(blob) - 3) % 16:
        raise SystemExit(fail)
    plain = _aes_cbc_decrypt(aes_key, b" " * 16, blob[3:])
    pad = plain[-1] if plain else 0
    if not 1 <= pad <= 16 or plain[-pad:] != bytes([pad]) * pad:
        raise SystemExit(fail)
    try:
        key = plain[:-pad].decode("ascii")
    except UnicodeDecodeError:
        raise SystemExit(fail)
    if not re.match(r"^[0-9A-Fa-f]+$", key):
        raise SystemExit(fail)
    return key


def derive_db_key(signal_dir=SIGNAL_DIR, password_source=None):
    """Return the hex SQLCipher key for the Signal database."""
    config = json.loads((Path(signal_dir) / "config.json").read_text(encoding="utf-8"))
    enc = config.get("encryptedKey")
    if not enc:
        if config.get("key"):  # older Signal builds stored the key in the clear
            return config["key"]
        raise SystemExit("no encryptedKey or key in Signal's config.json")
    password = (password_source or keychain_secret)()
    return decrypt_config_key(enc, password)


def snapshot_db(signal_dir, dest_dir):
    """Copy db.sqlite (and its -wal / -shm files) so we read a snapshot."""
    src = Path(signal_dir) / "sql" / "db.sqlite"
    if not src.exists():
        raise SystemExit("Signal database not found under the Signal data folder")
    for suffix in ("", "-wal", "-shm"):
        p = src.with_name(src.name + suffix)
        if p.exists():
            shutil.copy2(str(p), str(Path(dest_dir) / p.name))
    return Path(dest_dir) / src.name


def decrypt_to_plaintext(encrypted_db, key_hex, dest):
    """Use the sqlcipher tool to export a plain copy at `dest`."""
    tool = find_sqlcipher()
    if not tool:
        raise SystemExit("sqlcipher not found (brew install sqlcipher)")
    if not re.match(r"^[0-9A-Fa-f]+$", key_hex or ""):
        raise SystemExit("database key has an unexpected format")
    script = ("PRAGMA key = \"x'%s'\";\n"
              "ATTACH DATABASE '%s' AS plaintext KEY '';\n"
              "SELECT sqlcipher_export('plaintext');\n"
              "DETACH DATABASE plaintext;\n") % (key_hex, str(dest).replace("'", "''"))
    # -bail: stop at the first error; -init: do not read the user's ~/.sqliterc
    proc = subprocess.run([tool, "-bail", "-init", os.devnull, str(encrypted_db)],
                          input=script, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          universal_newlines=True)
    if proc.returncode != 0 or not Path(dest).exists():
        raise SystemExit("sqlcipher export failed (exit %d)" % proc.returncode)
    check = sqlite3.connect(str(dest))
    try:
        has = check.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' "
                            "AND name = 'messages'").fetchone()
    except sqlite3.DatabaseError:
        has = None
    finally:
        check.close()
    if not has:
        raise SystemExit("decrypt produced no messages table (wrong key?)")
    return dest


def open_native(signal_dir=SIGNAL_DIR, key_hex=None):
    """Decrypt a snapshot and return an in-memory sqlite3 connection to it.

    The snapshot and the decrypted copy live in one temp folder, which is
    removed on success, on error and on SIGTERM / SIGHUP. Old leftovers of
    this tool are swept first. key_hex skips the Keychain read when the
    caller already has the key.
    """
    require_macos()
    sweep_stale_temp()
    with exit_on_signals() as st:
        tmp_dir = None
        try:
            tmp_dir = Path(tempfile.mkdtemp(prefix=TEMP_PREFIX))
            snap = snapshot_db(signal_dir, tmp_dir)
            key = key_hex or derive_db_key(signal_dir)
            plain = tmp_dir / "plain.sqlite"
            decrypt_to_plaintext(snap, key, plain)
            disk = sqlite3.connect(str(plain))
            try:
                mem = sqlite3.connect(":memory:")
                disk.backup(mem)
            finally:
                disk.close()
        except BaseException:
            st["cleanup"] = True
            if tmp_dir is not None:
                shutil.rmtree(str(tmp_dir), ignore_errors=True)
            raise
        st["cleanup"] = True
        shutil.rmtree(str(tmp_dir), ignore_errors=True)
        if st["pending"]:
            mem.close()
            raise StopSignal(128 + st["pending"])
        return mem


def open_db(plaintext_db=None, signal_dir=SIGNAL_DIR):
    """A connection to a plain copy (testing, other systems) or the native path.
    A plain copy is opened read-only and must exist."""
    if plaintext_db:
        p = Path(plaintext_db).expanduser()
        if not p.is_file():
            raise SystemExit("plain database file not found")
        return sqlite3.connect(p.resolve().as_uri() + "?mode=ro", uri=True)
    return open_native(signal_dir)


# ---------------------------------------------------------------------------
# Self-test (synthetic database; runs anywhere)

def make_fixture(path):
    """A small synthetic Signal-shaped database. Role words only, no real data."""
    conn = sqlite3.connect(str(path))
    c = conn.cursor()
    c.execute("CREATE TABLE conversations "
              "(id TEXT, name TEXT, profileName TEXT, serviceId TEXT, e164 TEXT, type TEXT)")
    c.execute("CREATE TABLE messages "
              "(id TEXT, sent_at INTEGER, conversationId TEXT, json TEXT, "
              "body TEXT, type TEXT, sourceServiceId TEXT, "
              "expireTimer INTEGER, expirationStartTimestamp INTEGER, "
              "hasAttachments INTEGER)")
    c.executemany("INSERT INTO conversations VALUES (?,?,?,?,?,?)", [
        ("conv-group-1", "group-1", None, None, None, "group"),
        ("conv-contact-1", "contact-1", "contact-1 profile", "svc-contact-1",
         "TEST-PHONE-1", "private"),
    ])

    def row(mid, sent_at, conv, body, mtype="incoming", source="svc-contact-1",
            attachments=None, expire_timer=None, exp_start=None, has_att=None):
        j = {"id": mid, "attachments": attachments or []}
        return (mid, sent_at, conv, json.dumps(j), body, mtype, source,
                expire_timer, exp_start, has_att)

    c.executemany("INSERT INTO messages VALUES (?,?,?,?,?,?,?,?,?,?)", [
        row("m1", 1000, "conv-group-1", "test message one"),
        row("m2", 2000, "conv-group-1",
            "see https://example.com/a and https://example.com/b."),
        row("m3", 2000, "conv-group-1", "same millisecond tiebreak", "outgoing", None),
        row("m4", 3000, "conv-group-1", "file attached", "incoming", "svc-contact-1",
            [{"fileName": "f.jpg", "contentType": "image/jpeg", "path": "aa/f"}], has_att=1),
        row("m5", 4000, "conv-group-1", "timed message https://example.com/timed",
            expire_timer=604800),
        row("m6", 4500, "conv-group-1", "outgoing with a bare start stamp",
            "outgoing", None, exp_start=1234567890),
        row("n1", 4200, "conv-group-1", "", "timer-notification", None),
        row("x1", 5000, "conv-contact-1", "other chat, must be excluded"),
    ])
    conn.commit()
    return conn


def self_test():
    tmp = tempfile.mkdtemp(prefix="signal-selftest-")
    checks = []

    def check(name, cond):
        checks.append(bool(cond))
        print("  [%s] %s" % ("PASS" if cond else "FAIL", name))

    try:
        conn = make_fixture(Path(tmp) / "plain.sqlite")
        recs, hwm = read_messages(conn, "group-1", {"sent_at": 0, "msg_id": ""})
        ids = [r["msg_id"] for r in recs]
        check("full tail in order, other chat excluded",
              ids == ["m1", "m2", "m3", "m4", "m5", "m6"])
        check("links extracted, trailing punctuation stripped",
              recs[1]["links"] == ["https://example.com/a", "https://example.com/b"])
        check("outgoing sender is self", recs[2]["sender"] == "self")
        check("incoming sender resolved", recs[0]["sender"] == "contact-1")
        check("attachment flagged", recs[3]["has_attachments"] is True
              and recs[0]["has_attachments"] is False)
        check("high-water mark", hwm == {"sent_at": 4500, "msg_id": "m6"})
        check("timer marks a disappearing message",
              recs[4]["expires"] is True and recs[4]["expire_timer"] == 604800)
        check("no timer, not disappearing",
              recs[0]["expires"] is False and recs[0]["expire_timer"] is None)
        check("start stamp alone is not disappearing", recs[5]["expires"] is False)
        recs2, hwm2 = read_messages(conn, "group-1", hwm)
        check("re-read past the mark is empty", recs2 == [] and hwm2 == hwm)
        recs3, _ = read_messages(conn, "group-1", {"sent_at": 2000, "msg_id": "m2"})
        check("same-millisecond tiebreak",
              [r["msg_id"] for r in recs3] == ["m3", "m4", "m5", "m6"])
        recs4, _ = read_messages(conn, "", {"sent_at": 0, "msg_id": ""},
                                 conversation_id="conv-group-1")
        check("select by id ignores the name", len(recs4) == 6)
        check("non-message rows skipped", "n1" not in ids)
        conn.close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    passed = sum(1 for c in checks if c)
    ok = passed == len(checks)
    print("\n%s: %d/%d" % ("ALL PASS" if ok else "FAILURES", passed, len(checks)))
    return 0 if ok else 1


# ---------------------------------------------------------------------------
# CLI

def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Read new messages from one Signal Desktop chat (macOS; "
                    "--plaintext-db works anywhere).")
    ap.add_argument("--conversation", help="exact stored chat name")
    ap.add_argument("--conversation-id", help="chat id (see signal_find_conversations.py)")
    ap.add_argument("--since-cursor", type=int, default=0, help="sent_at in ms (0 = start)")
    ap.add_argument("--since-msgid", default="", help="same-millisecond tiebreak id")
    ap.add_argument("--plaintext-db", help="read an already-decrypted sqlite copy")
    ap.add_argument("--signal-dir", default=str(SIGNAL_DIR), help="Signal Desktop data folder")
    ap.add_argument("--out", help="write records as JSON lines (default: stdout)")
    ap.add_argument("--include-disappearing", action="store_true",
                    help="also print the text of disappearing messages")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)

    if args.self_test:
        return self_test()
    if not args.conversation and not args.conversation_id:
        ap.error("--conversation or --conversation-id is required (or --self-test)")

    cursor = {"sent_at": args.since_cursor, "msg_id": args.since_msgid}
    try:
        conn = open_db(args.plaintext_db, Path(args.signal_dir))
    except StopSignal as e:
        return e.code
    try:
        records, hwm = read_messages(conn, args.conversation or "", cursor,
                                     conversation_id=args.conversation_id)
    finally:
        conn.close()
    if not args.include_disappearing:
        for r in records:
            if r["expires"]:
                r["body"], r["links"], r["attachments"] = "", [], []

    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            for r in records:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    else:
        for r in records:
            print(json.dumps(r, ensure_ascii=False))
    print("# %d record(s); new_high_water_mark=%s" % (len(records), json.dumps(hwm)),
          file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
