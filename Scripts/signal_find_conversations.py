#!/usr/bin/env python3
"""
signal_find_conversations.py - find a Signal chat's id by a loose name match.

Read-only. For each hit it prints ONLY: conversation id, type, message count,
first and last message date, and the stored name of group chats. It prints no
message text, no member names, no phone numbers, and hides the stored name of
one-to-one chats (that name is a contact's name). Use the id with
`signal_ingest.py --init --conversation-id ID`.

macOS only for the native path (Keychain + sqlcipher, like signal_adapter.py).
The decrypted copy is held in memory; no plain copy stays on disk (see
signal_adapter.open_native for stop signals and leftovers).

Usage:
    python3 signal_find_conversations.py "part of a group name" "another"
    python3 signal_find_conversations.py --plaintext-db plain.sqlite "a group"
    python3 signal_find_conversations.py --self-test

Match rule: lowercase, keep only letters and digits, then a substring match on
the `name` and `profileName` columns, so case, spaces, punctuation and emoji do
not matter. Group chats are listed first.
"""
import argparse
import re
import shutil
import sqlite3
import sys
import tempfile
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True  # write nothing beside the script (no __pycache__)
sys.path.insert(0, str(HERE))


def norm(s):
    return re.sub(r"[^0-9a-z]", "", (s or "").lower())


def columns(conn, table):
    return {r[1] for r in conn.execute("PRAGMA table_info(%s)" % table)}


def find(conn, terms):
    cols = columns(conn, "conversations")
    name_cols = [c for c in ("name", "profileName") if c in cols]
    type_col = "type" if "type" in cols else None
    sel = ", ".join(["id"] + name_cols + ([type_col] if type_col else []))
    convs = conn.execute("SELECT %s FROM conversations" % sel).fetchall()
    out = []
    for term in terms:
        t = norm(term)
        if not t:
            out.append((term, None))
            continue
        hits = []
        for row in convs:
            cid = row[0]
            names = [row[1 + i] for i in range(len(name_cols))]
            ctype = row[1 + len(name_cols)] if type_col else ""
            if any(t in norm(n) for n in names if n):
                stored = next((n for n in names if n), "")
                n, lo, hi = conn.execute(
                    "SELECT COUNT(*), MIN(sent_at), MAX(sent_at) FROM messages "
                    "WHERE conversationId = ?", (cid,)).fetchone()
                hits.append((0 if ctype == "group" else 1, str(cid), stored,
                             ctype or "", n, lo, hi))
        hits.sort()
        out.append((term, hits))
    return out


def day(ms):
    return datetime.fromtimestamp(ms / 1000).strftime("%Y-%m-%d") if ms else "-"


def report(results):
    lines = []
    for term, hits in results:
        if hits is None:
            lines.append("== %r: WARNING - no letters or digits left after cleanup; "
                         "not searched" % term)
            continue
        lines.append("== %r: %d hit(s)" % (term, len(hits)))
        for _, cid, stored, ctype, n, lo, hi in hits:
            name = ("name=%r" % stored) if ctype == "group" else "name=<private, hidden>"
            lines.append("  id=%s  type=%s  messages=%d  first=%s  last=%s  %s"
                         % (cid, ctype or "?", n, day(lo), day(hi), name))
    return "\n".join(lines)


def open_readonly(path):
    return sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True)


def self_test():
    tmp = Path(tempfile.mkdtemp(prefix="signal-find-test-"))
    ok = True

    def check(name, cond):
        nonlocal ok
        print(("PASS " if cond else "FAIL ") + name)
        ok = ok and bool(cond)

    try:
        db = tmp / "t.sqlite"
        c = sqlite3.connect(str(db))
        c.execute("CREATE TABLE conversations (id TEXT, name TEXT, profileName TEXT, type TEXT)")
        c.execute("CREATE TABLE messages (id TEXT, conversationId TEXT, sent_at INTEGER, body TEXT)")
        c.executemany("INSERT INTO conversations VALUES (?,?,?,?)", [
            ("g1", "Test Group One \U0001F331", None, "group"),
            ("g2", "test-group-two", None, "group"),
            ("p1", None, "Test Group Two Contact", "private"),
            ("g3", None, None, "group"),
        ])
        c.executemany("INSERT INTO messages VALUES (?,?,?,?)", [
            ("m1", "g1", 1704067200000, "SECRET TEXT"),
            ("m2", "g1", 1735689600000, "SECRET TEXT"),
        ])
        c.commit()
        c.close()
        conn = open_readonly(db)
        text = report(find(conn, ["test group one", "Test Group Two", "nothing here"]))
        check("emoji, case and space do not matter", "id=g1" in text and "messages=2" in text)
        check("punctuation does not matter", "id=g2" in text)
        check("group listed before private", text.index("id=g2") < text.index("id=p1"))
        check("no-hit term reported", "'nothing here': 0 hit(s)" in text)
        check("unnamed chat not matched", "id=g3" not in text)
        check("no message text printed", "SECRET" not in text)
        check("private chat name hidden",
              "Test Group Two Contact" not in text and "<private, hidden>" in text)
        check("empty term warned", "WARNING" in report(find(conn, ["\U0001F331"])))
        dates = [day(1704067200000), day(1735689600000)]
        check("dates printed", ("first=%s" % dates[0]) in text and ("last=%s" % dates[1]) in text)
        try:
            conn.execute("INSERT INTO messages VALUES ('x','g1',1,'x')")
            check("plain copy opened read-only", False)
        except sqlite3.OperationalError:
            check("plain copy opened read-only", True)
        conn.close()
    finally:
        shutil.rmtree(str(tmp), ignore_errors=True)
    print("self-test:", "OK" if ok else "FAILED")
    return 0 if ok else 1


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Find a Signal chat's id by a loose name match (read-only; "
                    "native path is macOS only).")
    ap.add_argument("terms", nargs="*", help="name(s) to look for")
    ap.add_argument("--plaintext-db", help="read an already-decrypted sqlite copy")
    ap.add_argument("--signal-dir", help="Signal Desktop data folder")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    if not a.terms:
        ap.error("give at least one name to look for")
    if a.plaintext_db:
        if not Path(a.plaintext_db).is_file():
            raise SystemExit("plain database file not found")
        conn = open_readonly(a.plaintext_db)
    else:
        import signal_adapter as sa
        try:
            conn = sa.open_native(Path(a.signal_dir) if a.signal_dir else sa.SIGNAL_DIR)
        except sa.StopSignal as e:
            return e.code
    try:
        print(report(find(conn, a.terms)))
    finally:
        conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
