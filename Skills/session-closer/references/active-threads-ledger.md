---
title: 'Active Threads Ledger'
type: skill-reference
parent: "[[_DataWizard/Seed/Skills/session-closer/SKILL|session-closer]]"
created: '2026-11-25'
updated: '2026-12-04'
operator: Andrew
origin: 'DW-S539 2026-11-25 - moved verbatim from session-closer SKILL.md v4.11.7 Step 2.6 (v4.12.0 size pass)'
edit_log:
  - 'DW-S539 2026-11-25 - created: moved verbatim from session-closer SKILL.md v4.11.7 Step 2.6 (v4.12.0 size pass)'
  - 'DW-S581 2026-12-04 - v4.14.0: Step 2.6 next: owed-list detail moved in verbatim from SKILL.md v4.13.1 (new last section)'
---

*Part of the [[_DataWizard/Seed/Skills/session-closer/SKILL|session-closer]] skill*

# Active Threads Ledger

Detail for session-closer Step 2.6, mode (a): the project has an Active Threads ledger. The binding rules (two modes, never drop the roster, patch in place, `next:` is the owed list, no dedupe against What's next) are in SKILL.md Step 2.6. Mode (b), no ledger: `no-ledger-roster.md`. Text below moved verbatim.

If the project maintains an **Active Threads ledger** -- a vantage-independent roster of open parallel arcs kept as its own file (DataWizard: `{home}/_Sections - {Project}/Active Threads - {Project}.md`, embedded in the `0.5` action-items shell) -- maintain it **in place**. Do not regenerate it from scratch, and do not write the roster into the session-log entry. Re-read the ledger, then for each arc:

- **Touched this session:** patch its block -- update `status:`, set `last:` to this session, rewrite `next:` as the owed list (below), append this session to `history:`.
- **Untouched:** leave the block unchanged.
- **Resolved this session:** cut the block and write a one-liner under the current `#### YYYY-MM` heading in the Resolved archive (`Active Threads Resolved - {Project}.md`), creating the month heading if new. Format: `- T# <name> - resolved S### -> <where it landed>`.
- **New arc this session:** add a `### T{N}` block (next free number) with all fields; set `home:` to its durable backstop (an empty `home:` flags an arc with no task-level home -- a coverage gap).

**`next:` is the owed list.** Write `next:` as a short list of what the arc still owes: one short line per open item (a content leftover, a gate, a ruling, the next build step). Current state only. It is not a story of what this session did -- that goes in the session-log entry. An owed item stays on the list until it is done or has its own tracking line; work on one item does not push the others off. Schema: Conventions Registry, "Active Threads ledger row schema". (DataWizard, 2026-10)

Patch in place and verify each change landed (Working Rule 5). The ledger lists **all** open arcs regardless of this session's focus -- do **not** deduplicate it against "What's next" (that vantage-dependence is the carry-forward flicker the ledger fixes; D105). In the session-log entry, the roster is replaced by a one-line pointer (see Output Format).

A project's ledger may itself be sectioned (a shell of per-arc `![[embed]]` files): then each arc's block is its own section file - patch that file directly, and add or remove embed lines in the shell only when an arc opens or resolves.

## Moved from SKILL.md Step 2.6 (v4.14.0)

one short line per item the arc still owes, current state only, not a story of this session; an owed item stays until it is done or has its own tracking line - work on one item does not push the others off (schema: Conventions Registry, "Active Threads ledger row schema").
