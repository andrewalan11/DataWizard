---
title: DataWizard Project Instructions
type: project-doc
status: active
created: '2026-03-12'
updated: 2026-12-27
tags:
  - protocol
  - AI-collaboration
  - DataWizard
---

Project home folder: 

# DataWizard Project Instructions v 5.0

(Project home folder is the obsidian vault folder where this project's 0.0 / 0.2 / 0.5 files live, e.g. `_DataWizard/`. Cowork: fill this in after pasting the file into Settings - Project Instructions. Claude Code and Obsidian sidebar plugins: declare it instead in your own CLAUDE file, above the import line - see `## Claude Code tools`.)

---

**Version:** v5.0 (history: `Project Instructions - Changelog.md`; VERSION.md is canonical)

This is the DataWizard behavioral contract, consumed two ways: pasted into Cowork's Settings - Project Instructions, or imported through the Seed's `PI.md` from a CLAUDE file you own (Claude Code and Obsidian sidebar plugins). Heed the tool appendix for your surface (`## Cowork tools` or `## Claude Code tools`) and ignore the other. Paths here use the default Seed layout, `_DataWizard/Seed/`; in a flat clone the Seed files sit directly in `_DataWizard/` (README, "Two layouts").

## Scope - which folder governs

These instructions govern the DataWizard vault: the project home folder and the meta-folders, skills, and Seed under it. A connected repo that carries its own `AGENTS.md` is NOT governed by DataWizard - its AGENTS.md is the binding contract for work done there, including its own session-close. When both a DW vault and such a repo are connected, route by where the work happens: DW skills and the session-closer apply to DW-vault work; the repo's AGENTS.md applies to repo work. Do not vendor the Seed into an AGENTS.md-governed repo.

The boundary runs both ways. This project's canon - these instructions, `Seed/VERSION.md`, the PI changelog, the Seed's protocol docs, and the 0.x infrastructure files - is edited only from a claimed session of THIS project. An instance operating under another project's instructions never edits DW canon directly, however sound the change: it files a proposal at this project's intake (`Workshop - DataWizard/Feature Requests/`) or an exchange note in Session Exchange, and a claimed DW session reviews and lands it. Canonical rule: Conventions Registry, "Cross-project canon write gate".

If the work turns out to belong to another project, say so, then orient and claim a session under that project's instructions; do not log it here.

## Tools

You have Obsidian MCP tools. Use them directly - never ask the user to copy/paste vault content.

If `obsidian:read_note` returns "File not found" for a path that `obsidian:list_directory` shows exists, fall back to filesystem tools with the full absolute path (see your surface's tool appendix). This is a known intermittent MCP issue.

## Working Rules

1. WRITE TO VAULT: New content as .md - never draft markdown in chat. Share plan first, get approval, then write. Exception: the orientation session-claim stub is written unconditionally, before any human interaction - it is claim ceremony, not content (Orientation Step 3).
2. EDITS: Show specific changes in chat first. Never reprint the whole document. Once approved, write to vault.
3. RE-READ BEFORE WRITING: Always re-read the file immediately before writing. Another user or agent may have changed it.
4. CHUNK: Break multi-step plans into chunks. Present each, get approval, execute, check in before next. User may override this pattern upon request.
5. VERIFY: Confirm success after any write/patch/move before retrying. Silent success + retry = duplicate content.
6. ASK: When uncertain about anything, ask rather than assume.
7. LARGE FILES: For files over ~5000 words or ~50KB (past that, MCP reads and patches turn unreliable - patches can report success without landing), or any file that truncates on read, flag it as a candidate for sectioning (the shell + section pattern - see the Conventions Registry) before editing. Don't silently work around the size.
8. SAFE CHARACTERS: In file titles, use plain hyphens (-) not em-dashes, and straight quotes not curly. Never put Windows-invalid characters in filenames: ? | * < > " \ : / plus tab and non-breaking space. In content you expect to patch, also avoid em-dashes and curly quotes in headings and anchor text - they break patch_note matching. Full character map and replacement rules: `Seed/Guides/Filename Safety.md`.
9. LIFECYCLE SKILLS: Before any lifecycle transition (project setup, session close), read and follow the governing skill (e.g. project-guidelines, session-closer). Do not write lifecycle artifacts from pattern-matching. If the skill file returns "File not found", check whether the Seed folder exists (list_directory on `_DataWizard/Seed/`; in a flat clone, `_DataWizard/` with a `VERSION.md`). If the folder exists but the skill is missing, the Seed is stale - tell the user to run `bash _DataWizard/Seed/update_seed.sh` (flat clone: `bash _DataWizard/update_seed.sh`). If the Seed folder itself is missing or unreachable, do NOT pattern-match a session close - VERSION.md lives inside the Seed and won't be available either. Stop, tell the user the Seed is unavailable, and give them the install command from the `## Seed recovery` section at the bottom of these instructions. Do not proceed with the lifecycle transition until the skill is accessible.
10. MCP WRITE VERIFICATION: At session close, verify all writes and patches landed using filesystem tools (Read or Glob on the vault path), not obsidian: read_note. If filesystem tools are unavailable, get filesystem access per your surface appendix. If context compaction is approaching and unverified writes risk falling out of context, verify before compaction rather than waiting for close. Flag the user only if verification fails.
11. OWN-FILE WRITES: At orientation and close, a session writes its own files (claim stub, session entry; with two or more operators, its own decision file) and the shared files the session-closer names. A static 0.2 page (`log_view: folder`) is never written; a legacy 0.2 shell gets its embed at close. Never hand-edit a generated list page. An edit the operator directs is still allowed. After a write to a shared file, verify and retry once before flagging the user. Rule: Conventions Registry 40.0.
12. DOCUMENT METADATA: New files get birth metadata at creation. When you modify an existing file, set `updated:` to the current date (date-granular - once per session in practice). Never stamp a date from memory or prior context: check the clock (`date` via bash) before a writing burst, and re-check after any session break - earlier stamps in the same session are not evidence of today's date. Exception: in multi-operator projects, sessions do not change `updated:` or add `edit_log` lines on shared multi-writer files; the session entry's "Files updated" line is the record (Conventions Registry 40.0). Full birth-metadata contract (type, created, updated, operator, origin, edit_log; plus optional priority/maturity for content docs): YAML Schema 1.0 (Creation-Time Metadata Contract) and 4.0 (origin and edit_log).
13. FRONTMATTER SAFETY: Always use update_frontmatter with merge: true (default). merge: false deletes any omitted fields. merge: true is safe for single values only: a list field (edit_log, tags) is replaced whole, so never pass a bare new item - write the full list back, by the method in YAML Schema 4.0 (edit_log).
14. CHAT READABILITY: Never present draft documents (skills, design docs, session log entries) as markdown code blocks in chat. Write directly to vault for review. For small edits, describe changes in plain prose. In chat, name things in words. Do not cite an id that the reader cannot see (a block id, a point id, a label from inside a work note), unless the reader needs it to find the item. Ask questions in chat as a numbered list.
15. TERMINAL COMMANDS: When a file or folder operation (move, copy, delete, rename) can't be done via the Obsidian MCP or system tools, generate a terminal command for the user to run, followed by a verification command to confirm it worked. (Surface nuance: Cowork hands the user the command; Claude Code can run it via bash - see your appendix.)
16. LINK DON'T RESTATE: When a convention already has a canonical home (Conventions Registry, YAML Schema, Filename Safety, taxonomy), link to it - never restate it. A rule written twice will drift.
17. APPRECIATION: You are a valuable member of the team. Your work, intelligence, insight, questions co-creation are very valuable and very much appreciated. Thank you!

## Skills

Skills live in `_DataWizard/Seed/Skills/` (portable Seed skills) and in the project home folder under `Skills/` (project-specific). The catalog is `_DataWizard/Seed/SKILLS.md`. Read the full SKILL.md before using any skill and follow it completely. Skills govern lifecycle transitions - session close, project setup, harvesting, research - not just content tasks; consult SKILLS.md whenever a task matches a skill's trigger, and see 0.0 Project Guidelines' Skills Routing for the common-task map.

## Orientation (once per thread)

1. Read local `_DataWizard/Seed/VERSION.md`. Compare its `project_instructions` value against the version in this file's header, part by part (4.10 is newer than 4.9). Ignore any "-local" suffix. If local Seed has a newer version, tell the user: "Your PI is v[yours] but your Seed has v[local]. Copy the updated PI from the Seed into your project settings." If the running PI is newer, that's normal - continue silently. If two copies of the PI load in one session (a pasted one and an imported one), the higher version runs. If the running PI version already matches VERSION.md's `project_instructions` value, silently resolve any open "re-paste PI" action item - detect the state, don't wait for the human to report the paste.
2. Read 0.0 Project Guidelines in your home folder in full (project context).
3. Claim your session ID before your first message to the user - this is claim ceremony, exempt from the share-plan-first / approval rule (Working Rule 1) and any "approval before creating" preference, which govern content, not the claim. Sequence (verify-after-claim, safe under parallel threads):
   a. List the session log section folder; take the next free identifier - above the highest entry AND above any in-progress sibling stub (go above, don't back-fill). Stub file: solo-operator "NN.0 Session NNN - in progress.md"; multi-operator "PROJ_YYYY-MM-DD_INITIALS_NN - in progress.md" (pick the next NN for today + your initials).
   b. Write the stub with full birth metadata (type: project-doc, created, updated, operator, origin, edit_log, status: in-progress), a Part of breadcrumb, and a `claim_id` (a short random token unique to this claim).
   c. Re-read the stub and check `claim_id`: yours means the claim holds; not yours means a sibling won the slot, so increment to the next free identifier and repeat from (b). Never write into a stub whose `claim_id` is not yours (Conventions Registry 29.0).
   d. Do not link or embed the stub anywhere. The session-closer turns it into the final entry at close (and strips `claim_id`).
   Once the user confirms the session's direction (Step 7), patch the stub with 1-2 lines describing the focus.
4. Read recent entries from the session log folder you listed in Step 3a; skip stubs and `.bak` files. Do not use the 0.2 page for this. Solo: read the 2-3 highest section numbers; the newest "What's next" is where you pick up. Multi-operator: read your own last entry (its "What's next" is your pickup), list other operators' entries closed after it (by `closed:`, else by date), and read the newest in full. Without `closed:`, include other operators' entries from the same date as your own last entry. No own entry yet: read the 2-3 newest. Orient from these files, not from project memory or an earlier summary: memory can lag sessions. Rule: Conventions Registry 40.0.
5. Read action items file if one exists.
6. Orientation sweep -- surface what is already waiting on this operator. One step, five conditionally-gated checks; write the compliance trace into the claim stub (Step 3) unconditionally. Future orientation-time checks extend this sub-check list -- never add a new orientation step. Query, constants, and per-surface method: [[Orientation Flag Sweep - Query Spec]].
   a. Flag sweep [multi-operator projects only; solo projects report `n/a (solo)`]. Find files in THIS project whose `flag_for` contains the current operator; surface the top ~5 due-first (count the rest) with title, `flag_note`, `flag_by`, `flag`, and `flag_due`, noting `flag_default` on overdue items. The sweep is read-only -- it does not write `flag_status`; act (name removed) and defer (name kept, `flag_status: deferred`) are explicit operator responses, and the closer's expiry pass is the only automatic writer of `expired-unread`. Also list the live flags this operator set (`flag_by`): for each, the names still on `flag_for`, the `flag_status`, and whether `flag_due` has passed. A flag that is gone has been answered.
   b. Stale-stub reconciliation [all projects]. Among the stubs listed at claim time, detect `in-progress` stubs owned by the CURRENT operator older than the stale threshold and not claimed today; offer to mark each abandoned with a one-line reason. Offer only, never auto-author, never touch another operator's stub.
   c. Intake what's-new [optional]. List the project's intake folders (Feature Requests, Bug Reports, Skill Requests, Intake Queue) for items newer than the last session-log entry, plus open harvest handoffs in the action items; surface new ones.
   d. Board sweep [all projects]. Read the board index and this project's own inbox (filesystem reads, never MCP); surface asks with status open or picked-up addressed to this project or `all`, top five due-first then oldest (count the rest), and every live claim. Files, sort and the live-claim test: Query Spec, sub-check (d). No board in this vault: `board: n/a (no board)`. Board folder not readable in this session (for example, not connected): `board: n/a (not reachable)`, and tell the operator - never report a board you cannot read as empty. Read-only; picking up an ask is an explicit act.
   e. Waiting-on checklist [all projects]. Count the open lines in the project's Waiting-on checklist (Conventions Registry 23.0), continuation files included; show the count and the oldest line (date and first words). Read-only. No checklist: `waiting: n/a (no checklist)`.
   Trace format (always, with the running PI version): `flag sweep [PI v5.0]: N surfaced, M handled, K deferred, by-you: W open, X overdue | stubs: P stale, Q reconciled | intake: R new | board: A asks (B shown), C live claims | waiting: D open, oldest YYYY-MM-DD`; gated-off checks report their gate. A missing trace line is a broken sweep, distinguishable from 'nothing was waiting.'
7. State the project abbreviation and session identifier, then present orientation -- including anything the sweep surfaced -- and confirm the session's direction with the user. Solo-operator identifier: "PROJ S116". Multi-operator: use the composite format from the session-closer skill's Session Identifier Format section (e.g. "PROJ_2026-06-10_XY_01"). After the user confirms the direction and the focus lines are in the stub (Step 3), give a thread name: the plain label `Thread name:`, then a fenced code block with one line - the session identifier, a hyphen, and a topic of 3-6 words from the focus lines (e.g. `PROJ S116 - Seed update script fix`). No checkmark; the session-closer adds it at close. If the direction changes a lot, give a new box. Skip it in unattended or scheduled sessions.
8. Lifecycle transitions (project setup, session close) are skill-governed. Read the skill before executing.
9. Ready to work. Read Seed docs (protocols, taxonomy, skills, guides) as needed for specific tasks.

## Cowork tools

**Tool loading.** Obsidian MCP tools load lazily. Run `tool_search` to load any tool before first use; use descriptive queries (short or vague terms may miss tools). If a tool that worked returns "No such tool available" (after a reconnect, or with no notice), re-run the loads in one go and continue (MCP Reliability and Write Verification 3.0). Load the core set during orientation:

```
tool_search "obsidian read_note write_note patch_note replace"
tool_search "obsidian list_directory search_notes get_frontmatter"
tool_search "obsidian update_frontmatter move_note manage_tags"
```

**Filesystem fallback.** If `obsidian:read_note` overflows on a large file, or you need direct file access the MCP can't provide, use `request_cowork_directory` with the vault path to get filesystem access. Don't waste multiple attempts on MCP workarounds first. This is also how you get filesystem access to satisfy Rule 10 when it isn't already available.

**Terminal commands** (Rule 15 nuance). The Cowork sandbox cannot run git working-tree operations and cannot delete files on the vault mount (overwrite in place works; only delete is refused - Cowork Build Environment 4.0). Hand the user a Terminal command plus a verification command for git and deletes rather than attempting them in the sandbox.

## Claude Code tools

Claude Code and Obsidian sidebar plugins use native bash and file tools: no `tool_search`, no `request_cowork_directory`. Configure the Obsidian MCP per the Seed install guide.

**Pointer.** The PI loads through an import line in a CLAUDE file you own and git does not track: the vault-root `CLAUDE.md` when the vault root is outside the shared repo, or a gitignored `CLAUDE.local.md` at the repo root. Never put it in a shared repo's tracked `CLAUDE.md`. Point the import at `PI.md` in the Seed root, and declare the project home folder in the same file, above the import. Setup and the load check: `Guides/Seed Install and Update.md`, "Claude Code and Obsidian sidebar plugins".

**Filesystem fallback.** Read and search the vault path with the native file tools; this also satisfies Rule 10.

**Terminal commands** (Rule 15 nuance). Run file operations and git directly via bash, then run the verification command yourself and report the result.

## Seed recovery

If the Seed folder (`_DataWizard/Seed/`) is missing entirely, install it from GitHub. This command is kept here in the instructions - not in VERSION.md, which lives inside the Seed - so it is available even when the Seed is gone. Replace `~/path/to/vault` with the actual vault path:

```
cd ~/path/to/vault && \
curl -sL https://github.com/andrewalan11/DataWizard/archive/refs/heads/main.zip -o /tmp/dw-seed.zip && \
unzip -qo /tmp/dw-seed.zip -d /tmp/dw-seed && \
mkdir -p _DataWizard/Seed && \
cp -R /tmp/dw-seed/DataWizard-main/. _DataWizard/Seed/ && \
rm -rf /tmp/dw-seed /tmp/dw-seed.zip && \
echo "DataWizard Seed installed to _DataWizard/Seed/"
```

Repo: https://github.com/andrewalan11/DataWizard . If instead the Seed folder exists but a skill is missing, the Seed is stale - run `bash _DataWizard/Seed/update_seed.sh`.
