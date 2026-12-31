---
created: 2026-08-18
maturity: working
seed_version: 1.2.0
title: Orientation Flag Sweep - Query Spec
type: guide
updated: 2026-12-27
---
# Orientation Flag Sweep - Query Spec

*The mechanism behind the PI Orientation sweep step. The PI states WHAT the sweep does in five sub-checks; this doc is HOW -- the query, the constants, the per-surface method -- so the PI stays short (PI real estate is scarce). Referenced by PI Orientation Step 6.*

## What the sweep is

At orientation, one step runs five conditionally-gated checks and writes a single compliance-trace line into the session claim stub. It surfaces to the current operator what is already waiting on them -- flags addressed to them, their own stale stubs, newly filed intake and open harvest handoffs, asks and live claims on the coordination board, and the open lines on their Waiting-on checklist -- at the one lifecycle point guaranteed to run in their own session.

## Read-only by design (conscious deviation, pinned)

**The sweep writes nothing to any file's frontmatter. Its only write is its own trace line in the claim stub.** It surfaces flags and their defaults; it does not stamp `flag_status`. Two writers change flag state, both outside the sweep: an explicit operator response during the session (act -> remove the operator's name from `flag_for`; conscious defer -> keep the name, set `flag_status: deferred`), and the session-closer's expiry pass, which is the ONLY automatic writer of `flag_status: expired-unread` (and the only automatic name-clearer).

This is deliberate: an earlier design had the sweep record `flag_status` on overdue items. Reasons: (a) flags are multi-addressee -- one operator's sweep must not stamp status or clear names for co-addressees who have not seen the item; (b) automatic frontmatter writes at orientation, from possibly-concurrent sibling sessions, are a new race surface on shared files (the MCP-concurrency rule exists for exactly this); (c) a cheap read-only sweep is what the "PI real estate is scarce" constraint promised.

Sub-checks (d) and (e) are read-only in the same way: they read the board files and the Waiting-on checklist and write nothing. Picking up, closing or declining an ask is an explicit act (below), never a side effect of the sweep.

## Constants

- **`STALE_STUB_DAYS = 3`** -- a session-claim stub still `status: in-progress` and older than this many days is offered for reconciliation. Rationale: long enough that same-day and next-day work-in-progress is never nagged, short enough that a genuinely dropped stub surfaces within a working week.
- **Live-sibling guard** -- never offer to reconcile a stub whose claim date is today, regardless of age arithmetic. Concurrent sessions in the same project each hold a fresh in-progress stub; the sweep must be structurally incapable of offering to reconcile a live sibling.
- **Flag budget** -- surface at most **5** flags, ordered due-first (see sort), and report the count of the remainder. A wall of flags at orientation trains operators to skip the step.

## Sub-check (a) -- flag sweep [multi-operator projects only]

Solo-operator projects skip the query and report `n/a (solo)` in the trace.

### Query (filesystem-primary; the canonical reference)

Raw-text frontmatter extraction, deliberately NOT a strict YAML parse -- so it still returns fields from files whose frontmatter fails strict parsing (an over-long or unescaped quoted `flag_note` has broken parsing in practice, after which a YAML parser returns empty silently and the flag reads as absent). Exact-match against the extracted `flag_for` list, so `operator:` and `flag_by:` never produce false positives. No result cap.

