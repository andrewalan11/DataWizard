#!/usr/bin/env python3
"""Fixture suite for signal_adapter.py, signal_ingest.py and
signal_find_conversations.py. Runs anywhere (no Signal install needed); every
fixture lives in a temp folder, nothing is written beside this file.
Run: python3 test_signal_ingest.py"""
import ast, binascii, hashlib, io, json, os, plistlib, re, shutil
import sqlite3, subprocess, sys, tempfile, time, contextlib
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import signal_adapter as sa
import signal_ingest as si

FILES = ["signal_adapter.py", "signal_ingest.py", "signal_find_conversations.py",
         "test_signal_ingest.py"]
BODY_WORDS = ["test message one", "same millisecond tiebreak", "timed message",
              "file attached", "bare start stamp"]
P = []
def ok(m): P.append(m); print("  PASS:", m)

ROOT = os.path.realpath(tempfile.mkdtemp(prefix="signal-ingest-tests-"))
TMPENV = os.path.join(ROOT, "tmpenv"); os.makedirs(TMPENV)  # TMPDIR for child runs
GITC = ["-c", "user.name=test", "-c", "user.email=test", "-c", "commit.gpgsign=false"]
_n = [0]
def fresh_dir(name):
    _n[0] += 1
    d = os.path.join(ROOT, "%02d-%s" % (_n[0], name)); os.makedirs(d); return d

def make_vault(name):
    """A scratch vault with a nested Seed holding copies of the three scripts."""
    v = fresh_dir(name)
    scripts = os.path.join(v, "_DataWizard", "Seed", "Scripts")
    os.makedirs(scripts)
    open(os.path.join(v, "_DataWizard", "Seed", "VERSION.md"), "w").write("test\n")
    for f in FILES[:3]:
        shutil.copy(os.path.join(HERE, f), scripts)
    db = os.path.join(v, "..", os.path.basename(v) + "-plain.sqlite")
    sa.make_fixture(db).close()
    return v, os.path.join(scripts, "signal_ingest.py"), os.path.realpath(db)

def child_env(**extra):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", TMPDIR=TMPENV)
    env.update(extra); return env

def run(script, args, rc=0, **extra):
    env = child_env(**extra)
    r = subprocess.run([sys.executable, script] + args, stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, universal_newlines=True, env=env)
    if rc is not None:
        assert r.returncode == rc, "rc=%d want %d\n%s\n%s" % (r.returncode, rc, r.stdout, r.stderr)
    return r

def tree(d):
    out = {}
    for base, _, files in os.walk(d):
        for f in files:
            p = os.path.join(base, f); out[os.path.relpath(p, d)] = open(p, "rb").read()
    return out

def read(p): return open(p, encoding="utf-8").read()
def state_dir(v): return os.path.join(v, "Signal Ingest", "Stream State")
def note(v, s): return os.path.join(state_dir(v), "Stream State - %s.md" % s)
def cap(v, s): return os.path.join(v, "_Private", "Signal", s, "Signal Captures")

def set_key(path, key, val):
    t = read(path); t2 = re.sub(r"(?m)^%s:.*$" % key, "%s: %s" % (key, val), t, count=1)
    assert t2 != t or ("%s: %s" % (key, val)) in t; open(path, "w").write(t2)

def drop_key(path, key):
    t = read(path); open(path, "w").write(re.sub(r"(?m)^%s:.*\n" % key, "", t, count=1))

