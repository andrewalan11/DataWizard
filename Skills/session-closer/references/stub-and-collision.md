---
title: 'Stub and Collision'
type: skill-reference
parent: "[[_DataWizard/Seed/Skills/session-closer/SKILL|session-closer]]"
created: '2026-11-25'
updated: '2026-12-03'
operator: Andrew
origin: 'DW-S539 2026-11-25 - moved verbatim from session-closer SKILL.md v4.11.7 Step 3 (v4.12.0 size pass)'
edit_log:
  - 'DW-S539 2026-11-25 - created: moved verbatim from session-closer SKILL.md v4.11.7 Step 3 (v4.12.0 size pass)'
  - 'DW-S564 2026-12-01 - v4.13.0: sub-step 4 static page or legacy shell'
  - 'DW-S574 2026-12-03 - v4.13.1: sub-step 2 names mv in the device shell beside move_note'
---

*Part of the [[_DataWizard/Seed/Skills/session-closer/SKILL|session-closer]] skill*

# Stub and Collision

Detail for session-closer Step 3 (Write the close artifacts). The binding sequence is in SKILL.md Step 3; this file holds the full text of each sub-step and the parallel-instance and collision procedures, moved verbatim. Sub-step numbers are those of Step 3.

## Sub-step 2 - stub ownership, overwrite and rename

2. **If a session stub exists from orientation** (a section file with `status: in-progress` and "in progress" in the filename): **first confirm the stub is yours** -- match its `claim_id` to the one you stamped at orientation (or, if absent, its focus line and `operator`). Never overwrite a parallel instance's in-progress stub (the S178/S179 collision); if it isn't yours, leave it and claim the next available identifier. Once confirmed yours, **the stub becomes the entry -- no delete needed**: overwrite it in place with the full final entry (`write_note`, overwrite mode, complete frontmatter -- overwrite replaces the whole file, which drops `claim_id` and `status: in-progress`; the final entry never carries either, see [[YAML Schema]] Session Log Fields), then rename it to the final title with `move_note` (or `mv` in the device shell). **Carry the sweep trace forward:** the orientation flag-sweep wrote a one-line compliance trace into the stub (PI Orientation Step 6); keep that line in the final entry (see Output Format) so it survives the overwrite -- a lost trace reads as a broken sweep, not as "nothing was waiting." Solo-operator final name: `99.0 Session 113 - Brief Title.md` (section number as prefix). Multi-operator: `WV_2026-06-10_AA_01 - Brief Title.md` (session ID as prefix). See Session Identifier Format for full details. Nothing links to the stub filename (on a legacy shell the embed is added fresh in step 4; a static page has none), so the rename needs no link repair. If no stub exists (older claim workflow, or the stub was lost), write the new section file with the final title directly.

## Sub-step 3 - rename verification

3. **Verify the rename landed**: re-list the session log folder and confirm the final filename exists and the "in progress" filename is gone. If the rename failed, the full entry is intact under the stub filename -- retry the rename once; if it still fails, keep the stub filename, tell the user, and use the actual on-disk filename in step 4. (A complete entry stranded under an "in progress" name cannot be double-claimed -- its `status: in-progress` and `claim_id` are gone, and claims always go above the highest identifier -- but rename it next session.)

## Sub-step 4 - 0.2 page: static or legacy shell

4. **Static page** (`log_view: folder` in the 0.2 frontmatter): add nothing; the folder is the log. **Legacy shell** (no `log_view` field, the default): add the session embed to the shell, using the filename verified in step 3. With two or more operators, add only your own embed and do not stamp the shell (Registry 40.0, Shells). Under verify-after-claim (PI Orientation Step 3) the stub is NOT embedded at claim, so you are normally adding the embed fresh at close -- patch it into the shell in reverse-chronological position. (Legacy fallback: if an older workflow already left a stub embed in the shell, replace it with the final filename rather than adding a duplicate.)

## Parallel instance check, whole-window listing, collision after writing

> **Parallel instance check:** Before writing, re-list the session log
> section folder and verify the target identifier doesn't already exist
> as a file. Solo-operator: check the section number (e.g., 38.0).
> Multi-operator: check the session ID (e.g., `WV_2026-06-10_AA_01`).
> If another instance has claimed it since orientation, increment to
> the next available number. Multiple instances may work in parallel.
> Compare stub *content*, not just filenames -- match the `claim_id`
> (or focus line) to your session before reusing or replacing any
> in-progress stub.
>
> **List the whole window, never a truncated one.** Do not claim or
> verify an identifier from `ls | head -n`, `ls -t | head -n`, or any
> listing capped for readability -- newest-first ordering hides
> same-day siblings written minutes apart, and the file already
> holding your number may sort anywhere. Filter to the date and read
> every result.
>
> **If you discover a collision after writing,** renumber *your own*
> file, never anyone else's, and update every reference in one pass:
> the filename, `section`/`title` in frontmatter, the `## ` heading,
> the shell embed (legacy shells only), and any `edit_log` or provenance lines you already
> stamped into other files this session. A half-renamed session is
> worse than a collision -- the stale references still resolve to
> something plausible.

## Flat-file fallback

> **Flat-file fallback:** If the project's session log hasn't been migrated to shell + sections yet, skip the section file and embed steps. Instead, patch the entry directly into the flat session log file -- insert below the header, above existing entries.
