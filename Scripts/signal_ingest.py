#!/usr/bin/env python3
"""
signal_ingest.py - copy new Signal Desktop messages into daily markdown files.

macOS only for the native path (Keychain + sqlcipher; see signal_adapter.py).
Standard library only, plus the `cryptography` package for the native decrypt.

One run per stream (one Signal chat):

    1. read the cursor      <- Stream State - <stream>.md (frontmatter)
    2. read new messages    <- signal_adapter.read_messages()
    3. write day files      -> <capture folder>/Signal Capture - YYYY-MM-DD.md
    4. optional hook        -> ingest_hook(records, info), if one is given
    5. move the cursor      -> Stream State - <stream>.md (the commit point)

Files and images are not copied. A message that had one gets a line
"[attachment not captured]" in the day file. Long messages may be cut short.

Usage:
    # make the state note for a new chat (find the id with
    # signal_find_conversations.py); it starts with enabled: false
    python3 signal_ingest.py --init --stream my-group --conversation-id ID --since 2026-01-01

    # one stream by hand, first as a dry run
    python3 signal_ingest.py --stream my-group --dry-run
    python3 signal_ingest.py --stream my-group

    # every stream whose note has enabled: true (what the nightly job runs)
    python3 signal_ingest.py --all

    # health check: pass/fail lines, no message text
    python3 signal_ingest.py --check

    # launchd job for the nightly run (prints the plist and the commands)
    python3 signal_ingest.py --make-plist > ~/Library/LaunchAgents/com.datawizard.signal-ingest.plist

    # test on a decrypted or synthetic copy and a scratch vault
    python3 signal_ingest.py --plaintext-db plain.sqlite --vault /tmp/vault --stream my-group

Message text is written escaped (code, HTML, links, embeds, tags and line
markers lose their meaning), so a message cannot run code, load a remote image
or embed a note when the day file is opened. URLs stay readable.

Extension seam: run_stream(..., ingest_hook=fn) or --hook FILE.py, where the
file defines ingest_hook(records, info). The hook runs after the day files are
written and before the cursor moves; if it raises, the cursor does not move,
and on the next run those messages count as already captured, so the hook does
not see them again. The hook is not called on --dry-run. Records reach it
unescaped; when a stream honours disappearing messages, those records reach it
with body and links removed. A hook's error text can end up in the log.
"""

import argparse
import collections
import datetime as dt
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True  # write nothing beside the script (no __pycache__)
sys.path.insert(0, str(HERE))
import signal_adapter  # noqa: E402  (sibling module)

# ---------------------------------------------------------------------------
# Defaults

INFRA_REL = Path("_DataWizard") / "_Infrastructure - DataWizard"
FALLBACK_STATE_REL = Path("Signal Ingest") / "Stream State"
CAPTURE_ROOT_REL = Path("_Private") / "Signal"
LOG_REL = Path("_Private") / "Signal" / "logs"
CAPTURE_PREFIX = "Signal Capture"
SHELL_NAME = "Signal Capture Log.md"
STATE_PREFIX = "Stream State - "
DEFAULT_ADAPTER = "signal-desktop-db"
DEFAULT_LABEL = "com.datawizard.signal-ingest"
LAUNCHD_PATH = "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
LOCK_NAME = ".ingest.lock"
LOG_NAME = "signal-ingest.log"
STALE_LOCK_SECONDS = 60 * 60
STREAM_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
LABEL_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.-]*$")

PROV_PREFIX = "prov: "
PROV_LINE_RE = re.compile(r"^prov: (.+)$", re.MULTILINE)
MSG_ID_RE = re.compile(r"^[A-Za-z0-9._-]+$")
_LEAD_RE = re.compile(r"^( {0,3})([-+*=>|~])")
_HASH_RE = re.compile(r"(^|\s)#")
FM_BLOCK_RE = re.compile(r"\A---\n(.*?\n)---\n", re.DOTALL)
TRUE_WORDS = ("true", "yes", "1", "on")
FALSE_WORDS = ("false", "no", "0", "off")


# ---------------------------------------------------------------------------
# Where things live

def seed_root_of_script():
    """The Seed folder this script ships in, or None when run from elsewhere."""
    if HERE.name == "Scripts" and (HERE.parent / "VERSION.md").exists():
        return HERE.parent
    return None


def default_vault():
    """Vault root from the script's place: <vault>/_DataWizard/Seed/Scripts/,
    or a flat clone <vault>/_DataWizard/Scripts/ with VERSION.md beside it."""
    if HERE.name != "Scripts":
        return None
    p = HERE.parent
    if p.name == "Seed" and p.parent.name == "_DataWizard":
        return p.parent.parent
    if p.name == "_DataWizard" and (p / "VERSION.md").exists():
        return p.parent
    return None


def seed_roots(vault):
    roots = []
    for cand in (seed_root_of_script(), vault / "_DataWizard" / "Seed",
                 vault / "_DataWizard"):
        if cand is not None and (cand / "VERSION.md").exists():
            roots.append(Path(os.path.realpath(str(cand))))
    return roots


