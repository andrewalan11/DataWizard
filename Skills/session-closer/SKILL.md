---
name: session-closer
description: >-
  Use at the end of every session to write the session log entry. Triggers on:
  'let's wrap up', 'close out the session', 'write the session log', 'we're done
  for today', end of any work session. Also triggers when the user says 'let's
  pick up where we left off' in a new thread and there's no log entry for the
  previous session.
type: skill
updated: '2026-12-03'
origin: 'DW-S158 2026-06-08 - backfilled from the earliest edit_log entry (D127)'
version: '4.13.1'
edit_log:
  - 'DW-S564 2026-12-01 - v4.13.0: static 0.2 page or legacy shell; closed in UTC; keep the claimed number; multi-operator rules in references/multi-operator-flags.md (read at Step 0); apostrophe fix'
  - 'DW-S552 2026-12-01 - v4.12.1: conditional reads at Steps 2.6 and 3.14; Step 3.8 no trim at close; Step 4.5 starter prompt (references/close-out-chat.md); wording nits'
  - 'DW-S539 2026-11-25 - review fixes and operator tier rulings (Step 0 table, Step 1 both tiers, Step 3 amend reminder, Step 4 lite clause; review 2: Step 0 row 3.12)'
  - 'DW-S539 2026-11-25 - v4.12.0: size pass - detail moved to references (stub-and-collision, active-threads-ledger, common-mistakes, board-at-close, metadata-and-links, review-reports-and-plants, infrastructure-at-close); Step 0 tier table'
  - 'DW-S564 2026-12-01 - review fixes'
  - 'DW-S574 2026-12-03 - v4.13.1: approved should-fixes (Backlog item while a release is staged, mv, orphan sweep result, edit_log quoting pointer, flag prompt in chat)'
---

# Session Closer Skill

Reference files sit in `references/` beside this file. Read one only when a step says so - the binding rule is always stated here, the reference holds the procedure. Claude Code / Sidecar: use the relative path. Cowork (Obsidian MCP): `_DataWizard/Seed/Skills/session-closer/references/<file>.md`. Version history: `references/changelog.md` (not read at close).

## Overview

Writes the session log entry at the end of every work session. The session log entry is the primary handoff mechanism — the next instance reads it during orientation and picks up where this session left off. There is no separate handoff briefing. The session log IS the handoff.

## When to Use

- End of any session (user says "let's wrap up," "close out," "write the session log," "we're done")
- At a natural break point when the user wants to capture progress before continuing
- If you notice the session has done significant work and no log entry has been written yet

### When NOT to Use

- Mid-session status updates (just talk in chat)
- Updating action items only (do that as part of closing, or separately)

## Session Identifier Format

Session identifiers vary by project type. Check the project's 0.0 Project Guidelines -- if it lists multiple operators, use multi-operator format.

| Item | Solo-operator (sequential numbering) | Multi-operator (composite ID) |
|---|---|---|
| Session ID | `S{N}` (e.g. `S113`) | `PROJ_YYYY-MM-DD_INITIALS_NN` |
| File name | `NN.0 Session N - Brief Title.md` (e.g. `99.0 Session 113 - Brief Title.md`) | `WV_2026-06-10_AA_01 - Brief Title.md` (session ID as prefix, no section number) |
| Heading | `## Session N: YYYY-MM-DD (Brief Title)` | `## WV_2026-06-10_AA_01: Brief Title` |
| Frontmatter title | `"Session N - Brief Title"` | `"WV_2026-06-10_AA_01 - Brief Title"` |
| Frontmatter section | `N` (integer) | `"WV_2026-06-10_AA_01"` (the full session ID as a string) |
| Edit log entry | `ProjectAbbrev-S{N} YYYY-MM-DD` (e.g. `DW-S113 2026-06-10`) | `WV_2026-06-10_AA_01` (date is embedded, no need to repeat) |
| Thread name | `checkmark ProjectAbbrev SNN - description` | `checkmark WV_2026-06-10_AA_01 - description` |

