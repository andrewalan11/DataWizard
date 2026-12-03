---
title: Harvest Workflow Guide
type: guide
created: '2026-04-25'
updated: '2026-12-03'
operator: Andrew
status: active
edit_log:
  - "DW-S182 2026-06-13: folded Protocol 6.0 completion note; repointed
    cross-refs to post-demolition homes"
  - "DW-S262 2026-08-08: added Multi-destination/not-ready destinations edge
    case (embeddable synth-note pointer; D116)"
  - 'DW-S446 2026-10-31 - Seed error-check fixes: Harvest Log name'
  - 'DW-S456 2026-11-02 - removed two dead links to a maintainer-only design note (release smoke test blocker)'
  - 'DW-S456 2026-11-02 - depersonalized examples (names replaced with neutral placeholders)'
  - 'DW-S470 2026-11-06 - Fathom Meeting Index reference removed (index archived); speaker-label slip line; multi-project sources close per-project harvest_log lines (D168)'
  - 'DW-S567 2026-12-02 - Step 3 writes to the session entry, not 0.2 (D195)'
  - 'DW-S568 2026-12-02 - Seed 1.16.1: new check 4 (meeting recorders - Fathom stops when its recorder leaves); Fireflies label drift on rejoin (Weave)'
  - 'DW-S571 2026-12-03 - Seed 1.16.2: check 4 - Fireflies shared page signed out holds only the start (Weave)'
tags:
  - protocol
  - harvesting
  - DataWizard
---

# Harvest Workflow Guide

*A practical walkthrough of harvesting content from source material into project documents.*

## What Harvesting Is

Harvesting means reading a source file (transcript, article, clipping, contributor document) and synthesizing relevant content from it into project documents. The source is the origin; the project document section is the destination. "Synthesize" is the key word -- don't transcribe or copy, extract the ideas and restate them in the voice of the destination document.

Enrichment (creating companion notes via the pipeline) is also a form of harvesting. Both pipeline enrichment and manual harvest use the same YAML tracking. The `c_` prefix on companion links distinguishes pipeline output from manual harvest in the `harvested_into` array.

## The Three Provenance Layers

Harvest provenance lives in three places, each at a different zoom level:

| Layer | Where | What it records | Analogy |
|---|---|---|---|
| **Source YAML** | Frontmatter on each source file | Machine-queryable state and routing | The database |
| **Harvest Log (0.4)** | One file per project | Scannable routing index | `git log --oneline` |
| **Session Log** | Session log entries | Full narrative with editorial context | `git log -p` |

The source YAML is the single source of truth. The log is a convenience view. The session log is the full story. If the log disappeared, nothing would be lost.

## Before You Harvest

### 1. Check source status

Read the source file's YAML frontmatter. Look at `harvest_status`:

- **Field absent:** Untouched. Proceed.
- **`pending`:** Flagged for harvest. Proceed.
- **`harvested`:** Already processed. Check `harvested_into` to see where content went. Confirm with the user before re-harvesting.
- **`reviewed`:** Read but nothing was worth harvesting. Check `harvest_notes` for the reason. Confirm before re-opening.
- **`superseded`:** Replaced by a newer version. Find the newer version instead.

### 2. Check project assignment

Look for `harvest_for` in the source YAML. This tells you which project(s) the content belongs to.

- If `harvest_for` is set, you know the destination project.
- If a harvest hub has already read the call for several projects, `harvest_for` and your `harvest_log` line were set at routing: work your section (transcript-harvest skill, Accept a hub section) instead of re-harvesting.
- If neither exists and the source is in a project folder, the project is implicit.
- If none of the above, ask the user which project this source belongs to. Do not harvest without a destination.

### 3. Check segmentation (transcripts only)

For transcripts, look for `segmented: true` in YAML. If missing, the transcript needs `##` section headers before harvesting -- these are citation anchor points. Either run `segment_transcript.py` or add headers manually.

### 4. Check the recording is whole (meeting recorders)

A meeting recorder can miss part of a call. Before you harvest, check that the recording runs to the end of the call.

- **Fathom stops when its recorder leaves.** A Fathom recording ends when the person who recorded it drops off the call (here: they rejoined from a phone). The rest of the call is not in Fathom. Look for another bot's recording of the same call (Fireflies or similar). (Weave, 2026-11)
- **A Fireflies shared page read signed out holds only the start of the call.** The operator opens it signed in, and the agent reads that page: Chrome MCP and Web Tool Behaviors, 2.0, rung 19. (Weave, 2026-11)

## During the Harvest

### Read first, then synthesize

Read the entire source before extracting anything. Understand the full context, then synthesize -- one idea per paragraph, in the voice of the destination document.

### Citation format

Use wikilink citations with section anchors: `([[Source Title#Section Header|YYYY-MM-DD]])`. This creates a clickable trail from idea back to source.

### Editorial principles

- Synthesize, don't transcribe. Restate ideas; don't reproduce the conversation.
- Preserve tensions and disagreements. Don't flatten nuance.
- Include speaker attribution where relevant. Transcription speaker labels slip at turn changes (Fathom especially): credit a point by what was said, and note the slip where you correct a label. Labels also drift when someone rejoins from another device (Fireflies): that person's lines can carry another participant's name. Check attribution against the content before you harvest. (Weave, 2026-11)
- Extract `lexicon_candidates` if the source contains novel language or framings.
- For sources with `highlighted_by_hand: true`, focus on highlighted passages first.