def is_inside(path, root):
    p = os.path.realpath(str(path))
    r = os.path.realpath(str(root))
    try:
        return os.path.commonpath([p, r]) == r
    except ValueError:
        return False


def guard_write(cfg, path, what):
    """These scripts never write inside the Seed folder."""
    for root in cfg["seed_roots"]:
        if is_inside(path, root):
            raise SystemExit("refusing to write the %s inside the Seed folder; "
                             "use --vault / --state-dir / --log-dir to point "
                             "elsewhere" % what)


def default_state_dir(vault, roots):
    infra = vault / INFRA_REL
    if infra.is_dir() and not any(is_inside(infra, r) for r in roots):
        return infra / "Stream State"
    return vault / FALLBACK_STATE_REL


def make_config(args):
    vault_arg = args.vault or default_vault()
    if not vault_arg:
        raise SystemExit("--vault is required (the vault could not be worked out "
                         "from where this script lives)")
    vault = Path(vault_arg).expanduser()
    if not vault.is_dir():
        raise SystemExit("vault folder not found")
    roots = seed_roots(vault)
    return {
        "vault": vault,
        "seed_roots": roots,
        "state_dir": (Path(args.state_dir).expanduser() if args.state_dir
                      else default_state_dir(vault, roots)),
        "log_dir": (Path(args.log_dir).expanduser() if args.log_dir
                    else vault / LOG_REL),
        "allow_tracked": args.allow_tracked,
        "signal_dir": Path(args.signal_dir).expanduser(),
        "plaintext_db": args.plaintext_db,
    }


def state_path_for(cfg, stream):
    return cfg["state_dir"] / ("%s%s.md" % (STATE_PREFIX, stream))


def capture_dir_for(cfg, state, stream):
    if state["capture_dir"]:
        p = Path(state["capture_dir"]).expanduser()
        return p if p.is_absolute() else cfg["vault"] / p
    return cfg["vault"] / CAPTURE_ROOT_REL / stream / "Signal Captures"


# ---------------------------------------------------------------------------
# Git-ignore guard: captures must not end up in a shared repo by accident

def git_repos_above(path):
    """Every folder holding .git from the path (or its nearest existing parent) up."""
    p = Path(os.path.realpath(str(path)))
    while not p.exists() and p != p.parent:
        p = p.parent
    return [c for c in [p] + list(p.parents) if (c / ".git").exists()]