Multi-operator ID parts: `PROJ` -- project abbreviation (e.g., `WV` for Weave); `YYYY-MM-DD` -- session date; `INITIALS` -- operator's initials from the operator registry in 0.0 Project Guidelines; `NN` -- daily sequence number, always two digits, starting at `01`, present even for the first session of the day.

To claim a session ID during orientation, list the session log folder for files matching today's date and your initials (e.g., `WV_2026-06-10_AA_*`), and pick the next NN.

Throughout this skill, examples use solo-operator format. For multi-operator projects, substitute the corresponding format from this section.

## How to Close a Session

### Step 0: Choose the close tier

Pick **lite** or **full**, and state which you chose (D98). **Lite** is for sessions with no new conventions, no harvest, and few file touches; the lite preconditions make the skipped steps no-ops. **Full** is everything below: use it whenever the session established or changed a convention, did harvest, made decisions, or touched many files.

| Step | Lite | Full |
|---|---|---|
| 1 Review (with the synthesis check), 2.5, 2.6, 3 (write; embed only on a legacy shell), 3.8, 3.14, 4.5, 5 | yes | yes |
| 2 Draft the entry | What happened / Learnings-if-any / What's next | yes |
| 3.5 Knowledge transfer | tracking-claim verification only (the landing rule needs it) | yes |
| 3.6, 3.10, 3.11 | skip | yes |
| 3.7 Residual value (harvest) | skip | yes, harvest sessions only |
| 3.9 Section-shell sync | yes | yes; orphan sweep only on a solo legacy shell |
| 3.12 Operator field / team flag prompt | operator field only | yes (team flag prompt: multi-operator only) |
| 3.13 Flag expiry pass | skip | yes, multi-operator only |
| 4 Infrastructure files | the landing rule (required); you may check off an action item you completed; tool inventory and gate queue only if the session designed, built, brought live or decided something they cover (usually then a full close) | yes |

When in doubt, go full. State the chosen tier in one line before proceeding (e.g. "Closing S196 as a full close -- touched the closer skill plus several infra files").

**Two or more operators (0.0 lists them): read `references/multi-operator-flags.md` now** (Steps 3.8, 3.9, 3.12, 3.13, 4). **0.2 page form:** `log_view: folder` in its frontmatter = static page; no field = legacy shell (the default).

### Step 1: Review the session

Scan the conversation for:
- What was accomplished (files created, modified, moved, decisions made)
- What was discussed but not yet acted on
- Any problems encountered and how they were resolved
- Patterns discovered, assumptions confirmed or invalidated, tool behaviors learned

**Cross-cutting synthesis first (both tiers).** If this session involved multi-item analysis (research batches, triage passes, cross-doc comparisons), have the cross-cutting findings been captured? If the thinking hasn't been written down yet (as an integration memo, design doc update, or explicit "Learnings" entry), capture it now -- before the session log, not after. Rationale: synthesis degrades across context boundaries but mechanical execution doesn't -- synthesis and cross-item pattern recognition are the first capabilities to degrade as a context window fills, while tool use and file operations are the last; capturing the thinking before the mechanical close steps protects the part that is most at risk.

### Step 2: Draft the session log entry

Write the close artifacts directly to the vault -- no pre-write approval gate for routine closes. The chat deliverable is exactly two things: the **files touched** (created / updated / moved) and **What's next**; log-entry composition, frontmatter stamping, edit_logs and ledger updates happen in the vault, not in chat.

**Always stop and ask before writing judgment-class items:** a Decision Log entry or a change note to one (it guides future sessions), a status change on someone else's work (you speak for another operator), or a claim about what a third party said (misattribution risk). The gate sits only where a write is irreversible or speaks for others; a blanket gate everyone silently skips erodes the rules that matter (ceremony diet, S196). Scope: the close ceremony only -- the PI Working Rules (share plan first, show edits) still govern live working sessions. When proposing a Decision Log entry, ask the operator: Binding or Working approach (optional; Conventions Registry 13.0).

**A proposed Decision Log entry is written down before close.** When a Decision Log entry still waits for approval at close, write its proposed text into the session entry (a "Proposed decision" block) or into a working doc the entry links, so the next session can approve it as written. Text shown only in chat is gone when the thread ends. (Community Stack, 2026-10)

