---
title: 'Harvest Close'
type: skill-reference
parent: "[[_DataWizard/Seed/Skills/session-closer/SKILL|session-closer]]"
created: '2026-12-04'
updated: '2026-12-04'
operator: Andrew
origin: 'DW-S581 2026-12-04 - moved verbatim from session-closer SKILL.md v4.13.1 (v4.14.0 size pass)'
edit_log:
  - 'DW-S581 2026-12-04 - created: moved verbatim from session-closer SKILL.md v4.13.1 (v4.14.0 size pass)'
---

*Part of the [[_DataWizard/Seed/Skills/session-closer/SKILL|session-closer]] skill*

# Harvest Close

Read at session-closer Step 2 when the session did harvest work, and again at Step 3.7; used at Steps 2, 3.5, 3.7 and 4. The binding rules are in SKILL.md at those steps (Step 3.7: the residual value check is not optional). Non-harvest sessions do not read this file. Text below moved verbatim from SKILL.md v4.13.1.

## Step 2 - harvest sessions

the end-of-harvest checklist (which includes a session log update) may already have written part of the entry. Check before drafting; if so, add Learnings and What's Next to the existing entry rather than writing a full one.

## Step 3.5 - harvest sessions

the whole session is knowledge transfer (every chunk writes findings into destination documents), so it is knowledge-transfer-complete in a way design or build sessions aren't. Still run the triage: verify nothing remains only in chat.

## Step 3.7 - Residual value check

**For sessions that included harvest work**, re-scan each harvest source before closing for remaining value: threads deprioritized in the main pass, tangential insights, content for a different project than the primary target, novel language or framings not yet flagged as lexicon candidates, and tensions or disagreements you may have flattened. If you find more, do another harvest pass before the infrastructure updates.

This is not optional: instances consistently underestimate residual value on first pass. Step 3.5 asks whether findings got planted in the right docs; this step asks whether you got everything out of the source.

## Step 4 - Harvest log

If harvesting was done during the session, verify the Harvest Log was updated as part of the harvest checklist (source, destinations, and agent; the source YAML is updated as part of the same checklist). If not, update `0.4 Harvest Log - [Project].md` now.
