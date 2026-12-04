---
title: 'Board at Close'
type: skill-reference
parent: "[[_DataWizard/Seed/Skills/session-closer/SKILL|session-closer]]"
created: '2026-11-25'
updated: '2026-12-04'
operator: Andrew
origin: 'DW-S539 2026-11-25 - moved from session-closer SKILL.md v4.11.7 Step 3.14 Board paragraph (v4.12.0 size pass)'
edit_log:
  - 'DW-S539 2026-11-25 - created: moved from session-closer SKILL.md v4.11.7 Step 3.14 Board paragraph (v4.12.0 size pass); review 2: moved text restored word for word from v4.11.7'
  - 'DW-S539 2026-11-25 - anything-else branch detail of the cross-project write check moved in from SKILL.md Step 3.14'
  - 'DW-S581 2026-12-04 - v4.14.0: the three Step 3.14 Board bullets moved in verbatim from SKILL.md v4.13.1 (new section before the anything-else branch)'
---

*Part of the [[_DataWizard/Seed/Skills/session-closer/SKILL|session-closer]] skill*

# Board at Close

Detail for session-closer Step 3.14: the Board, and the anything-else branch of the cross-project write check (last section). The obligations (a row for every outbound item, post only missing ones, release every claim, record the ids, awareness ask when another project depends on a change) are in SKILL.md Step 3.14. Rule, status words and the hand-path grammar: Conventions Registry, "Coordination board".

- **Mac-side and Claude Code:** `python3 "<scripts>/board.py" close --session <id> --ask "TO::NOTE::SUMMARY"` (globals such as `--db` before `close`).
- **Cowork:** post by hand in `_Coordination/Board.md` following its header (id rule: Conventions Registry, "ID families", Board row IDs); release by editing `status` and `updated`.
- **Awareness asks** (`intent: awareness`): statuses open -> seen | stale. Tool-behavior notes that the receiving project will plant are ordinary asks (`intent: action`, the default).

Original paragraph (v4.11.7, verbatim):

**Board (all projects, all tiers).** Each outbound item filed this session (exchange note or feature request to another project) should already have its ask on the coordination board, posted in the same step that wrote the item (Conventions Registry, "Coordination board", post at write time). Verify that each outbound item has a row and post only the missing ones; every claim this session holds is released. Mac-side and Claude Code: `python3 "<scripts>/board.py" close --session <id> --ask "TO::NOTE::SUMMARY"` (globals such as `--db` before `close`). Cowork: post by hand in `_Coordination/Board.md` following its header (id rule: Conventions Registry, "ID families", Board row IDs); release by editing `status` and `updated`. Record the ids in the session log. Also ask "did this session change something another project depends on, without asking it to act?" - if yes, post an ask with `intent: awareness` (statuses open -> seen | stale); tool-behavior notes that the receiving project will plant are ordinary asks (`intent: action`, the default). Rule: Conventions Registry, "Coordination board".

## Board bullets (moved from SKILL.md, v4.14.0)

- Every outbound item filed this session (exchange note or feature request to another project) has an ask row: verify, and post only the missing ones. Release every claim this session holds. Record the ids in the session log.
- Did this session change something another project depends on, without asking it to act? Then post an ask with `intent: awareness`. Tool-behavior notes the receiving project will plant are ordinary asks (`intent: action`, the default).
- How to post and release (Mac-side / Claude Code script, or the Cowork hand path): when the session filed an outbound item, holds a claim, or must post an awareness ask, read `references/board-at-close.md`.

## Cross-project write - anything-else branch

The binding rule is in SKILL.md Step 3.14: surface it to the operator before the log is finalized, name each file, either revert into a proposal at the owning project's intake or record explicit acceptance AND leave a note in the owning project's intake, never close silently. Full branch text, moved verbatim from v4.11.7:

- **Yes, anything else** -- surface it to the operator now, before the log is finalized: name each file and say plainly that another project's canon was touched. The gate rule ("Cross-project canon write gate", Conventions Registry) says such changes belong in the owning project's intake as a proposal, not as a direct edit. With the operator, either (a) revert/move the change into a proposal at the owning project's intake, or (b) record the operator's explicit acceptance in this session's log AND leave a note in the owning project's intake so its next session reviews it. Never close silently over a cross-project canon write -- the write may be sound, but the owning project must be able to see it happened.