```python
import os, re

STALE_STUB_DAYS = 3

def read_through_frontmatter(p):
    """Return the file text through its closing frontmatter fence, or the
    first 8 KB if the file has no frontmatter. NO byte cap on the block:
    an edit_log-heavy frontmatter can exceed 8 KB (live catch: 10 KB on a
    project ledger carrying the queue's only dated flag), and a capped
    read silently drops the flag."""
    with open(p, encoding='utf-8-sig') as fh:
        t = fh.read(8000).replace('\r\n', '\n').replace('\r', '\n')
        if not t.startswith('---\n'):
            return t
        while not re.search(r'\n---(\n|$)', t[4:]):
            more = fh.read(8000)
            if not more:
                break
            t += more.replace('\r\n', '\n').replace('\r', '\n')
    return t

def sweep(root_dir, operator=None):
    """Return flag rows for a project tree; filter to one operator's queue if given."""
    rows = []
    for root, dirs, files in os.walk(root_dir):
        if 'xArchive' in root:
            continue
        for f in files:
            if not f.endswith('.md'):
                continue
            p = os.path.join(root, f)
            try:
                # utf-8-sig strips a BOM; CRLF/CR normalized so ^---\n matches;
                # reads to the closing fence, never to a byte cap.
                t = read_through_frontmatter(p)
            except Exception:
                continue
            m = re.match(r'^---\n(.*?)\n---', t, re.S)
            if not m:
                continue
            fm = m.group(1)
            if 'flag_for' not in fm:
                continue
            names = []
            mm = re.search(r'^flag_for:[ \t]*(\S.*)$', fm, re.M)   # inline form
            if mm:
                val = mm.group(1).strip()
                names = [n.strip(' []\'"') for n in val.split(',') if n.strip(' []\'"')]
            else:                                                   # block-list form
                # [ \t]* (not +) so zero-indent block list items are caught too.
                mb = re.search(r'^flag_for:[ \t]*\n((?:[ \t]*-[ \t]*.+\n?)+)', fm, re.M)
                if mb:
                    names = [x.strip(' \'"') for x in re.findall(r'-[ \t]*(.+)', mb.group(1))]
            def field(name):
                fmm = re.search(r'^' + name + r':[ \t]*(.*)$', fm, re.M)
                if not fmm:
                    return ''
                v = fmm.group(1).strip().strip('\'"')
                # YAML null literals (e.g. flag_due: null, written by
                # properties editors) mean "absent", not the string 'null'.
                return '' if v.lower() in ('null', '~', 'none') else v
            rows.append({'path': p, 'flag': field('flag'), 'flag_by': field('flag_by'),
                         'flag_due': field('flag_due'), 'flag_default': field('flag_default'),
                         'flag_status': field('flag_status'),
                         'flag_for': names})
    if operator:
        rows = [r for r in rows if operator in r['flag_for']]
    return rows

# Sweep-step usage:
rows = sweep(project_root, operator='<current operator first name>')
# Empty flag_due sorts LAST (sentinel), then due-first, then flag date.
rows.sort(key=lambda r: (r['flag_due'] or '9999-12-31', r['flag'] or '9999-12-31'))
top = rows[:5]
remainder = len(rows) - len(top)
```

Five corrections applied over the original reference implementation: **no byte cap on the frontmatter read** (the original read the first 8,000 bytes of each file; a frontmatter block whose `edit_log` has grown past that -- 10 KB on one project's Active Threads ledger -- never reaches its closing fence, so the `^---\n(.*?)\n---` match fails and the flag is silently absent. That file carried the queue's only dated `flag_due`, addressed to four operators, and every surface missed it. `read_through_frontmatter()` reads to the fence. Live-corpus catch, 2026-08-26. Any other reader of `flag_for` -- a notice board, a dashboard script -- must be checked for a sibling cap); **CRLF/BOM normalization** (`utf-8-sig` + newline normalize, so files saved on Windows or with a BOM are not silently skipped by the `^---\n` anchor); **zero-indent block lists** (`[ \t]*` not `[ \t]+`, so a `flag_for:` list whose items sit at column 0 is parsed); **empty-due-last sort** (a sentinel high date so flags without a `flag_due` fall to the end rather than sorting ahead of dated ones); **null-literal normalization** (a YAML null literal -- `null`, `~`, `None`, as properties editors write for an empty date field -- is treated as field-absent, never as a date string; without this, a `flag_due: null` file counts as dated and sorts by the literal string, which lands last only by lexicographic luck (letters sort after digits, so `NULL` and `None` land last too) -- and the item still counts as dated, a phantom due date. Live-corpus catch, 2026-08).

Surface each of `top` with title (filename), `flag_note`, `flag_by`, `flag`, and `flag_due`; on any item past `flag_due`, show its `flag_default` (what happens on silence). Then state the `remainder` count.

### Flags you set (same gate, same pass)

The same walk also lists the live flags this operator set. A row is "set by you" when its `flag_by` equals the current operator. The files hold only what is still open: an operator who acts on a flag is removed from `flag_for`, and the whole flag block is removed when `flag_for` is empty. So a flag that is gone has been answered, and who answered or who deferred cannot be read back. `flag_status` is one field for the whole flag, not one per person.

```python
from datetime import datetime, timezone
today = datetime.now(timezone.utc).strftime('%Y-%m-%d')
mine = [r for r in sweep(project_root)            # unfiltered: every addressee
        if r['flag_by'] == '<current operator first name>' and r['flag_for']]
mine.sort(key=lambda r: (r['flag_due'] or '9999-12-31', r['flag'] or '9999-12-31'))
open_count = len(mine)
overdue = sum(1 for r in mine if r['flag_due'] and r['flag_due'][:10] < today)
```

