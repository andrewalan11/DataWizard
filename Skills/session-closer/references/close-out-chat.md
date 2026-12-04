---
title: 'Close-out Chat'
type: skill-reference
parent: "[[_DataWizard/Seed/Skills/session-closer/SKILL|session-closer]]"
created: '2026-12-01'
updated: '2026-12-04'
operator: Andrew
origin: 'DW-S552 2026-12-01 - created: Step 4.5 starter prompt detail (v4.12.1)'
edit_log:
  - 'DW-S552 2026-12-01 - created: Step 4.5 starter prompt detail (v4.12.1)'
  - 'DW-S581 2026-12-04 - v4.14.0: Step 4.5 Next up and Suggested model bullets and three sentences moved in verbatim from SKILL.md v4.13.1 (new last section)'
---

*Part of the [[_DataWizard/Seed/Skills/session-closer/SKILL|session-closer]] skill*

# Close-out Chat

Detail for session-closer Step 4.5. The binding rule is in SKILL.md Step 4.5. This file says how the close chat ends when the work continues into a next session. (DataWizard, 2026-12)

## When to give it

Give the close-out block when the work continues. Skip the whole block when:

- the work is finished (nothing continues);
- the close is unattended or scheduled (no one reads the chat);
- What's next has no Priority 1.

Give the recap and the model line, but no starter prompt, when the Active Threads ledger shows that another live session already holds the Priority 1 thread.

## One source

The recap, the model line, the starter prompt and the drop-clause choice all come from What's next Priority 1. Do not mix in other items. When the starter prompt shows, it carries the task, so the recap does not add a separate "Next up" line.

## Order

1. **Recap.** One or two plain sentences in chat: where to restart. Chat only, not written to the vault.
2. **Suggested model.** One line: `Suggested model: <tier> - <3-5 word reason>`. The heuristic is in the Conventions Registry, "Model routing".
3. **Starter prompt.** A plain label ("Starter prompt for the next session:"), then the prompt in a fenced code block, so it renders as a copy box.
4. **Thread name.** A plain label ("Thread name:"), then the Step 5 box. Step 5 stays last.

## The two Vault Config keys

The operator's own text lives in `Seed/Vault Config.md` (git-ignored, one per operator, safe across Seed updates), in a "Session prompts" table. The Seed never holds an operator's opener and never names a model.

| Key | Meaning |
|---|---|
| `next_session_opener` | The operator's usual opening text for a new session. Empty or absent: write no starter prompt (still give the recap, the model line and the thread name). |
| `next_session_opener_drop_clause` | An exact piece of the opener text. Remove it when the suggested model is the model that this clause names (for example, a clause that keeps a model for review "only if necessary" does not fit when that model runs the session). Empty or absent: never remove anything. |

## Build the starter prompt

1. Read both keys. Take each value exactly as written between its backticks, spaces included. No opener: stop here, no prompt.
2. Start with the opener text as written.
3. If the drop clause is set, appears in the opener word for word, and the suggested model is the model the clause names, remove it once. Match by name: the model line is tier-generic, so remove the clause when the model or tier named in the clause is the one the model line suggests. If it does not appear word for word, keep the opener unchanged; do not guess a paraphrase.
4. Add 1-2 task lines. Point to the entry; do not restate the task, which goes stale when the entry is amended. Default form: "Pick up Priority 1 in the What's next of <session id>. Check the board for a live claim before starting." Add the key file path when Priority 1 names one.
5. Optional: at most one model-specific line (for example "Plan first, then build."). No other free text.
6. Multi-operator projects: keep the task lines operator-neutral. The next session may belong to another operator, who has their own Vault Config.

## Example (generic)

Suggested model: <tier> - design judgment across files.

Starter prompt for the next session:

```
<opener text, with the drop clause removed when it applies>
Pick up Priority 1 in the What's next of S123. Check the board for a live claim before starting.
```

Thread name:

```
√ PROJ S123 - brief description
```

## Moved from SKILL.md Step 4.5 (v4.14.0)

- **Next up:** one line naming the single most valuable thing to pick up next session. Pull it from "What's next" Priority 1 -- the specific task with its key file path, not a vague topic. (Leave it out when the starter prompt shows; the prompt carries the task.)
- **Suggested model:** name the model tier that best fits that task, with a 3-5 word reason, per the Conventions Registry's Model routing entry - the single home for the heuristic. Keep it tier-generic rather than pinning a version, which goes stale.

No opener key: no prompt. One source: recap, model line and prompt all come from Priority 1.

Keep it tight: it is the last thing the user reads before the thread name -- "here's where to restart and what to run it on."
