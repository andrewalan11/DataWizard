---
title: 'Close-out Chat'
type: skill-reference
parent: "[[_DataWizard/Seed/Skills/session-closer/SKILL|session-closer]]"
created: '2026-12-01'
updated: '2026-12-10'
operator: Andrew
origin: 'DW-S552 2026-12-01 - created: Step 4.5 starter prompt detail (v4.12.1)'
edit_log:
  - 'DW-S552 2026-12-01 - created: Step 4.5 starter prompt detail (v4.12.1)'
  - 'DW-S581 2026-12-04 - v4.14.0: Step 4.5 Next up and Suggested model bullets and three sentences moved in verbatim from SKILL.md v4.13.1 (new last section)'
  - 'DW-S636 2026-12-09 - v4.14.2: one test for the starter prompt (Priority 1) and three removals; unattended defined; ledger guards; new section for a close run by a sub-agent; more than one ready prompt; no opener gives the task lines alone (three places); build review: in doubt attended, relay section at every attended close with a first line for the lead'
  - 'DW-S643 2026-12-10 - v4.14.3: Priority 1 means the first thing to pick up, whatever words the entry uses; sub-agent section names the held-by-a-live-session case'
---

*Part of the [[_DataWizard/Seed/Skills/session-closer/SKILL|session-closer]] skill*

# Close-out Chat

Detail for session-closer Step 4.5. The binding rule is in SKILL.md Step 4.5. This file says how the close chat ends at every attended close. (DataWizard, 2026-12)

## When to give it

Give the close-out block at every attended close. One test decides the starter prompt: the What's next of the new entry has a Priority 1. Priority 1 present: the prompt is due. Priority 1 means the first thing to pick up in What's next, whatever words the entry uses for it. What's next has no Priority 1 only when it names nothing to pick up. Only three things remove it:

- What's next has no Priority 1: skip the whole block.
- The close is unattended: skip the whole block.
- Another live session holds Priority 1: give the recap and the model line, no starter prompt.

Unattended means a scheduled task, or a run that no operator started in chat and no operator will read. A close that a sub-agent runs for a lead thread with an operator is attended. An operator who has stepped away from an open thread is still attended: they read the chat when they return. In doubt, the close is attended.

The third removal reads the Active Threads ledger: it applies when the ledger shows that another live session already holds the Priority 1 thread. This rule needs an Active Threads ledger; in a project without one it does not apply. The live session must be another session, not this one.

The closer trace line records this decision before the chat block, in the reason words that SKILL.md Step 4 gives.

## When a sub-agent runs the close

The close is attended when an operator is in the lead thread. The sub-agent cannot reach the operator's chat, so it ends its report with a section headed `For the operator - give word for word`. The section holds the whole close-out block (recap, model line, starter prompt box) and the thread name box, in the Order below. Give the section at every attended close; when the block is skipped (no Priority 1), it holds the thread name box only. When another live session holds Priority 1, it holds the recap, the model line and the thread name box. Its first line, under the heading, is for the lead: "Lead: give everything below this line to the operator word for word, boxes as boxes, as the last thing in your message." The lead gives that section to the operator in chat, word for word, boxes as boxes, as the last thing in its message. The lead does not summarise it. When the prompt is due, the sub-agent's trace line says `starter prompt: yes (via lead)`.

## One source

The recap, the model line, the starter prompt and the drop-clause choice all come from What's next Priority 1. Do not mix in other items. When the starter prompt shows, it carries the task, so the recap does not add a separate "Next up" line.

## Order

1. **Recap.** One or two plain sentences in chat: where to restart. Chat only, not written to the vault.
2. **Suggested model.** One line: `Suggested model: <tier> - <3-5 word reason>`. The heuristic is in the Conventions Registry, "Model routing".
3. **Starter prompt.** A plain label ("Starter prompt for the next session:"), then the prompt in a fenced code block, so it renders as a copy box.
4. **Thread name.** A plain label ("Thread name:"), then the Step 5 box. Step 5 stays last.

A project rule may end the close with more than one ready prompt. The Priority 1 prompt is then the first of them, and it counts as the starter prompt.

## The two Vault Config keys

The operator's own text lives in `Seed/Vault Config.md` (git-ignored, one per operator, safe across Seed updates), in a "Session prompts" table. The Seed never holds an operator's opener and never names a model.

| Key | Meaning |
|---|---|
| `next_session_opener` | The operator's usual opening text for a new session. Empty or absent: the starter prompt is the task lines alone (steps 4 to 6 below). |
| `next_session_opener_drop_clause` | An exact piece of the opener text. Remove it when the suggested model is the model that this clause names (for example, a clause that keeps a model for review "only if necessary" does not fit when that model runs the session). Empty or absent: never remove anything. |

## Build the starter prompt

1. Read both keys. Take each value exactly as written between its backticks, spaces included. No opener: skip steps 2 and 3; the prompt is the task lines alone.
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

No opener key: the starter prompt is the task lines alone. One source: recap, model line and prompt all come from Priority 1.

Keep it tight: it is the last thing the user reads before the thread name -- "here's where to restart and what to run it on."
