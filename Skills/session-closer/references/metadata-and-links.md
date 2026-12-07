---
title: 'Metadata and Links'
type: skill-reference
parent: "[[_DataWizard/Seed/Skills/session-closer/SKILL|session-closer]]"
created: '2026-11-25'
updated: '2026-12-04'
operator: Andrew
origin: 'DW-S539 2026-11-25 - moved from session-closer SKILL.md Step 3.8 (v4.12.0 size pass)'
edit_log:
  - 'DW-S539 2026-11-25 - created: moved from session-closer SKILL.md Step 3.8 (v4.12.0 size pass); review 2: moved text restored word for word from v4.11.7'
  - 'DW-S552 2026-12-01 - v4.12.1: binding-rules summary says no trim at close'
  - 'DW-S564 2026-12-01 - v4.13.0: summary names the apostrophe rule and the multi-operator no-stamp rule'
  - 'DW-S564 2026-12-01 - review fixes'
  - 'DW-S587 2026-12-04 - v4.14.1: header quoting clause matches SKILL.md Step 3.8 (pass stamp_editlog.py plain text)'
---

*Part of the [[_DataWizard/Seed/Skills/session-closer/SKILL|session-closer]] skill*

# Metadata and Links

Detail for session-closer Step 3.8 (Metadata verification). The binding rules (never pass a bare array; append via `stamp_editlog.py` or re-read the full array immediately before the write and pass it back verbatim with the new entry appended; verify the entry count did not shrink; single-quote and write any apostrophe twice (hand edits only; pass `stamp_editlog.py` plain text, do not pre-quote), dedupe, add the line only (no trim at close); with two or more operators, no stamp on shared multi-writer files; the manifest is required at every tier; new links must resolve before the entry ships) are in SKILL.md Step 3.8. Text below moved verbatim from v4.11.7.

## Array append

Scalars (`updated`, `status`) may go through `update_frontmatter` alone. For `edit_log:` and any other array, never pass a bare array -- `merge: true` merges top-level keys only, so a passed array replaces the existing one wholesale (silent history wipe; see the MCP Reliability guide, "Array wipe via merge: true"). Append instead: the array-append primitive (`stamp_editlog.py` in `Seed/Scripts/`, or a raw-tail insert placed after the *last line of the array* -- the line before the next top-level key, not the last `- ` line, since long entries wrap onto continuation lines); where neither is available, re-read the full array immediately before the write and pass it back verbatim with the new entry appended, then verify the entry count did not shrink.

## Link resolution

**Link resolution.** For the same files, confirm that the wikilinks and embeds added this session resolve. A link to a not-quite-right title renders like a live one and reads as "already tracked". Run dw_lint with `--stdout` and read its C5 (link resolution) findings for the files touched this session. Where dw_lint is unavailable, check each new link by hand: `find "<vault>" -name "<title>.md"` returning nothing means the link is dangling. Fix or unlink before the entry ships. (ReWoven, 2026-09)