Surface the top 5 of `mine` (same budget and sort as above) with title, the names still on `flag_for`, `flag_status`, and `flag_due`, marking each one past due; then state the count of the rest. Trace part, inside the flag fragment: `by-you: W open, X overdue` (W = `open_count`, X = `overdue`). Solo projects skip this with the rest of (a): `n/a (solo)` covers it. (2026-12)

### Fallback (surfaces without filesystem access)

Where an instance cannot run the script (no shell / no filesystem tool), use the MCP frontmatter search for `flag_for` as a candidate finder, then confirm each hit with `get_frontmatter`. **Treat a grep-matched file whose `get_frontmatter` returns empty as a parse failure, never as fields-absent** -- that is the silent-`{}` case above, and it is a real flag the fallback would otherwise drop. The MCP search also caps results, so on a large backlog the filesystem path is the only complete one; the fallback is a degraded mode, not an equivalent.

The degradation is not only caps and empty-`{}` results: **the MCP can serve non-empty but wrong content for files that arrived by repo sync and were never opened locally.** Field case (2026-09-02, confirmed in an earlier session): an operator's disk copy was byte-identical to source (no BOM, zero CR, clean fences) while the same file read through the MCP came back CRLF throughout - frontmatter unparseable, every `flag*` field invisible, on the same machine where other files' full flag clusters parsed cleanly. A stale or transformed serving-layer copy cannot be detected from inside the MCP path, and it targets precisely the highest-value flags (notes freshly synced from another operator, never yet opened by the recipient). So on a multi-operator project, any flag-load-bearing read - the sweep, a dashboard, a watch row - must use the filesystem path; the MCP fallback is only for surfaces with truly no filesystem access, and silence from it is never evidence of absence.

## Sub-check (b) -- stale-stub reconciliation [all projects, incl. solo]

Among the session-log stubs already listed at claim time (PI Step 3a), select those that are `status: in-progress`, owned by the CURRENT operator, older than `STALE_STUB_DAYS`, and NOT claimed today (live-sibling guard). For each, offer to **mark it abandoned with a one-line reason** -- offer only, never auto-author, and never touch another operator's stub.

