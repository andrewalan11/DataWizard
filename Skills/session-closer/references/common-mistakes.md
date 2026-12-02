---
title: 'Common Mistakes'
type: skill-reference
parent: "[[_DataWizard/Seed/Skills/session-closer/SKILL|session-closer]]"
created: '2026-11-25'
updated: '2026-12-01'
operator: Andrew
origin: 'DW-S539 2026-11-25 - moved verbatim from session-closer SKILL.md v4.11.7 Common Mistakes (v4.12.0 size pass)'
edit_log:
  - 'DW-S539 2026-11-25 - created: moved verbatim from session-closer SKILL.md v4.11.7 Common Mistakes (v4.12.0 size pass)'
  - 'DW-S552 2026-12-01 - v4.12.1: starter-prompt mistake added'
  - 'DW-S564 2026-12-01 - v4.13.0: static 0.2 page mistake added'
---

*Part of the [[_DataWizard/Seed/Skills/session-closer/SKILL|session-closer]] skill*

# Common Mistakes

Read at session-closer Step 2, before drafting the entry. The list is moved verbatim from SKILL.md; where an item restates a step rule, a pointer names the step that holds the rule.

## Common Mistakes

- **Treating "What's next" as a checklist.** It's a direction, not a mandate. The next instance should feel free to spend the entire session on one deep task if that's where the value is. Rushing through items to "complete the list" produces worse work than going deep on one thing. The user values depth over breadth.
- **Vague "What's next."** "Continue the skills work" is useless. "Build the session-closer skill — read Section 6 Proposal #1 and Section 7 Proposal #11 in the Agent Architecture doc for the spec" is useful.
- **Missing file paths in "What's next."** Every "What's next" should have at least 2-3 exact paths. The incoming instance shouldn't need to search for anything.
- **No prioritization.** Without it, the next instance treats everything as equal priority. Use "Priority 1 / Priority 2" or "The main focus is X. Also when you get a chance: Y."
- **Learnings too vague.** "Learned about MCP tools" isn't searchable. "tool_search needs multi-word descriptive queries including the tool name; single words return nothing" is.
- **Forgetting the "why."** A fresh instance doesn't know why a particular task matters. One sentence of framing prevents misunderstanding.
- **Over-narrating "What happened."** This isn't a diary. Dense, scannable, focused on what a future reader needs to know.
- **Duplicating "What's next" in quest threads.** If a workstream is already a Priority item in "What's next," don't repeat it in quest threads. The quest threads section exists for background work that's NOT the immediate focus -- things the next instance might forget about because they're not on the priority list. When all active threads are already priorities, omit the section entirely. (Rule home: `no-ledger-roster.md`, Deduplication rule. Does not apply to the Active Threads ledger, which is never deduplicated - Step 2.6.)
- **Following a stale "What's next" without re-evaluating.** If the previous session's "What's next" was written because that session was low on context (not because the items are the highest-value work), a fresh session should re-evaluate priorities rather than following the stale plan. The "What's next" reflects the best guess at the time -- a fresh context window with full project awareness may see a better path (S114).
- **Letting an item leave "What's next" without landing.** An item that was a priority last session becomes a side remark, then disappears, and no list ever held it. Every item from the previous "What's next" ends done, carried, or on a tracking list whose line the entry quotes (Step 4, landing rule). "Queued in the backlog" written from memory is the same leak: re-read the list and quote the line. (Rule home: SKILL.md Step 4, landing rule, and Step 3.5, tracking-claim verification.)
- **Reporting a clean version-control state as if it answered "is the vault up to date."** Committed, pushed, and conflict-free says nothing about whether documents still describe reality -- trackers, indexes, and dashboard-feeding frontmatter (`deadline`, `next_action`, `status`, `stage`) can be days stale inside a perfectly clean tree. When asked whether things are current, check the *documents* and say which ones you checked.
- **Writing a correction banner that enumerates what it fixed without verifying each location.** "Sections 1, 6, 9, and 10 are corrected below" is a claim; if one was missed the banner is worse than none -- it stops the next reader from checking the very place the error survives. Verify every location you name, or describe the correction without enumerating.
- **Trusting a companion or summary doc's account of a conversation.** Compressions invent certainty: a synthesis reading "X told A and B" may rest on a transcript line "I've told them," which does not establish who heard it. For anything that shapes how you approach a person or commitment, read the source, not the summary.
- **Fragmenting one continuous session into multiple entries.** If work resumes after a close on the same day, amend the existing entry (retitling if its scope grew) rather than opening a second -- a split handoff is harder to follow. Start a new entry only when the day rolls over, or when the work is a genuinely separate workstream and the earlier entry is already committed.
- **A starter prompt that restates What's next.** The close-out starter prompt points to Priority 1 in the entry's What's next; it does not copy the task text, which goes stale when the entry is amended. (Rule home: SKILL.md Step 4.5 and `references/close-out-chat.md`.)
- **Adding an embed to, or stamping, a static 0.2 page.** A 0.2 page with `log_view: folder` is a view of the folder: close adds nothing to it and changes none of its fields. (Rule home: SKILL.md Step 3, sub-step 4, and Step 3.8 item 4.)
