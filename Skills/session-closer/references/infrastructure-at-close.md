---
title: 'Infrastructure at Close'
type: skill-reference
parent: "[[Skills/session-closer/SKILL|session-closer]]"
created: '2026-11-25'
updated: 2026-12-27
---

*Part of the [[Skills/session-closer/SKILL|session-closer]] skill*

# Infrastructure at Close

Detail for session-closer Step 4 (Update related infrastructure files), Operator Gate Queue bullet. The routing rule (gate row vs board ask vs action item, `unverified`, the exit ceremony) is in SKILL.md Step 4; schema, lifecycle vocabulary and ceremony: Conventions Registry, "Operator Gate Queue". Text below moved verbatim from v4.11.7.

## Operator Gate Queue bullet

- **Operator Gate Queue** (projects that keep one): scan the session's builds and decisions - anything built or decided but not verified-live where production reads it gets a gate row, but only when the actor is specific (operator-native, or a named person); work that waits on another project's session is a board ask, not a gate row, and work any future session can pick up stays in the action items. A build that could not be verified live is recorded as `unverified`, never pending-success. If a gate reached verified-live this session, run the exit ceremony (Deployed section, then a registry Infrastructure row with a `verify:` line). Schema, lifecycle vocabulary, and ceremony: the Conventions Registry's Operator Gate Queue entry.