v1 is detect + offer + mark-abandoned. Backfill-and-close (reconstructing the entry from the stub's git-commit window) is a later build gated on the git-reconstruction helper; a v1 that "closed" a stale stub without it would be a pattern-matched session close, which the lifecycle-skill rule forbids.

**Device disk (one line, same check).** When the session has a device shell, run `df -h /sessions; df -i /sessions` once at orientation. If space or file entries are at 70% or more, tell the operator in the orientation message. At 80% or more, say that the disk swap must be planned now (Cowork Build Environment, 8.0 Device Bridge, the session-disk bullet). If the disk is under about two weeks old and already above 50%, say that something is filling it fast, and point to the session-disk bullets in Cowork Build Environment 8.1. A `device_bash` that fails on every call is itself the signal (8.0). Surfaces without a device shell skip this line. It does not change the trace: report it in the orientation message, not as a new trace fragment. (2026-11)

## Sub-check (c) -- intake what's-new [optional, cheap]

List the project's intake folders and surface items added since the last session. **Comparison anchor:** an item is "new" if its frontmatter `created` date is on or after the date of the most recent session-log entry (fall back to file mtime where `created` is absent). Anchoring on the last log entry's date -- not "since I last looked" -- makes two instances compute the same answer. Intake folders for DataWizard: `Feature Requests/`, `Bug Reports/`, `Skill Requests/`, `Intake Queue/` (the canonical intake registry; see the Conventions Registry).

**Harvest handoffs (one line, same check).** Also list the open lines marked `<!-- harvest-handoff -->` in this project's 0.5 Action Items: an unticked line (`- [ ]`) carrying the marker is a hub section, or other routed content, waiting for this project (harvest-router Step 6; the accept step is in the transcript-harvest skill, "Accept a hub section"). When the 0.5 is a sectioned shell, read the section files it embeds - the lines live there, not in the shell. Read from the filesystem where it is available (the reasons under sub-check (a)). Surface each open line with its date and source list. This line runs even when the folder listing above is skipped: it is one file read, and a handoff missed here is missed until someone opens the 0.5 by hand. It does not change the trace: report open handoffs in the orientation message, not as a new trace fragment. (2026-11)

## Sub-check (d) -- board sweep [all projects]

The coordination board (Conventions Registry, "Coordination board") holds cross-project asks and write claims for the whole vault. The sweep reads two of its markdown board files: the index and this project's own inbox. Steps:

1. **Source.** Two files in `<vault>/<board_dir>/` (`board_dir` from `Vault Config.md`, default `_Coordination/`): the index `Board.md` and this project's inbox `Inbox/<ABBR>.md`. The inbox holds the asks addressed to this project alone; the index holds asks to two or more projects or to `all`, every claim, and hand posts the render has not moved yet. Filesystem reads only, never MCP (the fallback reasons under sub-check (a) apply: a stale or empty MCP read would look like an empty board). No `Board.md`: the trace fragment is `board: n/a (no board)`. No inbox file: nothing waits for this project alone; read the index only. **No board versus not reachable.** "No board" means the vault root can be read in this session and holds no `<board_dir>/Board.md`. When the board folder cannot be read in this session at all - the vault root is not connected or mounted (for example, only the project folder is connected), the read fails with a permission or mount error, or the path does not resolve - the fragment is `board: n/a (not reachable)`, and the operator is told in the orientation message which folder to connect. Never report a board you cannot read as empty or as "no board": an unread board hides every ask waiting for this project. (2026-12)
2. **Blocks.** Read the blocks under `## Live` only, in both files. A block starts at `### B-NNNN ask - <summary>` or `### B-NNNN claim - <summary>`; its fields are `- key: value` lines, several per line separated by ` | `. The grammar itself lives in the board's own header.
3. **Asks.** Count the asks in your inbox plus the asks in the index `## Live` addressed to this project or `all`, each id once (after a crash a block can briefly sit in both files). Keep asks whose `status` is `open` or `picked-up` and whose `to` list (comma-separated, case-insensitive) holds this project's abbreviation or `all`. Leave out an ask that this project posted itself (its `by` field starts with this project's abbreviation): your own post to `all` or to several projects waits on the others, not on you. Skip an awareness ask whose `- seen_by:` line already holds this project's abbreviation (this project has seen it; the list is comma-separated, case-insensitive). After a render, lapsed awareness asks do not show: the render closes an open awareness ask 30 days after its `posted` time (Conventions Registry, "Coordination board"). Sort: dated `due` first (earliest first), then undated; within that, oldest `posted`, then lowest id. Surface the top **5** (id, status, by, posted, due, summary, note path) and state the count of the rest.
4. **Claims.** Claims are in the index. A claim is live when `status: held` AND now (UTC) is before `heartbeat` + `ttl` minutes - never trust `held` alone; the board files can lag the clock. Surface every live claim, any project (a claim on a store you write blocks your scripts either way): id, target, by, expiry, reason. A `held` claim already past its TTL is listed once as "expired, awaiting expiry" and is not counted; the next render marks it expired.
5. **Unreconciled.** If either file has an `## Unreconciled` section, say so in one line ("N board blocks unreconciled - see Board.md", or the inbox). Those are hand blocks the last render refused; they are not counted in the trace, but they are never dropped silently.
6. **Trace fragment**, appended to the compliance trace: `| board: N asks (M shown), K live claims` - N asks addressed to this project, M = min(N, 5), K live claims.

**Mac-side and Claude Code equivalent:** `python3 "<scripts>/board.py" sweep --project <ABBR>` prints the same lines and the trace fragment from the table; it skips the same seen_by asks and prints how many it hid. The trace format is unchanged. Global options (`--db`, `--vault`, `--board-dir`, `--now`) go BEFORE the subcommand: `python3 "<scripts>/board.py" --db <path> sweep --project <ABBR>`. The table and the board files agree after every render; between renders the board files can carry hand rows the table has not folded yet.

**Acting on an ask** (an explicit act, never part of the sweep). By hand, in the board file where the block is - the index or your inbox (Cowork sessions never write the table - ruling R4 in the Registry entry): edit the block's `status` (`picked-up`, `done`, `declined` or `stale`), add `- picked_by: <session>` or `- closed: <UTC time>` as fits, and set `- updated:` to now (UTC); the next render folds it in. A forgotten `updated` loses to the table and shows as `table wins` on the next render. Mac-side: `python3 "<scripts>/board.py" pickup B-NNNN --by <session>` (likewise `done`, `decline`, `stale`). Hand edits in `## Unreconciled`: a render leaves an HTML comment (`<!-- refused: ... -->`) between a refused block and the next heading; add new fields directly after the block's `updated:` line, never at the block's end, or they land after the comment and read as the next block's. The same care applies in `## Live`: a block ends at the first blank line after it, not at the next `### ` heading. For the last block under `## Live`, a search for the next `### ` runs past the `## Recently closed` heading, and an appended `updated:` or `resolution:` line then lands under the wrong heading. Find the end by the first blank line (or the next `## ` or `### `, whichever comes first), or add the field directly after the block's `updated:` line. (2026-10)