> **Harvest sessions:** the end-of-harvest checklist (which includes a session log update) may already have written part of the entry. Check before drafting; if so, add Learnings and What's Next to the existing entry rather than writing a full one.

Read `references/output-format.md` now for the entry templates, and `references/common-mistakes.md` now, before drafting. The What's next template opens with the landing check: run the Step 4 landing rule (re-read the previous What's next) before you draft, so the check is written with the entry, not patched in after.

### Step 2.5: Frontmatter validation

Before writing, verify all required frontmatter fields are present. Required fields for session log entries:

- `title` (format: Session Identifier Format, "Frontmatter title")
- `type: project-doc`
- `parent` (wikilink to the 0.2 page, which keeps its name)
- `section` (format: Session Identifier Format, "Frontmatter section"; solo: a whole number, unquoted -- a quoted value sorts as text)
- `created` (YYYY-MM-DD)
- `updated` (YYYY-MM-DD)
- `operator` (human operator's first name -- see Step 3.12)
- `seed_version` (the `seed:` value from `_DataWizard/Seed/VERSION.md`, read during orientation)
- `origin` (the creation entry, immutable -- the same entry `edit_log` is seeded with; YAML Schema, Creation-Time Metadata Contract)
- `edit_log` (this session's identifier, e.g. `'DW-S196 2026-06-22'` -- required on section files)
- `closed` (close time in UTC, every close, from `date -u +%Y-%m-%dT%H:%MZ`, e.g. `2026-11-30T15:42Z`; keep `session_closed:` where the project uses it -- YAML Schema 1.0)

`seed_version` comes from VERSION.md at orientation -- never hardcode it from template examples; it makes team Seed currency visible (a stale version shows at a glance). The former `datawizard_protocol_version` pin is retired (D93); do not add it. Add any missing field before writing; never write an entry with missing required fields -- especially `operator`, which powers team dashboards and authorship queries and is easy to omit when pattern-matching from older logs.

### Step 2.6: Active Threads ledger

Every close maintains the roster of open parallel arcs somewhere. There are exactly two modes, and dropping the roster is never an option:

- **(a) The project has an Active Threads ledger** -- a vantage-independent roster of open parallel arcs kept as its own file (DataWizard: `{home}/_Sections - {Project}/Active Threads - {Project}.md`, embedded in the `0.5` action-items shell). Maintain it **in place**: patch touched, resolved and new arcs; never regenerate it from scratch; never write the roster into the session-log entry (the entry carries a one-line pointer, see Output Format). When an arc was touched, opened or resolved this session, read `references/active-threads-ledger.md` for the per-arc procedure.
- **(b) No ledger exists** -- you MUST maintain the legacy in-entry roster inside the session-log entry. Read `references/no-ledger-roster.md` now. Detecting that no ledger exists selects mode (b); it does not discharge the roster obligation. (Field failure, 2026-07, multi-operator project.)

**`next:` is the owed list:** one short line per item the arc still owes, current state only, not a story of this session; an owed item stays until it is done or has its own tracking line - work on one item does not push the others off (schema: Conventions Registry, "Active Threads ledger row schema"). The ledger lists **all** open arcs regardless of this session's focus -- do **not** deduplicate it against "What's next" (D105). Verify each patch landed (Working Rule 5).

**Standing proposals: check before carrying, strike on resolution.** A line that recurs across handoffs ("consider building skill X", "the Y refresh is still pending") is not evidence that anything happened - it is evidence that each closer copied it from the last one. Before carrying such a line forward, check whether it has resolved (a skill built, a report reviewed, a gate cleared); when it has, strike it explicitly in this entry rather than letting it drop silently, so the next reader knows it ended rather than wondering if it was lost. (DataWizard, 2026-08)

**Side-quest sessions.** When the session was a side quest (frontmatter `stream: side-quest`), its continuation belongs here as a named thread -- and its "What's next" must carry the *main arc* forward unchanged rather than the tangent. See the `side-quest` skill.

### Step 3: Write the close artifacts

Write the entry directly (judgment-class items excepted -- see Step 2). Read `references/stub-and-collision.md` now: it holds the full stub, rename, embed and collision procedure.

**Same-day resume: amend, do not split.** If work resumes after a close on the same day, amend the existing entry (retitle if its scope grew) rather than opening a second; a new entry only when the day rolls over, or the work is a separate workstream and the earlier entry is already committed (`references/common-mistakes.md`).

The must-do sequence:

1. **Re-list the whole session log section folder before writing** -- never a truncated listing (`ls | head`, newest-first caps) -- and confirm your identifier is not already taken; if another instance took it since orientation, move to the next free one. Keep the number your stub claimed; re-list the folder only to check nobody else holds it. No stub: highest in use plus one. Do not read 0.2 for numbers.
2. **Stub: confirm it is yours, then overwrite it.** Match the stub's `claim_id` to the one you stamped at orientation (if absent: its focus line and `operator`). Never overwrite a parallel instance's in-progress stub (the S178/S179 collision); if it isn't yours, leave it and claim the next free identifier. Once yours, overwrite it in place with the full final entry (complete frontmatter, no `claim_id`, no `status: in-progress`), **carrying the orientation sweep trace line forward** (PI Orientation Step 6; a lost trace reads as a broken sweep), then rename it to the final title with `move_note` (or `mv` in the device shell). No stub: write the section file with the final title directly.
3. **Verify the rename landed**: re-list the folder; the final filename exists and the "in progress" one is gone. Retry once; if it still fails, keep the stub filename, tell the user, use the on-disk filename in sub-step 4, and rename it next session.
4. **0.2 page: static or legacy.** Static page (`log_view: folder`): add nothing; the folder is the log. Legacy shell: add one embed line for your own entry (reverse-chronological position), using the filename verified in sub-step 3; replace an old stub embed rather than duplicate it. With two or more operators, do not stamp the shell (Registry 40.0, Shells).

A collision found after writing: renumber *your own* file only, never anyone else's, and update every reference in one pass (procedure in the reference). A project whose session log is still a flat file: skip the section file and embed steps and patch the entry into it below the header, above existing entries (reference, "Flat-file fallback").

### Step 3.5: Knowledge transfer check

**Before moving to infrastructure updates, triage each learning from this session.**

> **Header variant.** A `### Findings` header (with inline `finding:` / `pattern-discovered:` tags) is learnings-equivalent: triage those items the same way (downstream meta-learning scans do too). Prefer `### Learnings` for new entries, but don't rewrite an inherited `### Findings` entry just to rename the header.

The session log is a handoff document, not a knowledge store: future instances read the last 2-3 entries for orientation, then work from design docs and skills, so detailed findings, patterns, tool evaluations and architectural implications belong where they will meet them during task-specific work. A finding that exists only in the session log will likely be missed. For each finding, decision, or detailed context that emerged during the session, ask "would a future instance working on [relevant topic] find this in the doc they'd naturally read?" and classify it:

- **Session-log-only**: Routine or one-off (e.g., "tool X was slow today," "retried three times before patch landed"). No further planting needed.
- **Design-doc**: Technical finding that future task-specific work needs: plant it in the specific target doc (e.g. a build edge case goes in the relevant design doc, not just the session log).
- **Skill-update**: Process improvement that should change how a skill works. Patch the skill now or add a specific action item naming the skill and what to change.
- **Protocol-update**: Convention change that affects all projects. Handled by Step 3.6 (convention-change check) -- flag it there if not already caught.
- **Environment / tool-behavior**: a platform, MCP, sandbox, git, or shell gotcha. Never session-log-only. When the session produced one, read `references/review-reports-and-plants.md` now (cluster members, close-the-source detail), then plant each one now in the **Platform and Environment Behaviors** cluster, in the guide it fits, one line with `(project, YYYY-MM)` provenance; while a Seed release is staged (pinned hashes) or Seed writes are on hold, record it as a Backlog item to plant once the release lands. **When the behavior came from another project** (an exchange note or a board ask), close the source note and its board ask in the same pass as the plant. (DataWizard, 2026-10)

**Insight-capture awareness.** If the insight-capture skill ran mid-session, start from its report of what was planted where and verify nothing new surfaced since, rather than a from-scratch triage. Otherwise do the full triage.

**Planting verification.** For each design-doc or skill-update learning, confirm the patch actually landed in the target before closing (not "did you think about it"). If not, plant it now or add a specific action item with the target file path.

**Tracking-claim verification.** Check tracking claims the same way. Every "tracked in", "queued in", "folded into" or "see `<list>`" claim in the entry (Learnings, What's next, the landing check) must resolve to a line that exists on disk now. Re-read the target file, find the line, and quote its bold title, id or first few words in the entry. If the line is not there, write it now or remove the claim. A claim written from memory is the worst leak: the log says the item is safe when no list holds it. (DataWizard, 2026-10)

**Backlinks.** In Learnings, note where each planted learning went (e.g., "See Editorial Technical Notes > Frame Rate section for full detail"), so the log is a discovery record pointing to where the substance lives.

This is not optional. Do not ask the user -- run the triage yourself. If everything has been transferred, move on silently.

> **Harvest sessions:** the whole session is knowledge transfer (every chunk writes findings into destination documents), so it is knowledge-transfer-complete in a way design or build sessions aren't. Still run the triage: verify nothing remains only in chat.

### Step 3.6: Convention-change check

**Ask yourself (and surface to the user if yes):** "Did this session establish or change any conventions, folder patterns, naming rules, or structural practices that differ from what the protocol docs currently say?"

If yes, do one of:
1. Update the relevant protocol docs now (the Conventions Registry, YAML Schema, or whichever docs describe the old convention), OR
2. Add an explicit action item naming the *specific docs* that need updating -- not just "update protocol" but "update the Conventions Registry's X entry and the YAML Schema's Y field."

If a Decision Log entry was written this session, verify its `Protocol updated:` flag is accurate.

This step catches drift at the source (the _ prefix migration, S58-S63).

### Step 3.7: Residual value check (harvest sessions)

**For sessions that included harvest work**, re-scan each harvest source before closing for remaining value: threads deprioritized in the main pass, tangential insights, content for a different project than the primary target, novel language or framings not yet flagged as lexicon candidates, and tensions or disagreements you may have flattened. If you find more, do another harvest pass before the infrastructure updates.

This is not optional: instances consistently underestimate residual value on first pass. Step 3.5 asks whether findings got planted in the right docs; this step asks whether you got everything out of the source.

> **Non-harvest sessions:** Skip this step entirely.

### Step 3.8: Metadata verification

Read `references/metadata-and-links.md` now: it holds the array-append and link-check procedures.

**Two or more operators: never stamp shared multi-writer files at close** (skip items 2-4; Registry 40.0) -- `references/multi-operator-flags.md`, "Shared files at close".

For each file modified this session (from the "Files updated" and "Files created" lists):

1. Verify birth metadata (type, created, updated, operator, origin, edit_log); it should exist from creation (Working Rule 12) -- add any missing field now as a fallback. Missing `origin` (a pre-D127 file): backfill from the earliest edit_log entry, or from `created:` plus the file's operator when no edit_log exists.
2. Verify `updated:` reflects today's date (YYYY-MM-DD)
3. Append this session's identifier to `edit_log:` (solo-operator: `'DW-S70 2026-05-23'`; multi-operator: `'WV_2026-06-10_AA_01'`, date embedded). Hand edits: single-quote the entry and write any apostrophe in it twice (`''`) ([[YAML Schema]] 4.0); pass `stamp_editlog.py` plain text (do not pre-quote). An optional short clause of a few words may follow the date -- narrative belongs in the session log. Deduplicate (never add the session twice). **Do not trim `edit_log` at close; add the line only.** The trim stays off until the trim rule is fixed (old lines move to an archive, never drop) and the script and this skill agree on who trims (DataWizard, 2026-12). The canonical per-file history is this entry's "Files created" / "Files updated" manifest, **required at every close tier**.
4. Solo projects: for shell files whose sections were edited, bump the shell's `updated` field (no `edit_log` on shells). Never the static 0.2 page.

**Arrays: never pass a bare array.** A passed array replaces the existing one wholesale; scalars (`updated`, `status`) may go through `update_frontmatter` alone. Append via `stamp_editlog.py` (`Seed/Scripts/`) or a raw-tail insert (placement: reference), else re-read the full array immediately before the write and pass it back verbatim with the new entry appended. Verify the entry count did not shrink.

**Scope:** `edit_log` is required on section files, recommended on infrastructure files (0.x) and standalone docs. Shell files are exempt -- they are assembly surfaces whose edit history is captured by their sections' logs. See the [[YAML Schema]] edit_log section for the full convention.

**Link resolution.** Wikilinks and embeds added this session must resolve before the entry ships -- a not-quite-right title renders like a live one and reads as "already tracked". Check them (dw_lint C5, or by hand; reference) and fix or unlink. (ReWoven, 2026-09)

### Step 3.9: Section-shell sync check

**The session log is out of this check once the 0.2 page is static**: the page has no embeds to sync. Other shells keep the check.

For each section file created or renamed this session, verify its parent shell contains a matching `![[filename]]` embed.

1. Identify the parent shell from the section's `parent:` frontmatter field
2. Read the shell and check that each new section filename appears in an `![[...]]` embed
3. **If any are missing, add them** in the appropriate position -- do not merely flag and offer. A missing embed is a silent failure, not a user preference. Two or more operators: `references/multi-operator-flags.md`, "Shell embeds at close".

**Orphan sweep: solo projects with a legacy 0.2 shell only.** With two or more operators a session never adds another session's embed (Registry 40.0). Sweep for orphans from parallel instances -- not only your own files. List every section file in the folder from the last two days (widen it for projects that run fewer, longer sessions, or use "since the last entry visible in the shell"), **excluding in-progress stubs** (name contains "in progress" or frontmatter `status: in-progress` -- deliberately unembedded until close, PI Orientation Step 3 and Step 3 here), and add the embed for any completed entry the shell lacks. Verify against the actual file listing, not from memory. Never edit another instance's entry *content* -- only add its embed. Why: the shell is what orientation reads, so an unembedded entry is never found and the handoff fails silently while the tree looks clean.

Skip the your-own-files check if no section files were created or renamed this session; still run the orphan sweep on a full close where it applies (solo legacy shell), and add its result to the entry in one line (embeds added, or none).

### Step 3.10: Pending review reports (full closes only)

The session-closer does **not** compute review staleness or nudge on session/day thresholds: detecting that a health audit, meta-learning review, or Content Interests refresh is due, and running the scan that produces its report, is the scheduled review automation's job (**Review Automation** guide). This step only surfaces reports already waiting. None of it blocks close.

Read `references/review-reports-and-plants.md` now for the folder paths and the four report filename patterns. List the project's Learning Reports folder (canonical location: the Review Automation guide's "Report locations" section). For any report file with `status: pending-review`, add one line to "What's next":

"A [review type] report is waiting for your review: [filename]."

Name the file; do not summarize it. If no reports are pending, say nothing.

**Silence rule.** Outside this step -- in orientation, elsewhere in "What's next," anywhere -- never say a review is "due," "approaching," or "getting close," and never quote a cadence number. The session-closer holds no cadence numbers; they live only in the Review Automation guide (D114). Silence is the default; a named pending report is the only surfacing.

### Step 3.11: File size check

For each file in the "Files updated" and "Files created" lists, check its size (a folder listing with sizes, or `wc -c`). The sizes and the growth rule have one home: Conventions Registry 7.0 "Shell and section architecture".

- **At or over 50 KB** (the hard limit) and not yet sectioned or continued: add an action item: "Section [filename] -- currently [size], over the MCP read limit (Registry 7.0)."
- **An append target at or over 30 KB** (the soft size; the shell's grow line names the target, else the group's last embed): add an action item: "Start the continuation of [filename] -- [size], over the soft size (Registry 7.0)." The continuation itself is started at the beginning of a working session, never during a close.

This catches growth before overflow. A lint size check is planned to take this step over; until it lands, check by hand.

### Step 3.12: Operator field and team flag prompt

**Operator field (always).** Verify `operator: FirstName` is in the frontmatter of these files (birth metadata, Working Rule 12, should have set it; if missing, add it now):
- The session log section file (always)
- Any content documents created or substantially updated this session

Use the human operator's first name (e.g. `Operator-A`, `Operator-B`, `Operator-C`). This field powers the "Recent Team Activity" section of the team dashboard and makes authorship queryable via Bases/Dataview.

**Multi-operator projects:** use `references/multi-operator-flags.md` (read at Step 0) for the team flag prompt, the read/dismiss steps, and the flag expiry pass (Step 3.13). **Solo operators** (Steps 3.12-3.13): apply the `operator` field as usual and skip the team flag prompt, team read tracking and the flag expiry pass -- there are no other operators to notify. The field is still useful if the project gains team members later.

### Step 3.13: Flag expiry pass (multi-operator projects only, full closes)

Procedure: `references/multi-operator-flags.md`, section "Flag expiry pass". Solo projects skip this step (Step 3.12).

### Step 3.14: Cross-project write check (all projects, all tiers)

Answer one question from the session's own history: **did this session create or edit any file outside this project's home folder** (another project's folders, another project's Seed, or shared canon such as a Project Instructions file, VERSION file, changelog, protocol doc, or 0.x file that belongs to a different project)?

- **No** -- done; nothing to write.
- **Yes, and it was an inbound/outbound note filed to the other project's intake or Session Exchange** -- that is the sanctioned path; just confirm the session log records what was filed where.
- **Yes, a hub-project session edited a solo project's files (Registry 15.0 exception)** -- list each file in the session log; check the pre-edit copy and the edit_log line.
- **Yes, anything else** -- read `references/board-at-close.md` now (anything-else section), then surface it to the operator before the log is finalized: name each file and say plainly that another project's canon was touched (Conventions Registry, "Cross-project canon write gate"). With the operator, either revert/move the change into a proposal at the owning project's intake, or record the operator's explicit acceptance in this log AND leave a note in the owning project's intake. Never close silently over a cross-project canon write.

The offending session is the only place with perfect knowledge of what it wrote; target-side detection (lint) is the backstop, not the primary. (DataWizard, 2026-09)

**Board (all projects, all tiers).** Rule, commands and status words: Conventions Registry, "Coordination board" (asks are posted at write time; this is the backstop).
- Every outbound item filed this session (exchange note or feature request to another project) has an ask row: verify, and post only the missing ones. Release every claim this session holds. Record the ids in the session log.
- Did this session change something another project depends on, without asking it to act? Then post an ask with `intent: awareness`. Tool-behavior notes the receiving project will plant are ordinary asks (`intent: action`, the default).
- How to post and release (Mac-side / Claude Code script, or the Cowork hand path): when the session filed an outbound item, holds a claim, or must post an awareness ask, read `references/board-at-close.md`.

### Step 4: Update related infrastructure files

Check whether the session produced work that belongs in other files:
- **Action items -- the landing rule (required, every close tier).** Re-read the previous session's "What's next", and any paragraph of rulings or tasks for the operator. Every item in it ends in exactly one state:
  - **done** -- struck in the new entry, with where it landed (file, commit or gate);
  - **carried** -- it appears in the new "What's next";
  - **landed on a tracking list** -- a Backlog line, a gate row, a board ask or a ledger row. The entry quotes that line: the file and the line's bold title, its id, or its first few words.

  "Queued in X" or "tracked in Y" without the quoted line is not allowed (Step 3.5, tracking-claim verification). A demoted item (from a priority to a side remark) is still carried, and the next close must land it too. The entry records the result as the landing check (see `references/output-format.md`).

  **Rulings and small tasks for the operator** go to ONE dated `Waiting on <operator>` checklist, never a paragraph in "What's next" (which carries only the pointer line). The project chooses its home (typically a section of its action items or backlog); if none exists, ask the operator at the first close that needs it, and with no answer at hand open it as a section at the end of the action items file and say so in the entry. One line per item: a checkbox, the date added, the item, its source session.

  Still check off completed items and add new ones. When the backlog needs cleanup, see `references/action-items-triage.md`. (DataWizard, 2026-10)
- **Decision log**: If decisions were made during the session (agreements, vision refinements, commitments, technical choices, scope changes), they belong as separate numbered entries in the Decision Log. Note them in "What happened" and point to the Decision Log entry; the session log references them but doesn't replace them.
- **Harvest log**: If harvesting was done during the session, verify the Harvest Log was updated as part of the harvest checklist (source, destinations, and agent; the source YAML is updated as part of the same checklist). If not, update `0.4 Harvest Log - [Project].md` now.
- **Tool inventory** (projects that keep one in their 0.6 Registry; lite: Step 0): add or update a tool's row when the session *designed* it (a design doc now exists), *built* it (code now exists), or brought it *live*. A designed-but-unbuilt tool is inventoried too. Why: the bold paragraph "Check the tool inventory before designing a tool" in `Seed/Guides/Working Principles.md`.
- **Operator Gate Queue** (projects that keep one; lite: Step 0): a gate row for anything built or decided but not verified-live where production reads it, only when the actor is specific (operator-native, or a named person). Work waiting on another project's session is a board ask; work any future session can pick up stays in the action items. Not verified live = `unverified`, never pending-success. A gate that reached verified-live this session gets the exit ceremony: read `references/infrastructure-at-close.md` now (rule: Conventions Registry, "Operator Gate Queue").

Write the changes directly. Exception: a Decision Log entry is judgment-class -- show its text and get approval before writing it (Step 2). Action items, the harvest log, and shell updates are written directly. Two or more operators: the shared files a close still writes go unstamped (`references/multi-operator-flags.md`, "Shared files at close").

Periodic full triage (every ~30 sessions): `references/action-items-triage.md`.

### Step 4.5: Next-session recap, suggested model and starter prompt

Just before suggesting the thread name, give a brief, action-oriented recap -- never a generic "nice work, see you next time." One or two sentences at most, spoken in chat only (not written to the vault):

- **Next up:** one line naming the single most valuable thing to pick up next session. Pull it from "What's next" Priority 1 -- the specific task with its key file path, not a vague topic. (Leave it out when the starter prompt shows; the prompt carries the task.)
- **Suggested model:** name the model tier that best fits that task, with a 3-5 word reason, per the Conventions Registry's Model routing entry - the single home for the heuristic. Keep it tier-generic rather than pinning a version, which goes stale.
- **Starter prompt:** when work continues, read `references/close-out-chat.md` and give a labelled copy-box prompt after the model line, built from the operator's Vault Config opener keys plus 1-2 task lines that point to Priority 1. No opener key: no prompt. Skip the whole step when the work is finished, the close is unattended, or there is no Priority 1. One source: recap, model line and prompt all come from Priority 1. (DataWizard, 2026-12)

Keep it tight: it is the last thing the user reads before the thread name -- "here's where to restart and what to run it on."

### Step 5: Suggest final thread name

Suggest a final thread name. Solo-operator format: `checkmark ProjectAbbrev SNN - brief description` (e.g., `√ DW S43 - Weave git migration final stage`). Multi-operator format: `checkmark PROJ_YYYY-MM-DD_INITIALS_NN - description` (e.g., `√ WV_2026-06-10_AA_01 - session ID convention update`). The checkmark prefix signals the session is complete; base the description on what actually happened, not the provisional name from orientation.

Present the final thread name on its own line inside a fenced code block (triple backticks) with nothing else in the block, so it renders as a one-click-to-copy box in chat.

This step is intentionally last: the thread name signals that all close work is complete -- the user copies it, and the session is done.

## Output Format

Entry templates: `references/output-format.md` (read at Step 2).

## Common Mistakes

Read `references/common-mistakes.md` at Step 2, before drafting. It covers the handoff-quality mistakes (What's next as a checklist, vague or unprioritized What's next, missing paths, vague learnings, over-narration, fragmented entries) and the verification mistakes (unlanded items, clean git state taken for current docs, unverified correction banners, trusting a summary over the source).