## After the Harvest -- The 3-Step Checklist

A harvest is not complete until all three steps are done for each source. Treat each source as one atomic unit -- complete all steps before moving to the next source. If context runs out mid-harvest, note the incomplete state in the session log and flag it to the human.

### Step 1: Update Source YAML

Set the four harvest fields on the source file:

**Before:**
```yaml
type: meeting-transcript
harvest_for: Weave
segmented: true
```

**After (first harvest):**
```yaml
type: meeting-transcript
harvest_for: Weave
segmented: true
harvest_status: harvested
harvested_into:
  - "[[c_2026-03-31 Team Call]]"
  - "[[Project Codex#Section XIV]]"
  - "[[Project Canon#4.0 Example Section]]"
harvest_date: 2026-04-25
harvest_notes: "Initial harvest. Extracted ARG tech stack framing and bonding curves discussion. Filtered interpersonal sidebar."
```

**After (re-harvest):**
```yaml
harvest_status: harvested
harvested_into:
  - "[[c_2026-03-31 Team Call]]"
  - "[[Project Codex#Section XIV]]"
  - "[[Project Canon#4.0 Example Section]]"
  - "[[ReWoven Vision#3.0 Governance]]"
harvest_date:
  - 2026-04-25
  - 2026-05-10
harvest_notes: "Supplemental harvest for ReWoven. Original harvest was Weave-focused."
```

When re-harvesting, append to `harvested_into` rather than replacing it. Convert `harvest_date` to an array with the new date appended (most recent last). This preserves the full trail of when the source was touched.

For sources with nothing to harvest:
```yaml
harvest_status: reviewed
harvest_date: 2026-04-25
harvest_notes: "Read in full. Content is operational planning with no harvestable material for project docs."
```

### Step 2: Update the Harvest Log

Add a row to `0.4 Harvest Log - [Project].md` in the appropriate source type section:

```markdown
## Transcripts

| Source | Harvest Date | Destinations | Agent |
|---|---|---|---|
| 2026-03-31 Team Call | 2026-04-25 | Project Codex XIV; Project Canon 4.0 | Claude |
```

If the log doesn't exist yet, create it using the template from the Harvest Provenance Architecture design doc. Group by source type from day one: Transcripts, Articles and Clippings, Contributor Documents, Pending.

The Pending section doubles as a lightweight harvest queue:

```markdown
## Pending

| Source | Type | Likely Destinations | Notes |
|---|---|---|---|
| 2026-04-10 Design Review | transcript | Project Codex, Project Canon | Has harvest_for: Weave |
```

### Step 3: Session Log

Add harvest details to the session entry (your own file) at the end of the session as part of normal session logging -- not after each individual source. Do not write them into the 0.2 page. The harvest narrative is part of the session entry, not a separate log.

## Edge Cases

### Re-harvesting a source

When returning to a previously harvested source (e.g., a supplemental pass or new project assignment), append to `harvested_into` rather than replacing it. Convert `harvest_date` to an array with the new date appended (most recent last). Add context in `harvest_notes` explaining why the source was revisited.

### Multi-project sources

Sources with `harvest_for: [ProjectA, ProjectB]` need harvest into each project's documents. Each project closes its own `harvest_log` line on the source, and `harvest_status` is the roll-up of those lines - never hand-set it on a multi-project source (grammar and roll-up: [[YAML Schema]], Harvest Tracking). Update the log in each project.

### Multi-destination or not-ready destinations

When a harvest fans out to several destination docs, or a destination is contested or not yet ready (mid-edit under concurrent operation, awaiting a team decision), don't synthesize straight into those docs. Harvest once into a `c_` synth note of self-contained, embeddable `##` sections and let each destination transclude the section it needs. Full convention: [[Conventions Registry]] (Harvest via embeddable synth note).

### Companion-only enrichment

A companion note (`c_` prefix) is a separate AI-generated note containing enrichment output -- summaries, tags, themes, lexicon candidates -- for a source file. Companions live in `_Companions/` with mirrored subfolder structure and are created by the enrichment pipeline. Source files are never modified except for YAML updates and transcript section headers; all synthesis goes in the companion. See the Companion notes entry in the [[Conventions Registry]] (or the [[YAML Schema]]) for the full companion note architecture.

When the pipeline creates a companion note but no manual harvest into project docs happens, the source YAML still gets updated (`harvested_into` includes the `c_` link, `harvest_status: harvested`). But the log does NOT get a row -- the log tracks project-document routing, not companion creation.

### The companion: field

The `companion:` field on source files and the `c_` entry in `harvested_into` are partially redundant. Both are valid. `harvested_into` is the canonical routing record; `companion:` is a convenience for pipeline scripts that need quick companion lookup.

## Related Documents

- [[YAML Schema]] -- field definitions
- [[Editorial Principles]] -- synthesis guidance
- [[Conventions Registry]] -- ledger/log-discipline conventions and citation format
- transcript-harvest skill -- workflow for transcript sources (now includes segmentation and lexicon criteria)
- document-harvest skill -- workflow for non-transcript sources