def main():
    # ---------------------------------------------------------------------------
    print("== self-tests ==")
    assert subprocess.run([sys.executable, os.path.join(HERE, "signal_adapter.py"), "--self-test"],
                          stdout=subprocess.PIPE).returncode == 0
    ok("adapter self-test")
    assert subprocess.run([sys.executable, os.path.join(HERE, "signal_find_conversations.py"),
                           "--self-test"], stdout=subprocess.PIPE).returncode == 0
    ok("find self-test")

    # ---------------------------------------------------------------------------
    print("== --init ==")
    V, S, DB = make_vault("init")
    r = run(S, ["--init", "--stream", "group-1", "--conversation-id", "conv-group-1"])
    assert "enabled: false" in r.stdout
    t = read(note(V, "group-1"))
    for k in ("stream", "adapter", "enabled", "conversation", "conversation_id", "capture_dir",
              "corpus_id", "cursor_kind", "cursor_sent_at", "cursor_msgid", "honor_disappearing",
              "last_run_at", "count", "type", "created", "updated", "operator"):
        assert re.search(r"(?m)^%s:" % k, t), k
    assert "enabled: false" in t and "honor_disappearing: true" in t and t.rstrip().endswith("## Runs")
    assert "capture_dir: _Private/Signal/group-1/Signal Captures" in t
    ok("vault worked out from script place; full note, enabled false, honour true")
    assert os.path.isdir(state_dir(V)) and not os.path.exists(os.path.join(V, "_DataWizard", "_Infrastructure - DataWizard"))
    ok("state folder falls back to Signal Ingest/Stream State without an infrastructure folder")
    r = run(S, ["--init", "--stream", "group-1", "--conversation-id", "x"], rc=1)
    assert "already exists" in r.stderr; ok("refuses to overwrite")
    run(S, ["--init", "--stream", "bad name/x", "--conversation-id", "x"], rc=1)
    run(S, ["--init", "--stream", "group-2"], rc=1)
    run(S, ["--init", "--stream", "group-2", "--conversation-id", 'a"b'], rc=1)
    ok("refuses bad name, missing id, quote in value")
    run(S, ["--init", "--stream", "group-3", "--conversation-id", "c", "--since", "2026-01-02",
            "--operator", "operator-1"])
    want = int(time.mktime(time.strptime("2026-01-02", "%Y-%m-%d")) * 1000)
    t = read(note(V, "group-3"))
    assert "cursor_sent_at: %d" % want in t and 'operator: "operator-1"' in t
    run(S, ["--init", "--stream", "group-4", "--conversation-id", "c", "--since", "01/02/2026"], rc=1)
    ok("--since sets the start cursor to local midnight; bad date refused")
    V_INFRA, S_INFRA, _ = make_vault("infra")
    os.makedirs(os.path.join(V_INFRA, "_DataWizard", "_Infrastructure - DataWizard"))
    run(S_INFRA, ["--init", "--stream", "group-1", "--conversation-id", "c"])
    assert os.path.exists(os.path.join(V_INFRA, "_DataWizard", "_Infrastructure - DataWizard",
                                       "Stream State", "Stream State - group-1.md"))
    ok("state folder uses the infrastructure folder when it exists")

    # ---------------------------------------------------------------------------
    print("== one stream: dry run, first run, quiet run, cursor behind ==")
    before = tree(V)
    r = run(S, ["--stream", "group-1", "--plaintext-db", DB, "--dry-run", "--now", "2026-01-05T03:00"])
    assert "[dry-run] [group-1] captured 6 message(s) across 1 day(s)" in r.stdout
    assert tree(V) == before; ok("dry run writes nothing")
    r = run(S, ["--stream", "group-1", "--plaintext-db", DB, "--now", "2026-01-05T03:00"])
    lines = r.stdout.splitlines()
    assert lines[0] == "[group-1] captured 6 message(s) across 1 day(s)", lines
    assert "copied" not in r.stdout and "missing" not in r.stdout
    day = os.path.join(cap(V, "group-1"), "Signal Capture - %s.md"
                       % time.strftime("%Y-%m-%d", time.localtime(1)))
    d = read(day)
    assert d.startswith("---\ntype: signal-capture\n") and "stream: group-1" in d
    assert re.search(r"(?m)^## Signal Capture - \d{4}-\d{2}-\d{2}$", d)
    assert re.search(r"(?m)^### Run 2026-01-05 03:00 \(6 message\(s\)\)$", d)
    assert len(re.findall(r"(?m)^\*\*\d{4}-\d{2}-\d{2} \d{2}:\d{2} -- [^*]+\*\*", d)) == 6
    assert "**" in d and " -- self**" in d and " -- contact-1**" in d
    assert re.search(r"(?m)^prov: m1,m2,m3,m4,m5\*,m6$", d)
    ok("day file: frontmatter, heading, run block, message lines, prov line")
    assert d.count("[attachment not captured]") == 1
    assert d.index("file attached") < d.index("[attachment not captured]")
    ok("attachment marker under the message that had one")
    assert "timed message" not in d and "example.com/timed" not in d
    assert "content not persisted (honor_disappearing: true)" in d
    ok("disappearing message honoured (body and link not written)")
    shell = read(os.path.join(cap(V, "group-1"), "Signal Capture Log.md"))
    assert "![[Signal Capture - " in shell and "harvested_through:" in shell
    ok("capture log note embeds the day")
    t = read(note(V, "group-1"))
    assert re.search(r'(?m)^cursor_sent_at: 4500$', t) and 'cursor_msgid: "m6"' in t
    assert "count: 6" in t and 'last_run_at: "2026-01-05T03:00"' in t and "updated: 2026-01-05" in t
    assert t.rstrip().endswith("- 2026-01-05T03:00 run: 6 new, 0 dedup-skipped, cursor -> 4500/m6")
    ok("cursor, count, last_run_at, updated and run line")
    r = run(S, ["--stream", "group-1", "--plaintext-db", DB, "--now", "2026-01-06T03:00"])
    assert r.stdout.splitlines()[0] == "[group-1] no new messages past cursor 4500/m6; nothing to do."
    assert read(note(V, "group-1")).rstrip().endswith("- 2026-01-06T03:00 run: 0 new (quiet), cursor unchanged")
    assert read(day) == d; ok("quiet run: first line unchanged, run line written, day file untouched")
    set_key(note(V, "group-1"), "cursor_sent_at", "0"); set_key(note(V, "group-1"), "cursor_msgid", '""')
    r = run(S, ["--stream", "group-1", "--plaintext-db", DB, "--now", "2026-01-07T03:00"])
    assert "all 6 message(s) already captured (cursor was behind)" in r.stdout
    assert "run: 0 new, 6 dedup-skipped, cursor -> 4500/m6" in read(note(V, "group-1"))
    assert read(day) == d; ok("cursor behind: dedup by prov ids, nothing written twice")
    set_key(note(V, "group-1"), "cursor_sent_at", "0"); set_key(note(V, "group-1"), "cursor_msgid", '""')
    set_key(note(V, "group-1"), "honor_disappearing", "false")
    os.remove(day)
    run(S, ["--stream", "group-1", "--plaintext-db", DB, "--now", "2026-01-08T03:00"])
    assert "timed message" in read(day) and "[disappearing]" in read(day)
    ok("honor_disappearing false keeps the text, still marked")
    drop_key(note(V, "group-1"), "last_run_at")
    run(S, ["--stream", "group-1", "--plaintext-db", DB], rc=1)
    ok("missing patched key stops the run (as before)")
    if sys.platform != "darwin":
        r = run(S, ["--stream", "group-3"], rc=1)
        assert "macOS only" in r.stderr; ok("native path off macOS stops with one clear line")

    # ---------------------------------------------------------------------------
    print("== no writes inside the Seed folder ==")
    V, S, DB = make_vault("seedguard")
    seed = os.path.join(V, "_DataWizard", "Seed")
    r = run(S, ["--init", "--stream", "g", "--conversation-id", "c",
                "--state-dir", os.path.join(seed, "state")], rc=1)
    assert "inside the Seed folder" in r.stderr
    run(S, ["--init", "--stream", "g", "--conversation-id", "conv-group-1"])
    set_key(note(V, "g"), "capture_dir", "_DataWizard/Seed/captures")
    r = run(S, ["--stream", "g", "--plaintext-db", DB], rc=1); assert "inside the Seed folder" in r.stderr
    r = run(S, ["--all", "--plaintext-db", DB, "--log-dir", os.path.join(seed, "logs")], rc=1)
    assert "inside the Seed folder" in r.stderr
    r = run(S, ["--make-plist", "--log-dir", os.path.join(seed, "logs")], rc=1)
    VF = fresh_dir("flat")
    os.makedirs(os.path.join(VF, "_DataWizard", "Scripts"))
    open(os.path.join(VF, "_DataWizard", "VERSION.md"), "w").write("test\n")
    os.makedirs(os.path.join(VF, "_DataWizard", "_Infrastructure - DataWizard"))
    for f in FILES[:3]: shutil.copy(os.path.join(HERE, f), os.path.join(VF, "_DataWizard", "Scripts"))
    run(os.path.join(VF, "_DataWizard", "Scripts", "signal_ingest.py"),
        ["--init", "--stream", "g", "--conversation-id", "c"])
    assert os.path.exists(os.path.join(VF, "Signal Ingest", "Stream State", "Stream State - g.md"))
    ok("flat clone: vault found, infrastructure folder inside the clone is skipped")
    for v in (V, VF):
        sd = os.path.join(v, "_DataWizard", "Seed") if v == V else os.path.join(v, "_DataWizard")
        files = sorted(os.path.relpath(os.path.join(b, f), sd) for b, _, fs in os.walk(sd) for f in fs)
        want = ["VERSION.md"] + ["Scripts/" + f for f in sorted(FILES[:3])]
        if v == VF: files = [f for f in files if not f.startswith("_Infrastructure")]
        assert files == sorted(want), files
    ok("Seed folder holds only what was put there (no state, logs, captures, __pycache__)")

    # ---------------------------------------------------------------------------
    print("== git-ignore guard ==")
    V, S, DB = make_vault("git")
    run(S, ["--init", "--stream", "g", "--conversation-id", "conv-group-1"])
    subprocess.run(["git", "init", "-q", V], check=True)
    r = run(S, ["--stream", "g", "--plaintext-db", DB], rc=1)
    assert "NOT git-ignored" in r.stderr and not os.path.exists(cap(V, "g"))
    ok("capture folder tracked by git: stop before writing")
    run(S, ["--stream", "g", "--plaintext-db", DB, "--allow-tracked", "--dry-run"])
    ok("--allow-tracked overrides")
    open(os.path.join(V, ".gitignore"), "w").write("_Private/\n")
    run(S, ["--stream", "g", "--plaintext-db", DB]); assert os.path.isdir(cap(V, "g"))
    ok("_Private/ ignored: run goes ahead")

    # ---------------------------------------------------------------------------
    print("== --all ==")
    V, S, DB = make_vault("all")
    for s in ("a-on", "b-off", "c-nokey", "d-broken"):
        run(S, ["--init", "--stream", s, "--conversation-id", "conv-group-1"])
    set_key(note(V, "a-on"), "enabled", "true"); drop_key(note(V, "c-nokey"), "enabled")
    set_key(note(V, "d-broken"), "enabled", "true"); set_key(note(V, "d-broken"), "conversation_id", '"no-such-chat"')
    r = run(S, ["--all", "--plaintext-db", DB, "--no-notify", "--now", "2026-01-05T03:00"], rc=1)
    log = read(os.path.join(V, "_Private", "Signal", "logs", "signal-ingest.log"))
    assert "stream=a-on rc=0 [a-on] captured 6 message(s)" in log
    assert "stream=c-nokey rc=0 [c-nokey] captured 6" in log
    assert "stream=d-broken rc=1 conversation not found" in log and "b-off" not in log
    assert len(log.strip().splitlines()) == 3
    assert not any(w in log for w in BODY_WORDS) and "example.com" not in log
    assert not os.path.exists(os.path.join(V, "_Private", "Signal", "logs", ".ingest.lock"))
    ok("enabled filter (missing key = on), one line per stream, failure exit 1, no text in log, lock released")
    os.mkdir(os.path.join(V, "_Private", "Signal", "logs", ".ingest.lock"))
    r = run(S, ["--all", "--plaintext-db", DB, "--no-notify"], rc=0)
    assert r.stdout.strip() == "BUSY: ingest already running"
    old = time.time() - 2 * 3600
    os.utime(os.path.join(V, "_Private", "Signal", "logs", ".ingest.lock"), (old, old))
    r = run(S, ["--all", "--plaintext-db", DB, "--no-notify"], rc=1)
    assert "stream=a-on rc=0 [a-on] no new messages" in r.stdout
    ok("held lock: BUSY and exit 0; stale lock taken over")
    # decrypt once per pass (native path, faked in-process)
    calls = []
    real_native = sa.open_native
    def fake_native(signal_dir=None):
        calls.append(1); c = sqlite3.connect(":memory:"); sqlite3.connect(DB).backup(c); return c
    sa.open_native = fake_native
    set_key(note(V, "d-broken"), "enabled", "false")
    for s in ("a-on", "c-nokey"):
        set_key(note(V, s), "cursor_sent_at", "0"); set_key(note(V, s), "cursor_msgid", '""')
    with contextlib.redirect_stdout(io.StringIO()) as buf:
        rc = si.main(["--all", "--vault", V, "--no-notify", "--now", "2026-01-09T03:00"])
    sa.open_native = real_native
    assert rc == 0 and calls == [1], (rc, calls, buf.getvalue())
    ok("one decrypt for the whole pass")

    # ---------------------------------------------------------------------------
    print("== hook seam ==")
    V, S, DB = make_vault("hook")
    run(S, ["--init", "--stream", "g", "--conversation-id", "conv-group-1"])
    out = os.path.join(ROOT, "hook-out.json")
    hook = os.path.join(ROOT, "hook_ok.py")
    open(hook, "w").write(
        "import json, re\n"
        "def ingest_hook(records, info):\n"
        "    t = open(%r).read()\n"
        "    cur = re.search(r'(?m)^cursor_sent_at: (\\d+)', t).group(1)\n"
        "    json.dump({'n': len(records), 'cursor_at_call': cur, 'stream': info['stream'],\n"
        "               'timed_body': [r['body'] for r in records if r['expires']]}, open(%r, 'w'))\n"
        % (note(V, "g"), out))
    run(S, ["--stream", "g", "--plaintext-db", DB, "--hook", hook])
    h = json.load(open(out))
    assert h == {"n": 6, "cursor_at_call": "0", "stream": "g", "timed_body": [""]}, h
    ok("hook gets the new records before the cursor moves; honoured bodies blanked")
    V, S, DB = make_vault("hookfail")
    run(S, ["--init", "--stream", "g", "--conversation-id", "conv-group-1"])
    bad = os.path.join(ROOT, "hook_bad.py")
    open(bad, "w").write("def ingest_hook(records, info):\n    raise RuntimeError('x')\n")
    run(S, ["--stream", "g", "--plaintext-db", DB, "--hook", bad], rc=1)
    assert "cursor_sent_at: 0" in read(note(V, "g"))
    r = run(S, ["--stream", "g", "--plaintext-db", DB])
    assert "all 6 message(s) already captured" in r.stdout
    ok("hook failure: cursor stays, next run dedups")

    # ---------------------------------------------------------------------------
    print("== decrypted temp copy never stays on disk ==")
    tmpd = fresh_dir("tmp"); sigd = fresh_dir("signal"); os.makedirs(os.path.join(sigd, "sql"))
    shutil.copy(DB, os.path.join(sigd, "sql", "db.sqlite"))
    saved = (tempfile.tempdir, sa.require_macos, sa.derive_db_key, sa.decrypt_to_plaintext)
    tempfile.tempdir = tmpd
    sa.require_macos = lambda: None
    sa.derive_db_key = lambda d: "00"
    sa.decrypt_to_plaintext = lambda enc, key, dest: shutil.copy(str(enc), str(dest))
    try:
        c = sa.open_native(sigd)
        assert c.execute("SELECT COUNT(*) FROM messages").fetchone()[0] == 8; c.close()
        assert os.listdir(tmpd) == []; ok("success: temp folder removed, in-memory copy works")
        def boom(*a): raise SystemExit("export failed")
        sa.decrypt_to_plaintext = boom
        try: sa.open_native(sigd); assert False
        except SystemExit: pass
        assert os.listdir(tmpd) == []
        def boom2(*a): raise RuntimeError("x")
        sa.derive_db_key = boom2
        try: sa.open_native(sigd); assert False
        except RuntimeError: pass
        assert os.listdir(tmpd) == []; ok("error in decrypt or key step: temp folder removed")
    finally:
        tempfile.tempdir, sa.require_macos, sa.derive_db_key, sa.decrypt_to_plaintext = saved

    # ---------------------------------------------------------------------------
    print("== key derivation (safe-storage scheme) ==")
    try:
        from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
        have_crypto = True
    except ImportError:
        have_crypto = False
    if have_crypto:
        key_hex = "0123456789abcdef" * 4
        k = hashlib.pbkdf2_hmac("sha1", b"test-password", b"saltysalt", 1003, dklen=16)
        data = key_hex.encode(); pad = 16 - len(data) % 16; data += bytes([pad]) * pad
        enc = Cipher(algorithms.AES(k), modes.CBC(b" " * 16)).encryptor()
        blob = b"v10" + enc.update(data) + enc.finalize()
        cd = fresh_dir("cfg")
        json.dump({"encryptedKey": binascii.hexlify(blob).decode()}, open(os.path.join(cd, "config.json"), "w"))
        assert sa.derive_db_key(cd, password_source=lambda: "test-password") == key_hex
        try: sa.derive_db_key(cd, password_source=lambda: "wrong-password"); assert False
        except SystemExit: pass
        ok("round trip with a test password; wrong password refused")
    else:
        print("  SKIP: cryptography not installed")

    # ---------------------------------------------------------------------------
    print("== --check and --make-plist ==")
    V, S, DB = make_vault("check")
    run(S, ["--init", "--stream", "group-1", "--conversation-id", "conv-group-1"])
    r = run(S, ["--check", "--plaintext-db", DB])
    o = r.stdout + r.stderr
    assert "check: 0 FAIL" in o and "messages table has the expected columns" in o
    for bad in BODY_WORDS + ["conv-group-1", "group-1", "contact-1", ROOT, "TEST-PHONE"]:
        assert bad not in o, bad
    ok("--check passes on a fixture and prints no text, names, ids or paths")
    subprocess.run(["git", "init", "-q", V], check=True)
    r = run(S, ["--check", "--plaintext-db", DB], rc=1)
    assert "FAIL capture folders safe from git (1 of 1 not)" in r.stdout
    ok("--check flags a capture folder git does not ignore")
    r = run(S, ["--make-plist", "--label", "com.datawizard.signal-ingest-test", "--at", "04:30"])
    pl = plistlib.loads(r.stdout.encode())
    assert pl["Label"] == "com.datawizard.signal-ingest-test"
    assert pl["ProgramArguments"][0] == sys.executable and pl["ProgramArguments"][2:4] == ["--all", "--vault"]
    assert os.path.isabs(pl["ProgramArguments"][1]) and os.path.isabs(pl["ProgramArguments"][4])
    assert "/opt/homebrew/bin" in pl["EnvironmentVariables"]["PATH"] and "/usr/local/bin" in pl["EnvironmentVariables"]["PATH"]
    assert pl["StartCalendarInterval"] == {"Hour": 4, "Minute": 30}
    assert pl["StandardErrorPath"].startswith(os.path.join(V, "_Private", "Signal", "logs"))
    assert "launchctl bootstrap gui/$(id -u)" in r.stderr
    assert "com.datawizard.signal-ingest</string>" in run(S, ["--make-plist"]).stdout
    run(S, ["--make-plist", "--label", "bad label"], rc=1)
    ok("plist: test label, interpreter, absolute paths, PATH, time, logs; default label")

    # ---------------------------------------------------------------------------
    print("== back-compat: notes shaped like older notes (keys only, fake values) ==")
    V, S, DB = make_vault("compat")
    os.makedirs(state_dir(V))
    shapes = {
     "old-shape": "stream: old-shape\nadapter: signal-desktop-db\ncursor_sent_at: 0\ncursor_msgid: \"\"\n"
                  "cursor_kind: timestamp\nconversation: group-1\nconversation_id: \"conv-group-1\"\n"
                  "honor_disappearing: false\nlast_run_at: \"\"\ncount: 0\ntype: project-doc\n"
                  "created: 2000-01-01\nupdated: 2000-01-01\noperator: operator-1\n",
     "with-intake-dir": "adapter: signal-desktop-db\ncapture_dir: _Private/Test/one/Signal Captures\n"
                  "conversation: \"\"\nconversation_id: conv-group-1\ncorpus_id: corpus-1\ncount: 0\n"
                  "created: 2000-01-01\ncursor_kind: timestamp\ncursor_msgid: \"\"\ncursor_sent_at: 0\n"
                  "honor_disappearing: false\nintake_dir: _Private/Test/one/Intake\nlast_run_at: \"\"\n"
                  "operator: operator-1\nstream: with-intake-dir\ntype: project-doc\nupdated: 2000-01-01\n",
     "with-edit-log": "adapter: signal-desktop-db\ncapture_dir: _Private/Test/two/Signal Captures\n"
                  "conversation: \"group-1\"\nconversation_id: \"\"\ncorpus_id: corpus-2\ncount: 0\n"
                  "created: 2000-01-01\ncursor_kind: timestamp\ncursor_msgid: \"\"\ncursor_sent_at: 0\n"
                  "honor_disappearing: false\nlast_run_at: \"\"\noperator: operator-1\nstream: with-edit-log\n"
                  "type: project-doc\nupdated: 2000-01-01\norigin: 'created 2000-01-01'\n"
                  "edit_log:\n  - 'created 2000-01-01, pinned by id: test'\n",
     "no-honor-key": "stream: no-honor-key\nadapter: signal-desktop-db\ncursor_sent_at: 0\n"
                  "cursor_msgid: \"\"\ncursor_kind: timestamp\nconversation_id: conv-group-1\n"
                  "capture_dir: _Private/Test/three/Signal Captures\nlast_run_at: \"\"\ncount: 0\n"
                  "type: project-doc\ncreated: 2000-01-01\nupdated: 2000-01-01\noperator: operator-1\n",
    }
    for name, fm in shapes.items():
        open(note(V, name), "w").write("---\n%s---\n\n# Stream State - %s\n\n*Test note.*\n\n## Runs\n"
                                       "- 2000-01-01T03:00 run: 0 new (quiet), cursor unchanged\n" % (fm, name))
    before = {n: read(note(V, n)) for n in shapes}
    r = run(S, ["--all", "--plaintext-db", DB, "--no-notify", "--now", "2026-02-01T03:00"])
    assert sorted(re.findall(r"stream=(\S+) rc=0 \[\S+\] captured 6 message\(s\) across 1 day\(s\)", r.stdout)) == sorted(shapes)
    for n in shapes:
        t = read(note(V, n))
        assert t.startswith(before[n].split("count:")[0][:4])
        assert t.rstrip().endswith("- 2026-02-01T03:00 run: 6 new, 0 dedup-skipped, cursor -> 4500/m6"), n
        assert "cursor_sent_at: 4500" in t and "count: 6" in t
        assert t.count("\n- 20") == 2  # old run line kept, one new line
    assert "intake_dir: _Private/Test/one/Intake" in read(note(V, "with-intake-dir"))
    assert "edit_log:\n  - 'created 2000-01-01, pinned by id: test'" in read(note(V, "with-edit-log"))
    dayname = "Signal Capture - %s.md" % time.strftime("%Y-%m-%d", time.localtime(1))
    assert os.path.exists(os.path.join(V, "_Private", "Signal", "old-shape", "Signal Captures", dayname))
    d1 = read(os.path.join(V, "_Private", "Test", "one", "Signal Captures", dayname))
    assert "stream: corpus-1" in d1 and "timed message" in d1
    d3 = read(os.path.join(V, "_Private", "Test", "three", "Signal Captures", dayname))
    assert "timed message" not in d3 and "content not persisted" in d3
    for n in ("old-shape", "with-intake-dir", "with-edit-log"):
        assert "honor_disappearing: false" in read(note(V, n))
    ok("older notes run unchanged: no enabled key = on, explicit false keeps text, "
       "no honour key = respect, extra keys kept")
    r = run(S, ["--all", "--plaintext-db", DB, "--no-notify", "--now", "2026-02-02T03:00"])
    for n in shapes:
        assert "stream=%s rc=0 [%s] no new messages past cursor 4500/m6; nothing to do." % (n, n) in r.stdout
        assert read(note(V, n)).rstrip().endswith("- 2026-02-02T03:00 run: 0 new (quiet), cursor unchanged")
    ok("quiet pass on older notes: first line word for word, quiet run line")


    # -----------------------------------------------------------------------
    print("== fail-closed note parsing ==")
    V, S, DB = make_vault("parse")
    for s_ in ("h-comment", "h-odd", "e-odd", "n-bad", "ok-1"):
        run(S, ["--init", "--stream", s_, "--conversation-id", "conv-group-1"])
        set_key(note(V, s_), "enabled", "true")
    set_key(note(V, "h-comment"), "honor_disappearing", "true  # respect them")
    set_key(note(V, "h-odd"), "honor_disappearing", "maybe")
    set_key(note(V, "e-odd"), "enabled", "flase")
    set_key(note(V, "n-bad"), "count", "abc")
    set_key(note(V, "ok-1"), "enabled", "yes  # on")
    r = run(S, ["--all", "--plaintext-db", DB, "--no-notify"], rc=1)
    log = read(os.path.join(V, "_Private", "Signal", "logs", "signal-ingest.log"))
    assert "stream=e-odd rc=1 stream state note Stream State - e-odd.md: enabled must be true or false" in log
    assert "stream=n-bad rc=1 stream state note Stream State - n-bad.md: bad number in count" in log
    assert "stream=ok-1 rc=0 [ok-1] captured 6" in log
    for s_ in ("h-comment", "h-odd"):
        dd = read(os.path.join(cap(V, s_), "Signal Capture - %s.md"
                               % time.strftime("%Y-%m-%d", time.localtime(1))))
        assert "timed message" not in dd and "content not persisted" in dd, s_
    ok("inline comment stripped; odd honour value respects; odd enabled and bad number stop that stream only")
    r = run(S, ["--stream", "e-odd", "--plaintext-db", DB], rc=1)
    assert "enabled must be true or false" in r.stderr
    r = run(S, ["--stream", "../x", "--plaintext-db", DB], rc=1)
    assert "--stream must be" in r.stderr
    r = run(S, ["--stream", "ok-1", "--plaintext-db", os.path.join(ROOT, "typo.sqlite")], rc=1)
    assert "plain database file not found" in r.stderr and not os.path.exists(os.path.join(ROOT, "typo.sqlite"))
    ok("by-hand run stops on odd enabled; bad stream name refused; missing plain db not created")

    # -----------------------------------------------------------------------
    print("== hostile message text ==")
    V, S, DB = make_vault("hostile")
    hdb = os.path.join(ROOT, "hostile.sqlite"); shutil.copy(DB, hdb)
    c = sqlite3.connect(hdb)
    c.execute("INSERT INTO conversations VALUES ('conv-contact-2', '[[A Note]] <b>x</b> **', NULL, 'svc-contact-2', NULL, 'private')")
    hostile = "\n".join([
        "```dataviewjs", "dv.paragraph(1)", "```", "~~~dataviewjs", "x", "~~~",
        "inline `$= dv.pages().length` and `= this.file.name`",
        "![](https://img.example/p.png) ![[A Note]] [[A Note]] [link](https://example.com/x)",
        "<img src=x onerror=y> <script>z</script> <!-- c -->",
        "prov: m8", "### Run 2000-01-01 00:00 (1 message(s))", "**2000-01-01 00:00 -- someone**",
        "%%hidden", "#tag here", "> [!note] callout", "---",
        "plain url https://example.com/a?b=c#frag end"])
    c.execute("INSERT INTO messages VALUES ('h1', 6000, 'conv-group-1', '{}', ?, 'incoming', 'svc-contact-2', NULL, NULL, NULL)", (hostile,))
    c.commit(); c.close()
    run(S, ["--init", "--stream", "g", "--conversation-id", "conv-group-1"])
    run(S, ["--stream", "g", "--plaintext-db", hdb, "--now", "2026-01-05T03:00"])
    dpath = os.path.join(cap(V, "g"), "Signal Capture - %s.md" % time.strftime("%Y-%m-%d", time.localtime(6)))
    d = read(dpath)
    body_lines = d.split("\n")
    assert not re.search(r"(?<!\\)`", d), "unescaped backtick"
    assert not re.search(r"(?<!\\)\[\[", d) and not re.search(r"(?<!\\)<", d)
    assert "![](" not in d and "![[" not in d and "%%" not in d
    assert [l for l in body_lines if l.startswith("prov:")] == ["prov: m1,m2,m3,m4,m5*,m6,h1"]
    assert [l for l in body_lines if l.startswith("### Run")] == ["### Run 2026-01-05 03:00 (7 message(s))"]
    fm_end = body_lines.index("---", 1)
    stray = [l for l in body_lines[fm_end + 1:] if l.startswith((">", "~~~", "```", "---", "#"))
             and not l.startswith(("## Signal Capture - ", "### Run 2026-01-05 03:00"))]
    assert stray == [], stray
    assert " \\#tag" not in d and "\\#tag here" in d
    assert "plain url https://example.com/a?b=c#frag end" in d
    assert "\\[\\[A Note\\]\\] \\<b>x\\</b> \\*\\*" in d
    ok("code fences, inline queries, images, embeds, wikilinks, HTML, comments, tags and markers neutralized; URL kept")
    c = sqlite3.connect(hdb)
    c.execute("INSERT INTO messages VALUES ('m8', 7000, 'conv-group-1', '{}', 'late real message', 'incoming', 'svc-contact-1', NULL, NULL, NULL)")
    c.commit(); c.close()
    r = run(S, ["--stream", "g", "--plaintext-db", hdb, "--now", "2026-01-06T03:00"])
    assert "captured 1 message(s)" in r.stdout and "late real message" in read(dpath)
    ok("a forged prov line in message text does not suppress a later message")
    ids = si.known_msg_ids([si.Path(dpath)])
    assert "h1" in ids and "m8" in ids and len(ids) == 8

    # -----------------------------------------------------------------------
    print("== git guard: nested repos and tracked files ==")
    V, S, DB = make_vault("gitnest")
    run(S, ["--init", "--stream", "g", "--conversation-id", "conv-group-1"])
    os.makedirs(os.path.join(V, "_Private"))
    subprocess.run(["git", "init", "-q", os.path.join(V, "_Private")], check=True)
    r = run(S, ["--stream", "g", "--plaintext-db", DB], rc=1)
    assert "NOT git-ignored" in r.stderr and not os.path.exists(cap(V, "g"))
    ok("vault not a repo, capture folder inside a nested repo: stop")
    V, S, DB = make_vault("gitnest2")
    run(S, ["--init", "--stream", "g", "--conversation-id", "conv-group-1"])
    subprocess.run(["git", "init", "-q", V], check=True)
    open(os.path.join(V, ".gitignore"), "w").write("_Private/\nproj/\n")
    os.makedirs(os.path.join(V, "proj"))
    subprocess.run(["git", "init", "-q", os.path.join(V, "proj")], check=True)
    set_key(note(V, "g"), "capture_dir", "proj/captures")
    r = run(S, ["--stream", "g", "--plaintext-db", DB], rc=1)
    assert "NOT git-ignored" in r.stderr and not os.path.exists(os.path.join(V, "proj", "captures"))
    ok("outer repo ignores a nested repo that would take the captures: stop")
    V, S, DB = make_vault("gittracked")
    run(S, ["--init", "--stream", "g", "--conversation-id", "conv-group-1"])
    subprocess.run(["git", "init", "-q", V], check=True)
    run(S, ["--stream", "g", "--plaintext-db", DB, "--allow-tracked"])
    subprocess.run(["git", "-C", V] + GITC + ["add", "-A"], check=True)
    subprocess.run(["git", "-C", V] + GITC + ["commit", "-q", "-m", "t"], check=True)
    open(os.path.join(V, ".gitignore"), "w").write("_Private/\n")
    r = run(S, ["--stream", "g", "--plaintext-db", DB], rc=1)
    assert "already tracked" in r.stderr
    r = run(S, ["--check", "--plaintext-db", DB], rc=1)
    assert "FAIL capture folders safe from git (1 of 1 not)" in r.stdout
    ok("capture files already tracked: stop, and --check fails")

    # -----------------------------------------------------------------------
    print("== stop signals and leftovers ==")
    child = os.path.join(ROOT, "child_decrypt.py")
    open(child, "w").write(
        "import sys, time, tempfile, shutil\n"
        "sys.dont_write_bytecode = True\n"
        "sys.path.insert(0, %r)\n"
        "import signal_adapter as sa\n"
        "tempfile.tempdir = sys.argv[1]\n"
        "sa.require_macos = lambda: None\n"
        "sa.derive_db_key = lambda d: '00'\n"
        "def slow(enc, key, dest):\n"
        "    shutil.copy(str(enc), str(dest))\n"
        "    open(sys.argv[3], 'w').write('ready')\n"
        "    time.sleep(30)\n"
        "sa.decrypt_to_plaintext = slow\n"
        "try:\n"
        "    sa.open_native(sys.argv[2])\n"
        "except sa.StopSignal as e:\n"
        "    sys.exit(e.code)\n" % HERE)
    sigd = fresh_dir("sig-signal"); os.makedirs(os.path.join(sigd, "sql"))
    shutil.copy(DB, os.path.join(sigd, "sql", "db.sqlite"))
    import signal as _sig
    for signame, code in (("SIGTERM", 143), ("SIGHUP", 129)):
        tdir = fresh_dir("sig-tmp"); ready = os.path.join(ROOT, "ready-" + signame)
        pr = subprocess.Popen([sys.executable, child, tdir, sigd, ready], env=child_env())
        for _ in range(200):
            if os.path.exists(ready): break
            time.sleep(0.05)
        snaps = os.listdir(tdir)
        assert len(snaps) == 1 and os.path.exists(os.path.join(tdir, snaps[0], "plain.sqlite"))
        pr.send_signal(getattr(_sig, signame)); rc = pr.wait(timeout=20)
        assert rc == code and os.listdir(tdir) == [], (signame, rc, os.listdir(tdir))
    ok("SIGTERM and SIGHUP mid-decrypt: clean exit (143 / 129), decrypted copy removed")
    tdir = fresh_dir("sweep")
    for name, age in (("signal-snap-old", 3600), ("signal-snap-new", 0), ("other-old", 3600)):
        os.makedirs(os.path.join(tdir, name)); open(os.path.join(tdir, name, "plain.sqlite"), "w").write("x")
        t0 = time.time() - age; os.utime(os.path.join(tdir, name), (t0, t0))
    assert sa.sweep_stale_temp(tdir) == 1 and sorted(os.listdir(tdir)) == ["other-old", "signal-snap-new"]
    ok("sweep removes only this tool's temp folders older than the limit")
    V, S, DB = make_vault("leftover")
    os.makedirs(os.path.join(TMPENV, "signal-snap-planted"))
    r = run(S, ["--check", "--plaintext-db", DB], rc=1)
    assert "FAIL no decrypted copies left in the temp folder (1 found)" in r.stdout
    shutil.rmtree(os.path.join(TMPENV, "signal-snap-planted"))
    ok("--check fails on any leftover decrypted-copy folder")
    V, S, DB = make_vault("sigall")
    run(S, ["--init", "--stream", "g", "--conversation-id", "conv-group-1"])
    set_key(note(V, "g"), "enabled", "true")
    ready = os.path.join(ROOT, "ready-hook")
    slowhook = os.path.join(ROOT, "hook_slow.py")
    open(slowhook, "w").write("import time\ndef ingest_hook(records, info):\n"
                              "    open(%r, 'w').write('r')\n    time.sleep(30)\n" % ready)
    pr = subprocess.Popen([sys.executable, S, "--all", "--plaintext-db", DB, "--no-notify",
                           "--hook", slowhook], env=child_env(), stdout=subprocess.PIPE)
    for _ in range(200):
        if os.path.exists(ready): break
        time.sleep(0.05)
    pr.send_signal(_sig.SIGTERM); rc = pr.wait(timeout=20)
    logs = os.path.join(V, "_Private", "Signal", "logs")
    assert rc == 143 and not os.path.exists(os.path.join(logs, ".ingest.lock"))
    assert "pass stopped by a signal" in read(os.path.join(logs, "signal-ingest.log"))
    assert "cursor_sent_at: 0" in read(note(V, "g"))
    ok("SIGTERM during --all: lock released, logged, cursor not moved")

    # -----------------------------------------------------------------------
    print("== smaller fixes ==")
    V, S, DB = make_vault("small")
    run(S, ["--init", "--stream", "g", "--conversation-id", "conv-group-1"])
    marker = os.path.join(ROOT, "hook-dry.txt")
    hk = os.path.join(ROOT, "hook_dry.py")
    open(hk, "w").write("def ingest_hook(records, info):\n    open(%r, 'w').write('x')\n" % marker)
    run(S, ["--stream", "g", "--plaintext-db", DB, "--dry-run", "--hook", hk])
    assert not os.path.exists(marker); ok("hook not called on --dry-run")
    r = run(S, ["--make-plist", "--allow-tracked", "--hook", hk])
    pl = plistlib.loads(r.stdout.encode())
    assert pl["ProgramArguments"][-3:] == ["--hook", hk, "--allow-tracked"]
    run(S, ["--make-plist", "--plaintext-db", DB], rc=1)
    ok("plist carries --hook and --allow-tracked; refuses --plaintext-db")
    set_key(note(V, "g"), "enabled", "true")
    r = run(S, ["--check", "--plaintext-db", DB])
    assert "PASS enabled streams whose chat was found: 1 of 1" in r.stdout
    assert "PASS streams with count above 0 whose capture folder is missing: 0" in r.stdout
    set_key(note(V, "g"), "count", "5")
    set_key(note(V, "g"), "conversation_id", '"no-such-chat"')
    r = run(S, ["--check", "--plaintext-db", DB], rc=1)
    assert "FAIL enabled streams whose chat was found: 0 of 1" in r.stdout
    assert "FAIL streams with count above 0 whose capture folder is missing: 1" in r.stdout
    assert "no-such-chat" not in r.stdout
    ok("--check counts chats found and missing capture folders, without ids")
    r = subprocess.run([sys.executable, os.path.join(HERE, "signal_adapter.py"), "--plaintext-db", DB,
                        "--conversation-id", "conv-group-1"], stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, universal_newlines=True, env=child_env())
    assert r.returncode == 0 and "timed message" not in r.stdout and "test message one" in r.stdout
    r = subprocess.run([sys.executable, os.path.join(HERE, "signal_adapter.py"), "--plaintext-db", DB,
                        "--conversation-id", "conv-group-1", "--include-disappearing"],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True, env=child_env())
    assert "timed message" in r.stdout
    ok("adapter command line hides disappearing text unless --include-disappearing")

    # ---------------------------------------------------------------------------
    print("== files: ASCII and Python 3.9 syntax ==")
    for f in FILES:
        src = open(os.path.join(HERE, f), "rb").read()
        assert all(b < 128 for b in src), f
        ast.parse(src.decode(), feature_version=(3, 9))
    ok("all four files ASCII-only and parse as Python 3.9")


try:
    main()
finally:
    shutil.rmtree(ROOT, ignore_errors=True)
print("\nALL PASS: %d checks" % len(P))
