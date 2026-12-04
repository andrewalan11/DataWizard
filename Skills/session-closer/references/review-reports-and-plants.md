---
title: 'Review Reports and Plants'
type: skill-reference
parent: "[[_DataWizard/Seed/Skills/session-closer/SKILL|session-closer]]"
created: '2026-11-25'
updated: '2026-12-04'
operator: Andrew
origin: 'DW-S539 2026-11-25 - moved from session-closer SKILL.md Steps 3.10 and 3.5 (v4.12.0 size pass)'
edit_log:
  - 'DW-S539 2026-11-25 - created: moved from session-closer SKILL.md Steps 3.10 and 3.5 (v4.12.0 size pass); review 2: moved text restored word for word from v4.11.7'
  - 'DW-S574 2026-12-03 - v4.13.1: Step 3.5 staged-release exception noted (a Backlog item while a release is staged or Seed writes are on hold)'
  - 'DW-S581 2026-12-04 - v4.14.0: Step 3.5 insight-capture awareness and the Step 3.10 scope sentence moved in verbatim from SKILL.md v4.13.1 (two new sections); header names both'
---

*Part of the [[_DataWizard/Seed/Skills/session-closer/SKILL|session-closer]] skill*

# Review Reports and Plants

Detail for session-closer Step 3.10 (report paths and filename patterns; scope: what the closer does not compute) and Step 3.5 (Environment / tool-behavior class; insight-capture awareness, read when the insight-capture skill ran). The binding rules are in SKILL.md: Step 3.10 keeps the one-line What's next format, name-not-summarize and the silence rule; Step 3.5 keeps never session-log-only, plant now in the Platform and Environment Behaviors guide cluster (a Backlog item while a release is staged), and close the source note and its board ask in the same pass. Text below moved verbatim from v4.11.7, except the staged-release note added in v4.13.1. The last two sections moved verbatim from SKILL.md v4.13.1 in v4.14.0.

## Step 3.10 - Learning Reports folder and report filename patterns

List the project's Learning Reports folder (`{infrastructure folder}/Learning Reports/` for full-convention projects, e.g. `{home}/_Infrastructure - {ProjectName}/Learning Reports/`; `{home}/Learning Reports/` for flat; canonical location: the Review Automation guide's "Report locations" section). For any report file with `status: pending-review` (`Meta-Learning Report - *`, `Health Audit Report - *`, `Content Interests Report - *`, `Look-Back Report - *`), add one line to "What's next":

"A [review type] report is waiting for your review: [filename]."

## Step 3.5 - Environment / tool-behavior class

- **Environment / tool-behavior**: A platform, MCP, sandbox, git, or shell gotcha (a tool that fails in a specific way, a mount or sync limitation, an auth or permission quirk). These have a standing home -- the **Platform and Environment Behaviors** guide cluster (`Seed/GUIDES.md` lists the members: MCP Reliability, Cowork Build Environment, Git Guide troubleshooting, Chrome and web tools, scheduled tasks, and so on). Route each one to the cluster guide it fits and plant it now (while a Seed release is staged or Seed writes are on hold, record it as a Backlog item instead - SKILL.md Step 3.5); a one-line entry with `(project, YYYY-MM)` provenance is enough. Support and debugging sessions produce these in batches and are the sessions most likely to close with "files updated: none" -- six environment facts from one such session sat unrouted for two months until a meta-learning review found them. Do not leave them as session-log-only. **When the behavior came from another project** (an exchange note or a board ask), close the source in the same pass as the plant: set the note's `status: done` with a one-line resolution naming the release, and close its board ask (`done` + `resolution:`). A planted note left open looks unplanted - one sweep found 8 of 13 incoming notes already planted in earlier releases but still open, with their board asks. (DataWizard, 2026-10)

## Step 3.5 - Insight-capture awareness

If the insight-capture skill ran mid-session, start from its report of what was planted where and verify nothing new surfaced since, rather than a from-scratch triage. Otherwise do the full triage.

## Step 3.10 - moved from SKILL.md (v4.14.0)

The session-closer does **not** compute review staleness or nudge on session/day thresholds: detecting that a health audit, meta-learning review, or Content Interests refresh is due, and running the scan that produces its report, is the scheduled review automation's job (**Review Automation** guide).
