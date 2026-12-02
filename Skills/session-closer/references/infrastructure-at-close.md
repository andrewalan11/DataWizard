---
title: 'Infrastructure at Close'
type: skill-reference
parent: "[[_DataWizard/Seed/Skills/session-closer/SKILL|session-closer]]"
created: '2026-11-25'
updated: '2026-11-25'
operator: Andrew
origin: 'DW-S539 2026-11-25 - moved from session-closer SKILL.md Step 4 Operator Gate Queue bullet (v4.12.0 size pass)'
edit_log:
  - 'DW-S539 2026-11-25 - created: moved from session-closer SKILL.md Step 4 Operator Gate Queue bullet (v4.12.0 size pass); review 2: moved text restored word for word from v4.11.7'
---

*Part of the [[_DataWizard/Seed/Skills/session-closer/SKILL|session-closer]] skill*

# Infrastructure at Close

Detail for session-closer Step 4 (Update related infrastructure files), Operator Gate Queue bullet. The routing rule (gate row vs board ask vs action item, `unverified`, the exit ceremony) is in SKILL.md Step 4; schema, lifecycle vocabulary and ceremony: Conventions Registry, "Operator Gate Queue". Text below moved verbatim from v4.11.7.

## Operator Gate Queue bullet

- **Operator Gate Queue** (projects that keep one): scan the session's builds and decisions - anything built or decided but not verified-live where production reads it gets a gate row, but only when the actor is specific (operator-native, or a named person); work that waits on another project's session is a board ask, not a gate row, and work any future session can pick up stays in the action items. A build that could not be verified live is recorded as `unverified`, never pending-success. If a gate reached verified-live this session, run the exit ceremony (Deployed section, then a registry Infrastructure row with a `verify:` line). Schema, lifecycle vocabulary, and ceremony: the Conventions Registry's Operator Gate Queue entry.