## Sub-check (e) -- Waiting-on checklist [all projects]

Each project keeps one dated Waiting-on checklist: rulings and small tasks waiting on the operator, one line per item (Conventions Registry 23.0, Tracking Model). The sweep counts its open lines and names the oldest, so these items do not fade between sessions. Read-only, like (d).

1. **Where it is.** The checklist's home is set per project: a section of the Backlog or of the 0.5 Action Items, headed for the waiting-on items (for example `## Waiting on <operator>` or `## Waiting-on`). The project's 0.0 Project Guidelines names the file and heading when it is not obvious. A checklist that has outgrown its file continues in other files; each file's intro or closing line names the next; where the shell has a grow line with a stream, the embeds of that stream are the chain. Read every file in the chain, and only the checklist section in each (from its heading to the next heading of the same or a higher level) - other open tasks in the same file are not checklist lines. Read from the filesystem where it is available (the reasons under sub-check (a)).
2. **What an open line is.** A top-level task line in the checklist section that starts `- [ ] `. Ticked lines (`- [x]`) are done; lines are ticked, never deleted. A line that carries an answer or a note but is still unticked is open. Indented sub-items are part of their parent line and are not counted on their own.
3. **Which date counts.** The date the line was added: the `YYYY-MM-DD` at the start of the line text (the landing rule writes `- [ ] YYYY-MM-DD - <item>. Source: <session>.`). Dates inside later annotations do not count. The oldest line is the open line with the earliest added date. An open line with no leading date is counted, does not set the oldest date, and is reported as undated in the orientation message.
4. **Show.** In the orientation message: the open count and the oldest line (its date and first words). The full list stays in the checklist; the sweep does not copy it.
5. **Trace fragment**, appended last: `| waiting: D open, oldest YYYY-MM-DD`. No open line: `| waiting: 0 open`. The project has no checklist: `| waiting: n/a (no checklist)`. The checklist file cannot be read in this session: `| waiting: n/a (not reachable)`, and tell the operator, as in (d).

```python
import re

def waiting(files, heading=r'Waiting'):
    """Count open top-level lines in the checklist section of each file."""
    open_count, dates, undated = 0, [], 0
    for p in files:
        with open(p, encoding='utf-8-sig') as fh:
            t = fh.read().replace('\r\n', '\n').replace('\r', '\n')
        m = re.search(r'^(#{1,6}) ' + heading + r'.*\n', t, re.M)
        if not m:
            continue
        level = len(m.group(1))
        rest = t[m.end():]
        end = re.search(r'^#{1,%d} ' % level, rest, re.M)
        section = rest[:end.start()] if end else rest
        for line in re.findall(r'^- \[ \] (.*)$', section, re.M):
            open_count += 1
            d = re.match(r'(\d{4}-\d{2}-\d{2})', line)
            if d:
                dates.append(d.group(1))
            else:
                undated += 1
    return open_count, (min(dates) if dates else None), undated
```

(2026-12)

## The compliance trace (always written)

Write ONE line into the claim stub every orientation, unconditionally, including the running PI version. Gated-off checks report their gate rather than being omitted -- a missing line is a broken sweep, and must stay distinguishable from "nothing was waiting."

```
flag sweep [PI v5.0]: 3 surfaced, 1 handled, 0 deferred, by-you: 2 open, 1 overdue | stubs: 1 stale, 0 reconciled | intake: 2 new | board: 2 asks (2 shown), 0 live claims | waiting: 4 open, oldest 2026-10-17
```

Solo-project example: `flag sweep [PI v5.0]: n/a (solo) | stubs: 0 stale, 0 reconciled | intake: 0 new | board: 1 asks (1 shown), 0 live claims | waiting: 12 open, oldest 2026-10-17`.

Gated-off example (board folder not connected, no checklist): `flag sweep [PI v5.0]: n/a (solo) | stubs: 0 stale, 0 reconciled | intake: 1 new | board: n/a (not reachable) | waiting: n/a (no checklist)`.

The version in brackets is the running PI version as its header shows it, suffix included: a pilot copy pasted as `5.0-local` prints `[PI v5.0-local]`, so pilot stubs can be told apart from others on disk. Five fragments, always in this order: flags, stubs, intake, board, waiting. The session-closer carries this line forward when it overwrites the stub at close, so even a session that never closes leaves the sweep record on disk.
