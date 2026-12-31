---
title: Agent Tool Contract Checklist
type: guide
scope: seed
created: '2026-10-12'
updated: 2026-12-27
status: active
---
# Agent Tool Contract Checklist

> Part of the **Surfaces and tools** guide group -- see `GUIDES.md`.

*A checklist for any surface an agent calls: an MCP server, tools exposed to an in-app assistant, or a script whose output an instance parses and acts on. The agent is the user of the contract, so design the contract for how a model reasons, not for how the service is built inside. Use the checklist at design time, before the schema is written. Use it again as a review lens before the surface ships.*

## When it applies

- A project is about to expose tools to an agent (MCP server, in-app agent panel, function-calling API).
- An instance will parse or act on a script's output (a lint report, an apply step, a dry-run summary).
- You are reviewing an existing agent surface: run the checklist against each tool and record which items fail.

It does not apply to human-only interfaces, or to internal functions no agent calls directly.

## The checklist

**Shape each tool around intent**

1. **Design from the user's intent, not the internal API.** A tool per service method forces the model to rebuild your architecture before it can act. Name tools for what the user is trying to get done.
2. **Specify before you write the schema.** Write down the outcome, the success criteria, failure, cancellation and retry behavior, idempotency, and undo semantics first. The schema follows from these.
3. **One tool, one coherent action.** Each call is one atomic, undoable user action. Avoid catch-all tools whose mode switch changes what the call means. Batch inputs are fine when the whole batch lands as one action and one undo, and one bad entry rejects the call with no partial state.

**Identity and stable values**

4. **Stable IDs, never positions alone.** You may return positional indexes as context, but every entity the agent may act on next needs an identity that survives a mutation. If a call does invalidate IDs, its response says so.
5. **Machine-facing values stay stable.** Enum values and protocol fields never carry display or localized labels, because those change and break callers.

**Receipts and errors**

6. **Return a structured receipt.** It lists what changed, the stable IDs touched, an explicit no-op state when nothing changed, warnings, items the tool's contract lets it skip, with reasons (a bad entry is not skipped: it rejects the call, item 3), and errors the agent can act on. Shape the receipt in the read tool's vocabulary, so the agent can update its model without re-reading.
7. **Never return a success-shaped response for an adjusted outcome.** If the request was clamped, retargeted, reordered, substituted or partly skipped, the receipt says so. A tool adjusts silently only when its contract promises the adjustment and reports it.
8. **Write errors that let the agent finish the job.** Echo the offending value. List the valid set or range. Point at the nested field that failed (`items[2].status`). Name the tool or argument that fixes it. A refusal states its reason and any override that exists.

**Descriptions**

9. **Say when and why.** Cover the purpose in intent terms, the units and invariants, which neighboring tool to use instead and when, the failure and atomicity behavior, and what the receipt contains. Restating the parameter names is not a description.
10. **Put defaults and exclusivity in the prose.** Mark optional parameters as optional, state the default and any cap together, and state mutual exclusivity on both sides.

**Verification**

11. **Test through the boundary.** Verify a tool end to end: call it as the agent would, then read the state back independently. A success response alone is not proof (see `Working Principles`, "A completion is a disk fact, not a claim").

**Reads, writes and long jobs**

12. **An index read says how fresh and how complete it is.** Check freshness on every query, not once per cache window, and mark generated or macro-made content as generated. When a query finds nothing, say what the index does not cover, so "nothing found" is not read as "nothing exists". (2026-10)
13. **A write names what it read.** A write tool takes the revision, hash or text the agent read and refuses the write if the file changed since; it never overwrites a manual edit. A conflict goes to a human, and a lower-rank change (pulled content over an agent edit, an agent edit over a human edit) becomes a proposal, not an overwrite. This is the agent-tool form of the concurrency guard in `FSAccess GUI Pattern`. (2026-10)
14. **A long job returns a job ID.** A tool whose work outlasts one call returns a job ID at once, plus a status tool that bounds its own wait and says when to stop polling, so the agent never blocks on one long call. (2026-10)

## Worked example

A project exposes a task store to an agent. The first draft mirrors the service layer: `update_record(table, row_index, fields)`. Run it against the checklist:

- **Items 1 and 3 fail.** The tool is a generic writer, and "close this task" needs a different field set each time. Replace it with `close_tasks(task_ids, resolution)` and `reassign_tasks(task_ids, owner)`.
- **Item 4 fails.** `row_index` shifts when a row above it is deleted, so a two-step plan acts on the wrong row. Address tasks by their minted ID.
- **Items 3, 6 and 7.** `close_tasks(task_ids, resolution, expected_revision)` returns `{closed: [ids], already_closed: [ids], changed: true|false, revision: <new revision>}`. Closing a task that is already closed is reported as a no-op, not as a success. One unknown id rejects the whole call: nothing closes, and the error names the id.
- **Item 8.** An unknown resolution returns: "resolution 'finished' is not valid; use one of: done, wontfix, duplicate."
- **Item 13.** The agent passes the `revision` from its last read. If the store changed since, the call is refused with the current revision and nothing is written. The agent reads again and decides again.
- **Item 2.** The undo is named before the schema is written: `reopen_tasks(task_ids, expected_revision)`.
- **Item 11.** The test calls `close_tasks`, then reads the store directly and checks the rows, instead of trusting `changed: true`.

The redesigned surface is smaller, and an agent can plan a whole pass from one read: `list_tasks` returns the ids, each status and the store `revision`.

---

*Distilled at idea level from a production open-source repo's agent-tool rules and one project's agent-surface design (2026-07); written fresh, no text carried over. Related: `FSAccess GUI Pattern` (the other surface-building guide in this group), `Working Principles` (the verification stance).*