def capture_ignore_status(capture_dir):
    """(ok, reason). ok is True when no git repo around the folder would take it in."""
    repos = git_repos_above(capture_dir)
    if not repos:
        return True, "capture folder is not in a git repo"
    git = shutil.which("git")
    if not git:
        return False, "capture folder is in a git repo but git was not found to check it"
    real = os.path.realpath(str(capture_dir))
    for root in repos:
        rel = os.path.relpath(real, str(root))
        probe = os.path.join(rel, CAPTURE_PREFIX + " - 2000-01-01.md")
        proc = subprocess.run([git, "-C", str(root), "check-ignore", "-q", "--", probe],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if proc.returncode == 1:
            return False, "capture folder is NOT git-ignored"
        if proc.returncode != 0:
            return False, "git check-ignore failed (exit %d)" % proc.returncode
        ls = subprocess.run([git, "-C", str(root), "ls-files", "--", rel],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if ls.returncode != 0:
            return False, "git ls-files failed (exit %d)" % ls.returncode
        if ls.stdout.strip():
            return False, ("files in the capture folder are already tracked by git "
                           "(untrack them with git rm -r --cached)")
    return True, "capture folder is git-ignored"


def guard_tracked(cfg, capture_dir):
    ok, reason = capture_ignore_status(capture_dir)
    if not ok and not cfg["allow_tracked"]:
        raise SystemExit("%s: git-ignore the capture folder (for example add "
                         "_Private/ to .gitignore), or pass --allow-tracked" % reason)


# ---------------------------------------------------------------------------
# Stream state note (flat frontmatter keys; no YAML dependency)

STATE_TEMPLATE = """---
stream: {stream}
adapter: {adapter}
enabled: false
conversation: {conversation}
conversation_id: {conversation_id}
capture_dir: {capture_dir}
corpus_id: {stream}
cursor_kind: timestamp
cursor_sent_at: {cursor}
cursor_msgid: ""
honor_disappearing: true
last_run_at: ""
count: 0
type: project-doc
created: {today}
updated: {today}
operator: {operator}
---

# Stream State - {stream}

*Cursor ledger for one Signal chat, kept by signal_ingest.py. Each run moves
the cursor after the day files are written and adds one line below. Set
`enabled: true` once a first run by hand has worked; from then on the nightly
`--all` pass includes this chat.*

## Runs
"""


def _fm_value(raw):
    """A flat frontmatter value: quotes removed; for an unquoted value a
    trailing ' # comment' is dropped."""
    v = raw.strip()
    if v[:1] in ("\"", "'"):
        end = v.find(v[0], 1)
        if end > 0:
            return v[1:end]
        return v
    m = re.search(r"\s#", v)
    if m:
        v = v[:m.start()].rstrip()
    return v


def _int(fields, key, path):
    raw = fields.get(key) or "0"
    try:
        return int(raw)
    except ValueError:
        raise SystemExit("stream state note %s: bad number in %s" % (path.name, key))


def read_state(path):
    text = path.read_text(encoding="utf-8")
    m = FM_BLOCK_RE.match(text)
    if not m:
        raise SystemExit("stream state note has no frontmatter: %s" % path.name)
    fields = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith((" ", "\t", "#", "-")):
            k, _, v = line.partition(":")
            fields[k.strip()] = _fm_value(v)
    # Fail closed: only an explicit false word keeps the text of disappearing
    # messages; a missing or unreadable value respects them.
    honor = fields.get("honor_disappearing", "").lower() not in FALSE_WORDS
    # A missing `enabled` key means on (older notes predate it); an unreadable
    # value is None and stops that stream.
    if "enabled" not in fields:
        enabled = True
    else:
        ev = fields["enabled"].lower()
        enabled = True if ev in TRUE_WORDS else (False if ev in FALSE_WORDS else None)
    state = {
        "cursor_sent_at": _int(fields, "cursor_sent_at", path),
        "cursor_msgid": fields.get("cursor_msgid", ""),
        "conversation": fields.get("conversation", ""),
        "conversation_id": fields.get("conversation_id", ""),
        "honor_disappearing": honor,
        "enabled": enabled,
        "count": _int(fields, "count", path),
        "capture_dir": fields.get("capture_dir", ""),
        "corpus_id": fields.get("corpus_id", ""),
    }
    if not state["conversation"] and not state["conversation_id"]:
        raise SystemExit("stream state note %s has neither conversation nor "
                         "conversation_id" % path.name)
    return state, text


def enabled_error(path):
    return "stream state note %s: enabled must be true or false" % path.name


def patch_state(path, text, updates, run_line, dry_run=False):
    """Replace flat frontmatter keys in place; append run_line to the body."""
    m = FM_BLOCK_RE.match(text)
    fm = m.group(1)
    for key, val in updates.items():
        pattern = re.compile(r"^%s:.*$" % re.escape(key), re.MULTILINE)
        if not pattern.search(fm):
            raise SystemExit("frontmatter key missing in stream state note: %s" % key)
        fm = pattern.sub(lambda _m: "%s: %s" % (key, val), fm, count=1)
    new_text = "---\n%s---\n" % fm + text[m.end():]
    if not new_text.endswith("\n"):
        new_text += "\n"
    new_text += run_line + "\n"
    if dry_run:
        return
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(new_text, encoding="utf-8")
    os.replace(str(tmp), str(path))  # the commit point lands whole or not at all


# ---------------------------------------------------------------------------
# Idempotency: message ids already written to day files

def _dates_to_scan(now_dt, records):
    """Today, yesterday and every date a message in the batch falls on."""
    dates = {now_dt.strftime("%Y-%m-%d"),
             (now_dt - dt.timedelta(days=1)).strftime("%Y-%m-%d")}
    for r in records:
        dates.add(dt.datetime.fromtimestamp(r["sent_at"] / 1000).strftime("%Y-%m-%d"))
    return sorted(dates)


def known_msg_ids(paths):
    seen = set()
    for p in paths:
        if not p.exists():
            continue
        for m in PROV_LINE_RE.finditer(p.read_text(encoding="utf-8")):
            for tok in m.group(1).split(","):
                tok = tok.strip().rstrip("*")
                if MSG_ID_RE.match(tok):
                    seen.add(tok)
    return seen


# ---------------------------------------------------------------------------
# Writers

def escape_line(line):
    """Neutralize markdown and HTML in one line of message text.

    Backslash-escapes: backslash, backtick (code fences, inline queries),
    < (HTML), [ and ] (links, wikilinks, embeds, images), a # that would start
    a heading or tag, %% (comments), and a leading - + * = > | ~ (lists,
    quotes, callouts, tables, fences). A line that starts with "prov:" gets a
    backslash so it is never read as this script's id line. URLs keep their
    characters apart from these.
    """
    s = line.replace("\\", "\\\\")
    for ch in "`<[]":
        s = s.replace(ch, "\\" + ch)
    s = s.replace("%%", "\\%\\%")
    s = _HASH_RE.sub(lambda m: m.group(1) + "\\#", s)
    s = _LEAD_RE.sub(lambda m: m.group(1) + "\\" + m.group(2), s)
    if s.lstrip().lower().startswith("prov:"):
        s = "\\" + s
    return s


def escape_body(body):
    text = body.replace("\r\n", "\n").replace("\r", "\n")
    return "\n".join(escape_line(l) for l in text.split("\n"))


def escape_sender(sender):
    return escape_line(" ".join(str(sender).split())).replace("*", "\\*")


def _fmt_local(ms):
    return dt.datetime.fromtimestamp(ms / 1000).strftime("%Y-%m-%d %H:%M")


def format_batch(now_dt, records, honor):
    """One dated run block for a day file."""
    lines = ["### Run %s (%d message(s))" % (now_dt.strftime("%Y-%m-%d %H:%M"),
                                             len(records)), ""]
    prov = []
    for r in records:
        flag = " [disappearing]" if r["expires"] else ""
        prov.append(r["msg_id"] + ("*" if r["expires"] else ""))
        lines.append("**%s -- %s**%s" % (_fmt_local(r["sent_at"]),
                                          escape_sender(r["sender"]), flag))
        if honor and r["expires"]:
            lines.append("*[disappearing message -- content not persisted "
                         "(honor_disappearing: true)]*")
            lines.append("")
            continue
        if r["body"]:
            lines.append(escape_body(r["body"]))
        if r.get("has_attachments"):
            lines.append("[attachment not captured]")
        lines.append("")
    lines.append(PROV_PREFIX + ",".join(prov))
    lines.append("")
    return "\n".join(lines)


def append_capture(capture_dir, date_str, now_dt, block, label, dry_run=False):
    path = capture_dir / ("%s - %s.md" % (CAPTURE_PREFIX, date_str))
    if dry_run:
        return path
    capture_dir.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(
            "---\ntype: signal-capture\ndate: \"%s\"\nstream: %s\n"
            "created: \"%s\"\nupdated: \"%s\"\n---\n\n## Signal Capture - %s\n\n"
            % (date_str, label, date_str, now_dt.strftime("%Y-%m-%d"), date_str),
            encoding="utf-8")
    with path.open("a", encoding="utf-8") as f:
        f.write(block)
    return path


def update_shell(capture_dir, date_str, now_dt, stream, dry_run=False):
    """Add an embed for the date to the capture log note, once."""
    if dry_run:
        return
    path = capture_dir / SHELL_NAME
    embed_line = "![[%s - %s]]" % (CAPTURE_PREFIX, date_str)
    if path.exists():
        text = path.read_text(encoding="utf-8")
        if embed_line in text:
            return
        if not text.endswith("\n"):
            text += "\n"
        text += embed_line + "\n"
    else:
        today = now_dt.strftime("%Y-%m-%d")
        text = (
            "---\ntype: project-doc\ncreated: \"%s\"\nupdated: \"%s\"\n"
            "harvested_through: \n---\n\n"
            "# Signal Capture Log\n\n"
            "Raw captures of the `%s` Signal stream, one note per day, written "
            "by signal_ingest.py. Keep this folder private: it holds other "
            "people's messages.\n\n"
            "Harvest cursor: `harvested_through` (frontmatter) is the last date "
            "a reader has worked through. Readers move it; the script does not.\n\n"
            "Stream state: [[%s%s]]\n\n"
            "## Daily Captures\n\n%s\n" % (today, today, stream, STATE_PREFIX,
                                           stream, embed_line))
    capture_dir.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(str(tmp), str(path))


# ---------------------------------------------------------------------------
# Hook seam

def load_hook(path):
    p = Path(path).expanduser()
    if not p.is_file():
        raise SystemExit("hook file not found")
    spec = importlib.util.spec_from_file_location("signal_ingest_hook", str(p))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    fn = getattr(mod, "ingest_hook", None)
    if not callable(fn):
        raise SystemExit("hook file must define ingest_hook(records, info)")
    return fn


def hook_records(records, honor):
    out = []
    for r in records:
        r = dict(r)
        if honor and r["expires"]:
            r["body"] = ""
            r["links"] = []
            r["attachments"] = []
        out.append(r)
    return out


# ---------------------------------------------------------------------------
# One stream

def run_stream(cfg, stream, conn, now_dt, dry_run=False, ingest_hook=None, out=print):
    state_path = state_path_for(cfg, stream)
    if not state_path.exists():
        raise SystemExit("stream state note not found for stream %r; create it with "
                         "--init --stream %s --conversation-id ID" % (stream, stream))
    guard_write(cfg, state_path, "stream state note")
    state, state_text = read_state(state_path)
    if state["enabled"] is None:
        raise SystemExit(enabled_error(state_path))
    capture_dir = capture_dir_for(cfg, state, stream)
    guard_write(cfg, capture_dir, "capture folder")
    guard_tracked(cfg, capture_dir)
    label = state["corpus_id"] or stream
    cursor = {"sent_at": state["cursor_sent_at"], "msg_id": state["cursor_msgid"]}
    stamp = now_dt.strftime("%Y-%m-%dT%H:%M")
    prefix = "[dry-run] " if dry_run else ""

    records, hwm = signal_adapter.read_messages(
        conn, state["conversation"], cursor,
        conversation_id=state["conversation_id"] or None)

    if not records:
        # This first line is read by schedulers and dashboards: keep it stable.
        out("[%s] no new messages past cursor %s/%s; nothing to do."
            % (stream, cursor["sent_at"], cursor["msg_id"] or "-"))
        patch_state(state_path, state_text, {
            "last_run_at": '"%s"' % stamp,
            "updated": now_dt.strftime("%Y-%m-%d"),
        }, "- %s run: 0 new (quiet), cursor unchanged" % stamp, dry_run)
        if dry_run:
            out("[dry-run] [%s] quiet run line not written" % stream)
        return 0

    dates = _dates_to_scan(now_dt, records)
    already = known_msg_ids([capture_dir / ("%s - %s.md" % (CAPTURE_PREFIX, d))
                             for d in dates])
    fresh = [r for r in records if r["msg_id"] not in already]
    skipped = len(records) - len(fresh)
    honor = state["honor_disappearing"]

    if fresh:
        by_date = collections.defaultdict(list)
        for r in fresh:
            by_date[dt.datetime.fromtimestamp(r["sent_at"] / 1000)
                    .strftime("%Y-%m-%d")].append(r)
        for date_str in sorted(by_date):
            block = format_batch(now_dt, by_date[date_str], honor)
            append_capture(capture_dir, date_str, now_dt, block, label, dry_run)
            update_shell(capture_dir, date_str, now_dt, stream, dry_run)
        out("%s[%s] captured %d message(s) across %d day(s)%s"
            % (prefix, stream, len(fresh), len(by_date),
               ("; skipped %d already-captured" % skipped) if skipped else ""))
        if ingest_hook is not None and not dry_run:
            ingest_hook(hook_records(fresh, honor), {
                "stream": stream, "corpus_id": label, "vault": cfg["vault"],
                "capture_dir": capture_dir, "honor_disappearing": honor,
                "dry_run": dry_run, "now": now_dt})
    else:
        out("%s[%s] all %d message(s) already captured (cursor was behind); "
            "advancing cursor only." % (prefix, stream, skipped))

    run_line = ("- %s run: %d new, %d dedup-skipped, cursor -> %s/%s"
                % (stamp, len(fresh), skipped, hwm["sent_at"], hwm["msg_id"]))
    patch_state(state_path, state_text, {
        "cursor_sent_at": hwm["sent_at"],
        "cursor_msgid": '"%s"' % hwm["msg_id"],
        "last_run_at": '"%s"' % stamp,
        "count": state["count"] + len(fresh),
        "updated": now_dt.strftime("%Y-%m-%d"),
    }, run_line, dry_run)
    out("%s[%s] cursor advanced to %s/%s" % (prefix, stream, hwm["sent_at"], hwm["msg_id"]))
    return 0


def now_from(args):
    return (dt.datetime.strptime(args.now, "%Y-%m-%dT%H:%M")
            if args.now else dt.datetime.now())


def cmd_stream(cfg, args, hook):
    if not STREAM_NAME_RE.match(args.stream):
        raise SystemExit("--stream must be letters, digits, dot, dash, underscore")
    conn = signal_adapter.open_db(cfg["plaintext_db"], cfg["signal_dir"])
    try:
        return run_stream(cfg, args.stream, conn, now_from(args), args.dry_run, hook)
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# All enabled streams (the nightly pass)

def notify_failure(message):
    if sys.platform != "darwin" or not shutil.which("osascript"):
        return
    # The message is passed as an argument, never pasted into AppleScript source.
    subprocess.run(["osascript", "-e", "on run a", "-e",
                    'display notification (item 1 of a) with title "Signal ingest" '
                    'sound name "Basso"', "-e", "end run", message],
                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def take_lock(lock):
    try:
        os.mkdir(str(lock))
        return True
    except FileExistsError:
        try:
            age = time.time() - os.path.getmtime(str(lock))
        except OSError:
            age = 0
        if age > STALE_LOCK_SECONDS:
            try:
                os.rmdir(str(lock))
                os.mkdir(str(lock))
                return True
            except OSError:
                return False
        return False


def enabled_streams(cfg):
    """[(stream, error_or_None)] for notes with enabled true (missing key = true)."""
    out = []
    if not cfg["state_dir"].is_dir():
        return out
    for p in sorted(cfg["state_dir"].glob(STATE_PREFIX + "*.md")):
        stream = p.name[len(STATE_PREFIX):-3]
        try:
            state, _ = read_state(p)
        except SystemExit as e:
            out.append((stream, str(e)))
            continue
        except Exception as e:
            out.append((stream, "stream state note %s could not be read (%s)"
                        % (p.name, type(e).__name__)))
            continue
        if state["enabled"] is None:
            out.append((stream, enabled_error(p)))
        elif state["enabled"]:
            out.append((stream, None))
    return out


def cmd_all(cfg, args, hook):
    log_dir = cfg["log_dir"]
    guard_write(cfg, log_dir, "log folder")
    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / LOG_NAME
    lock = log_dir / LOCK_NAME
    now_dt = now_from(args)
    stamp = now_dt.strftime("%Y-%m-%dT%H:%M")

    def log(line):
        with log_path.open("a", encoding="utf-8") as f:
            f.write("%s %s\n" % (stamp, line))

    if not take_lock(lock):
        print("BUSY: ingest already running")
        return 0
    with signal_adapter.exit_on_signals():
        return _all_locked(cfg, args, hook, lock, log, now_dt)


def _all_locked(cfg, args, hook, lock, log, now_dt):
    failed = 0
    conn = None
    try:
        streams = enabled_streams(cfg)
        if not streams:
            print("no enabled streams")
            log("no enabled streams")
            return 0
        if any(err is None for _, err in streams):
            try:
                conn = signal_adapter.open_db(cfg["plaintext_db"], cfg["signal_dir"])
            except Exception as e:
                msg = "error: %s" % type(e).__name__
                log("decrypt FAILED: %s" % msg)
                print("decrypt FAILED: %s" % msg)
                failed = len(streams)
                streams = []
            except SystemExit as e:
                log("decrypt FAILED: %s" % e)
                print("decrypt FAILED: %s" % e)
                failed = len(streams)
                streams = []
        for stream, err in streams:
            lines = []
            rc = 0
            if err:
                rc, lines = 1, [err]
            else:
                try:
                    run_stream(cfg, stream, conn, now_dt, args.dry_run, hook, lines.append)
                except SystemExit as e:
                    rc, lines = 1, [str(e)]
                except Exception as e:  # keep going; log the type only, never content
                    rc, lines = 1, ["error: %s (run --stream %s by hand for details)"
                                    % (type(e).__name__, stream)]
            first = lines[0] if lines else ""
            log("stream=%s rc=%d %s" % (stream, rc, first))
            print("stream=%s rc=%d %s" % (stream, rc, first))
            if rc:
                failed += 1
    except signal_adapter.StopSignal:
        log("pass stopped by a signal")
        raise
    finally:
        if conn is not None:
            conn.close()
        try:
            os.rmdir(str(lock))
        except OSError:
            pass
    if failed:
        if not args.no_notify:
            notify_failure("%d Signal stream(s) failed - see %s" % (failed, LOG_NAME))
        return 1
    return 0


# ---------------------------------------------------------------------------
# New stream

def cmd_init(cfg, args):
    stream = args.stream
    if not stream or not STREAM_NAME_RE.match(stream):
        raise SystemExit("--init needs --stream NAME (letters, digits, dot, dash, "
                         "underscore)")
    if not args.conversation_id and not args.conversation:
        raise SystemExit("--init needs --conversation-id ID (find it with "
                         "signal_find_conversations.py)")
    for v in (args.conversation_id, args.conversation, args.operator):
        if v and re.search(r'["\\\n\r]', v):
            raise SystemExit("values may not contain quotes, backslashes or line breaks")
    cursor = 0
    if args.since:
        try:
            day = dt.datetime.strptime(args.since, "%Y-%m-%d")
        except ValueError:
            raise SystemExit("--since must be YYYY-MM-DD")
        cursor = int(time.mktime(day.timetuple()) * 1000)
    path = state_path_for(cfg, stream)
    guard_write(cfg, path, "stream state note")
    if path.exists():
        raise SystemExit("already exists, not overwriting: %s" % path.name)
    capture_rel = (CAPTURE_ROOT_REL / stream / "Signal Captures").as_posix()
    path.parent.mkdir(parents=True, exist_ok=True)
    text = (STATE_TEMPLATE.format(
        stream=stream, adapter=DEFAULT_ADAPTER,
        conversation='"%s"' % (args.conversation or ""),
        conversation_id='"%s"' % (args.conversation_id or ""),
        capture_dir=capture_rel, cursor=cursor,
        today=dt.date.today().isoformat(),
        operator='"%s"' % (args.operator or "")))
    try:
        with open(str(path), "x", encoding="utf-8") as f:
            f.write(text)
    except FileExistsError:
        raise SystemExit("already exists, not overwriting: %s" % path.name)
    print("created %s (enabled: false)" % path.name)
    return 0


# ---------------------------------------------------------------------------
# Health check

def cmd_check(args):
    results = []

    def add(status, label):
        results.append(status)
        print("%-4s %s" % (status, label))

    native = not args.plaintext_db
    is_mac = sys.platform == "darwin"
    if is_mac:
        add("PASS", "macOS")
    else:
        add("FAIL" if native else "SKIP",
            "macOS (the native read is built for macOS only)")
    add("PASS" if sys.version_info >= (3, 9) else "FAIL",
        "Python %d.%d (3.9 or newer needed)" % sys.version_info[:2])

    conn = None
    if native:
        sig = Path(args.signal_dir).expanduser()
        found = (sig / "sql" / "db.sqlite").exists() and (sig / "config.json").exists()
        add("PASS" if found else "FAIL", "Signal Desktop data folder found")
        add("PASS" if signal_adapter.find_sqlcipher() else "FAIL",
            "sqlcipher found (brew install sqlcipher)")
        try:
            import cryptography  # noqa: F401
            add("PASS", "cryptography importable by this Python")
        except ImportError:
            add("FAIL", "cryptography importable by this Python (%s -m pip install "
                        "cryptography, the same Python as the job)" % sys.executable)
        ready = is_mac and found and "FAIL" not in results
        key = None
        if ready:
            try:
                key = signal_adapter.derive_db_key(sig)  # one Keychain read
                add("PASS", "Keychain item readable and database key derived")
            except SystemExit:
                add("FAIL", "Keychain item readable and database key derived")
            except Exception as e:
                add("FAIL", "Keychain item readable and database key derived (%s)"
                    % type(e).__name__)
        if key:
            try:
                conn = signal_adapter.open_native(sig, key_hex=key)
                add("PASS", "decrypt works")
            except SystemExit:
                add("FAIL", "decrypt works")
            except Exception as e:
                add("FAIL", "decrypt works (%s)" % type(e).__name__)
        else:
            add("SKIP", "decrypt (fix the FAIL lines above first)")
    else:
        for item in ("Signal Desktop data folder", "sqlcipher", "cryptography",
                     "Keychain, key, decrypt"):
            add("SKIP", "%s (--plaintext-db given)" % item)
        try:
            conn = signal_adapter.open_db(args.plaintext_db)
        except (SystemExit, Exception):
            add("FAIL", "plain copy opens")
    left = signal_adapter.leftover_temp()
    add("PASS" if not left else "FAIL",
        "no decrypted copies left in the temp folder (%d found)" % len(left))

    if conn is not None:
        mcols = signal_adapter.table_columns(conn, "messages")
        ccols = signal_adapter.table_columns(conn, "conversations")
        need = list(signal_adapter.REQUIRED_MESSAGE_COLUMNS) + ["json", "body", "type"]
        add("PASS" if mcols and all(c in mcols for c in need) else "FAIL",
            "messages table has the expected columns")
        add("PASS" if ccols and "id" in ccols and ("name" in ccols or "profileName" in ccols)
            else "FAIL", "conversations table has the expected columns")
        add("INFO", "attachment marker column %s"
            % ("present" if "hasAttachments" in mcols else "absent (marker uses JSON only)"))

    try:
        cfg = make_config(args)
    except SystemExit:
        add("FAIL", "vault found (pass --vault)")
        cfg = None
    if cfg is not None:
        add("PASS", "vault found")
        safe = not any(is_inside(p, r) for p in (cfg["state_dir"], cfg["log_dir"])
                       for r in cfg["seed_roots"])
        add("PASS" if safe else "FAIL", "state and log folders are outside the Seed folder")
        notes = enabled = unreadable = chats_found = missing_dirs = 0
        dirs = []
        if cfg["state_dir"].is_dir():
            for p in sorted(cfg["state_dir"].glob(STATE_PREFIX + "*.md")):
                notes += 1
                stream = p.name[len(STATE_PREFIX):-3]
                try:
                    st, _ = read_state(p)
                except (SystemExit, Exception):
                    unreadable += 1
                    continue
                if st["enabled"] is None:
                    unreadable += 1
                    continue
                d = capture_dir_for(cfg, st, stream)
                dirs.append(d)
                if st["count"] > 0 and not d.is_dir():
                    missing_dirs += 1
                if not st["enabled"]:
                    continue
                enabled += 1
                if conn is not None and _chat_found(conn, st):
                    chats_found += 1
        add("INFO", "%d stream state note(s), %d enabled" % (notes, enabled))
        add("PASS" if not unreadable else "FAIL",
            "stream state notes readable (%d not)" % unreadable)
        if conn is not None:
            add("PASS" if chats_found == enabled else "FAIL",
                "enabled streams whose chat was found: %d of %d" % (chats_found, enabled))
        add("PASS" if not missing_dirs else "FAIL",
            "streams with count above 0 whose capture folder is missing: %d" % missing_dirs)
        if not dirs:
            dirs = [cfg["vault"] / CAPTURE_ROOT_REL / "example" / "Signal Captures"]
        bad = [d for d in dirs if not capture_ignore_status(d)[0]]
        add("PASS" if not bad else "FAIL",
            "capture folders safe from git (%d of %d not)" % (len(bad), len(dirs)))
    if conn is not None:
        conn.close()
    fails = results.count("FAIL")
    print("check: %d FAIL" % fails)
    return 1 if fails else 0


def _chat_found(conn, st):
    try:
        if st["conversation_id"]:
            return conn.execute("SELECT 1 FROM conversations WHERE id = ?",
                                (st["conversation_id"],)).fetchone() is not None
        return signal_adapter.resolve_conversation_id(conn, st["conversation"]) is not None
    except Exception:
        return False


# ---------------------------------------------------------------------------
# launchd job

PLIST = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key><string>{label}</string>
    <key>ProgramArguments</key>
    <array>
{args}
    </array>
    <key>EnvironmentVariables</key>
    <dict><key>PATH</key><string>{path}</string></dict>
    <key>StartCalendarInterval</key>
    <dict><key>Hour</key><integer>{hour}</integer><key>Minute</key><integer>{minute}</integer></dict>
    <key>StandardOutPath</key><string>{logs}/signal-ingest.out.log</string>
    <key>StandardErrorPath</key><string>{logs}/signal-ingest.err.log</string>
</dict>
</plist>
"""


def cmd_make_plist(cfg, args):
    if not LABEL_RE.match(args.label):
        raise SystemExit("--label may hold letters, digits, dots and dashes only")
    m = re.match(r"^(\d{1,2}):(\d{2})$", args.at)
    if not m or int(m.group(1)) > 23 or int(m.group(2)) > 59:
        raise SystemExit("--at must be HH:MM")
    log_dir = Path(os.path.abspath(str(cfg["log_dir"])))
    guard_write(cfg, log_dir, "log folder")
    log_dir.mkdir(parents=True, exist_ok=True)
    prog = [sys.executable, str(Path(__file__).resolve()), "--all",
            "--vault", os.path.abspath(str(cfg["vault"]))]
    if args.state_dir:
        prog += ["--state-dir", os.path.abspath(str(cfg["state_dir"]))]
    if args.log_dir:
        prog += ["--log-dir", str(log_dir)]
    if args.plaintext_db or args.dry_run:
        raise SystemExit("--plaintext-db and --dry-run are not written into a plist")
    if args.signal_dir != str(signal_adapter.SIGNAL_DIR):
        prog += ["--signal-dir", os.path.abspath(os.path.expanduser(args.signal_dir))]
    if args.hook:
        hook = os.path.abspath(os.path.expanduser(args.hook))
        if not os.path.isfile(hook):
            raise SystemExit("hook file not found")
        prog += ["--hook", hook]
    if args.allow_tracked:
        prog += ["--allow-tracked"]
    print(PLIST.format(
        label=xml_escape(args.label),
        args="\n".join("        <string>%s</string>" % xml_escape(a) for a in prog),
        path=LAUNCHD_PATH, hour=int(m.group(1)), minute=int(m.group(2)),
        logs=xml_escape(str(log_dir))), end="")
    plist = "~/Library/LaunchAgents/%s.plist" % args.label
    for line in ("save the output as: %s" % plist,
                 "load:    launchctl bootstrap gui/$(id -u) %s" % plist,
                 "run now: launchctl kickstart gui/$(id -u)/%s" % args.label,
                 "status:  launchctl print gui/$(id -u)/%s" % args.label,
                 "unload:  launchctl bootout gui/$(id -u)/%s" % args.label):
        print("# " + line, file=sys.stderr)
    return 0


# ---------------------------------------------------------------------------
# CLI

def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Copy new Signal Desktop messages into daily markdown files "
                    "(macOS; --plaintext-db works anywhere).")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--all", action="store_true",
                      help="run every stream whose note has enabled: true")
    mode.add_argument("--init", action="store_true", help="create a stream state note")
    mode.add_argument("--check", action="store_true", help="pass/fail health check")
    mode.add_argument("--make-plist", action="store_true", help="print a launchd plist")
    ap.add_argument("--stream", help="stream name (one Signal chat)")
    ap.add_argument("--vault", help="vault root (default: worked out from this "
                                    "script's place in the Seed)")
    ap.add_argument("--state-dir", help="folder of the Stream State notes")
    ap.add_argument("--log-dir", help="log folder (default: <vault>/_Private/Signal/logs)")
    ap.add_argument("--signal-dir", default=str(signal_adapter.SIGNAL_DIR),
                    help="Signal Desktop data folder")
    ap.add_argument("--plaintext-db", help="read a decrypted sqlite copy (testing)")
    ap.add_argument("--dry-run", action="store_true", help="report, write nothing")
    ap.add_argument("--hook", help="python file that defines ingest_hook(records, info)")
    ap.add_argument("--allow-tracked", action="store_true",
                    help="write captures even if git does not ignore the folder")
    ap.add_argument("--no-notify", action="store_true", help="no macOS notification")
    ap.add_argument("--conversation-id", help="chat id, with --init")
    ap.add_argument("--conversation", help="stored chat name, with --init (optional)")
    ap.add_argument("--since", help="YYYY-MM-DD start date, with --init")
    ap.add_argument("--operator", help="operator name for the note, with --init")
    ap.add_argument("--label", default=DEFAULT_LABEL, help="launchd label, with --make-plist")
    ap.add_argument("--at", default="03:00", help="daily run time HH:MM, with --make-plist")
    ap.add_argument("--now", help=argparse.SUPPRESS)  # YYYY-MM-DDTHH:MM (tests)
    args = ap.parse_args(argv)

    if args.check:
        try:
            return cmd_check(args)
        except signal_adapter.StopSignal as e:
            return e.code
    cfg = make_config(args)
    if args.init:
        return cmd_init(cfg, args)
    if args.make_plist:
        return cmd_make_plist(cfg, args)
    hook = load_hook(args.hook) if args.hook else None
    if not args.all and not args.stream:
        ap.error("give --stream NAME, or --all")
    try:
        if args.all:
            return cmd_all(cfg, args, hook)
        return cmd_stream(cfg, args, hook)
    except signal_adapter.StopSignal as e:
        return e.code


if __name__ == "__main__":
    sys.exit(main())
