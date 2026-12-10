---
title: 'Changelog'
type: skill-reference
parent: "[[_DataWizard/Seed/Skills/session-closer/SKILL|session-closer]]"
created: '2026-10-18'
updated: '2026-12-10'
operator: Andrew
origin: 'DW-S422 2026-10-18 - moved verbatim from session-closer SKILL.md v4.10.3'
edit_log:
  - 'DW-S574 2026-12-03 - v4.13.1: entry added; the v4.11.7 line moved in verbatim from SKILL.md frontmatter (rolling window); the oldest edit_log line of this file rotated into the block (5-entry window)'
  - 'DW-S581 2026-12-04 - v4.14.0: entry added; nine incident notes moved in from SKILL.md (seven new bullets, one sentence added to the Step 3.6 bullet); the two DW-S539 lines moved in verbatim from SKILL.md frontmatter (rolling window); the oldest edit_log line of this file rotated into the block (5-entry window)'
  - 'DW-S587 2026-12-04 - v4.14.1: entry added; the DW-S564 v4.13.0 line moved in verbatim from SKILL.md frontmatter (rolling window); the oldest edit_log line of this file rotated into the block (5-entry window)'
  - 'DW-S636 2026-12-09 - v4.14.2: entry added; the DW-S552 v4.12.1 line moved in verbatim from SKILL.md frontmatter (rolling window); the oldest edit_log line of this file rotated into the block (5-entry window)'
  - 'DW-S643 2026-12-10 - v4.14.3: entry added; the DW-S564 review fixes line moved in verbatim from SKILL.md frontmatter (rolling window); the oldest edit_log line of this file rotated into the block (5-entry window)'
---

*Part of the [[_DataWizard/Seed/Skills/session-closer/SKILL|session-closer]] skill*

# Changelog

```yaml
  - 'DW-S643 2026-12-10 - v4.14.3: small fix release, wording only, no text moved - close-out-chat.md When to give it: Priority 1 means the first thing to pick up in What''s next, whatever words the entry uses for it, and What''s next has no Priority 1 only when it names nothing to pick up (an entry that names its first task in other words no longer reads as no Priority 1); close-out-chat.md When a sub-agent runs the close: when another live session holds Priority 1, the relay section holds the recap, the model line and the thread name box; SKILL.md Step 5 opens with At an unattended close, skip the thread name box (Step 4.5 and close-out-chat already skip the block there); SKILLS.md row: the closed: time is its own sentence, so it no longer reads as the sub-agent''s job; no script change, no Project Instructions change; sources: a final pre-install review of 4.14.2 and a recount of closer trace lines across projects (DataWizard, 2026-12)'
  - 'DW-S636 2026-12-09 - v4.14.2: small fix release, no text moved - the starter prompt is decided before the closer trace line and recorded there: the trace line gains a starter prompt: item (yes; yes (via lead) when a sub-agent runs the close; or no with one of three fixed reasons: no Priority 1, unattended, Priority 1 held by a live session), and a yes with no box in chat is a failed close; the Step 0 branch row for close-out-chat becomes an always row, read at Step 4 before the trace line and used at Step 4.5, and the sentence Leave out close-out-chat is removed, so the branch table, Step 4 and Step 4.5 agree; Step 4.5 opens with At an attended close and is required at every attended close, both tiers, with one test (What''s next has a Priority 1) and three removals, and a sub-agent that runs the close ends its report with a section headed For the operator - give word for word, holding the close-out block and the thread name box, which the lead gives word for word as the last thing in its message; Step 2 chat deliverable names the close-out block and the thread name; close-out-chat.md defines unattended (a scheduled task, or a run no operator started in chat and no operator will read; a close a sub-agent runs for a lead thread with an operator is attended; in doubt, attended), the ledger removal needs an Active Threads ledger and another session, a new section for a close run by a sub-agent, a project rule may end the close with more than one ready prompt (the Priority 1 prompt counts as the starter prompt), and the relay section comes at every attended close (thread name box only when there is no Priority 1) with a first line that tells the lead to give it word for word; ruled behaviour change: with no opener key the starter prompt is the task lines alone (was: no prompt), and Templates/Vault Config - Template.md says the same; SKILLS.md row -> v4.14.2; Cowork Build Environment 8.2 gains the lead-side relay bullet; output-format.md unchanged (its trace placeholder holds no form); sources: a plan review with a count of closer trace lines across projects, and operator rulings (DataWizard, 2026-12)'
  - 'DW-S587 2026-12-04 - v4.14.1: small fix release, no text moved - Step 3.13 states the binding rule: at a full close of a multi-operator project the flag expiry pass always runs, in two parts - the scan (always, no operator needed) and the choice (the operator is asked in chat to refresh or expire each flag past its date; the instance never chooses; if nobody can choose, no flag changes); a project or operator rule turns off only the team flag prompt (Step 3.12), and with the prompt off a close sets no flags (the ungraceful-close auto-flag is off too); one result line at the end of What happened always starts with flag expiry: (three fixed forms, also for nobody can choose); output-format.md has a slot for it; Step 0 table rows 3.12 and 3.13, Step 3.12 and multi-operator-flags.md match (sources: DW-S585 watcher, DW-S587 Fable consult must-fix 1, DW-S587 Fable review must-fixes 1 and 2); Step 0 branch row for a tool-behavior learning is full close only, and a new sentence after the branch table says a row whose step a lite close skips is not a branch (DW-S581 Fable review; interim rule of Pilot Register row 11); output-format.md trace-line placeholder holds no form, the line is written last at Step 4 (DW-S581 Opus review); intro says most binding rules are stated in SKILL.md (DW-S581 Opus review); metadata-and-links.md header no longer says stamp_editlog.py quotes for you (DW-S578 Opus and Fable reviews); the DW-S564 v4.13.0 line moved in verbatim from SKILL.md frontmatter (rolling window); duplicate removal and the reference-file edit_log window rule move to 4.15.0 (DataWizard, 2026-12)'
  - 'DW-S581 2026-12-04 - v4.14.0: moves-only size pass (Rule Map DW-S578 rev 1), no rule removed, no rewording - 16 rows moved word for word: Step 2, Step 3.5, Step 3.7 and Step 4 harvest text (R027, R069, R076, R077, R139) to the new references/harvest-close.md; Step 2.6 next: owed-list detail (R037) to active-threads-ledger.md; Step 3.5 insight-capture awareness (R060) and Step 3.10 review scope (R103) to review-reports-and-plants.md (header names both); Step 3.14 Board bullets (R127-R129) to board-at-close.md; Step 4.5 Next up, Suggested model and three sentences (R147, R148, R150, R152, R154) to close-out-chat.md; 9 story rows (R020, R023, R056, R063, R074, R113, R118, R120, R125) to the incident notes below; 8 pointer lines left in SKILL.md (Steps 2, 2.6, 3.5 twice, 3.7, 3.14, 4, 4.5); added: Step 0 branch check table (each fact adds a reference file, read at the step named) and the Step 4 closer trace line (last vault write of the close), plus a trace-line placeholder in output-format.md; the two DW-S539 lines moved in verbatim from SKILL.md frontmatter (rolling window); duplicate removal deferred to 4.14.1 (DataWizard, 2026-12)'
  - 'DW-S574 2026-12-03 - v4.13.1: approved should-fixes from the watched 4.13.0 close, no section moves - Step 3.5 tool-behavior plant becomes a Backlog item to plant once the release lands while a Seed release is staged (pinned hashes) or Seed writes are on hold, and review-reports-and-plants.md carries the same exception; Step 3 sub-step 2 and stub-and-collision.md name mv in the device shell beside move_note for the stub rename; Step 3.9 asks for a one-line orphan sweep result in the entry; Step 3.8 item 3 keeps one hand-edit clause (single-quote, double any apostrophe) and points to YAML Schema 4.0, and the claim that stamp_editlog.py quotes the entry itself is removed; Step 2.5 edit_log example single-quoted; ruled behaviour change: the multi-operator-flags.md team flag prompt asks in chat by default, picker only when the operator asks; the v4.11.7 line moved in verbatim from SKILL.md frontmatter (rolling window) (DataWizard, 2026-12)'
  - 'DW-S564 2026-12-01 - v4.13.0: the 0.2 page has three forms - static page (frontmatter log_view: folder; the folder is the log), legacy shell (no field, the default; today''s behaviour) and flat file (unchanged); Step 0 table rows for the embed and the orphan sweep, Step 0 reads references/multi-operator-flags.md when 0.0 lists two or more operators, and names the 0.2 form test; Step 2.5 parent wording, new closed field (UTC, YYYY-MM-DDTHH:MMZ, no seconds, written at every close), solo section a whole number unquoted; Step 3 sub-step 1 keeps the number the stub claimed (no re-derive at close, 0.2 not read for numbers), sub-step 4 adds nothing to a static page and one own embed to a legacy shell, unstamped with two or more operators; Step 3.8 never stamps shared multi-writer files with two or more operators, apostrophe rule (write it twice inside a single-quoted entry), item 4 solo only and never the static page; Step 3.9 session log out of the check once the page is static, orphan sweep only on a solo legacy shell; Step 4 points to the shared files a close still writes; multi-operator-flags.md gains Shared files at close and Shell embeds at close (multi-operator-only text placed there to hold SKILL.md size); stub-and-collision.md sub-step 4; output-format.md solo example path fixed, closed in both templates; one Common Mistakes line; intro names this changelog. Not in this version: rollback copies are still written beside the live file; edit_log trim stays off; trim-to-archive, the next group of small closer requests and a moves-only size pass wait for a later version (DataWizard, 2026-12)'
  - 'DW-S564 2026-12-01 - v4.13.0: static 0.2 page or legacy shell; closed in UTC; keep the claimed number; multi-operator rules in references/multi-operator-flags.md (read at Step 0); apostrophe fix'
  - 'DW-S564 2026-12-01 - review fixes'
  - 'DW-S564 2026-12-01 - v4.13.0: entry added; the v4.11.6 line moved in verbatim from SKILL.md frontmatter (rolling window); the oldest edit_log line of this file rotated into the block (5-entry window)'
  - 'DW-S552 2026-12-01 - v4.12.1: Step 2.6 reads active-threads-ledger.md only when an arc was touched, opened or resolved; Step 3.14 reads board-at-close.md for posting only when the session filed an outbound item, holds a claim, or must post an awareness ask; Step 3.8 no trim of edit_log at close (add the line only) until the trim rule moves old lines to an archive and the script and skill agree on who trims, and metadata-and-links.md summary matches; Step 3.5 wording fix; output-format.md legacy roster pointer goes straight to no-ledger-roster.md; Step 4.5 retitled and gains the starter prompt (new references/close-out-chat.md, two Vault Config opener keys, skip rules); one Common Mistakes line'
  - 'DW-S552 2026-12-01 - v4.12.1: conditional reads at Steps 2.6 and 3.14; Step 3.8 no trim at close; Step 4.5 starter prompt (references/close-out-chat.md); wording nits'
  - 'DW-S552 2026-12-01 - v4.12.1: entry added; the v4.11.5 line moved in verbatim from SKILL.md frontmatter (rolling window); the oldest edit_log line of this file rotated into the block (5-entry window)'
  - 'DW-S539 2026-11-25 - v4.12.0: size pass - Step 3 stub, rename, embed and collision detail moved verbatim to references/stub-and-collision.md; Step 2.6 ledger procedure to references/active-threads-ledger.md; Common Mistakes list to references/common-mistakes.md; Step 3.14 board commands and the anything-else branch detail to references/board-at-close.md; Step 3.8 array-append and link-check procedures to references/metadata-and-links.md; Step 3.10 report paths and filename patterns and Step 3.5 environment-bullet detail to references/review-reports-and-plants.md; Step 4 gate-queue bullet detail to references/infrastructure-at-close.md; Step 0 lite list replaced by a compact Step | Lite | Full table carrying the operator tier rulings (Step 1 synthesis check, Step 2.6 and Step 4.5 run in both tiers; Step 4 tool inventory and gate queue run in a lite close only when the session designed, built, brought live or decided something they cover); Synthesis Check folded into Step 1 and Step 3.5; Relationship to Other Files folded into Steps 3 and 4; Step 3 same-day amend reminder; Step 4 tool inventory and gate bullets shortened to rule plus pointer; repeats removed (2.5 title formats, 3.10 lite skip, 3.12-3.13 solo skip); incident stories moved to the notes section below; fixes - SKILL edit_log window, triage pointer, Step 2.5 wording (before writing), single Output Format pointer, owed-list persistence and array re-read timing restored, intro and flat-file wording restored; reference files keep the same 5-entry edit_log window'
  - 'DW-S539 2026-11-25 - review fixes and operator tier rulings (Step 0 table, Step 1 both tiers, Step 3 amend reminder, Step 4 lite clause; review 2: Step 0 row 3.12)'
  - 'DW-S539 2026-11-25 - v4.12.0: size pass - detail moved to references (stub-and-collision, active-threads-ledger, common-mistakes, board-at-close, metadata-and-links, review-reports-and-plants, infrastructure-at-close); Step 0 tier table'
  - 'DW-S539 2026-11-25 - v4.12.0: the v4.11.3, v4.11.2 and v4.11.1 lines moved in verbatim from SKILL.md frontmatter (rolling window); v4.12.0 entry; incident notes section added'
  - 'DW-S539 2026-11-25 - review fix and rulings pass: v4.11.4 line rolled in from SKILL.md frontmatter (rolling window); v4.12.0 entry rewritten to final state; four older edit_log lines of this file rotated into the block (5-entry window)'
  - 'DW-S530 2026-11-22 - decision status words (B-0478): v4.11.7: Step 2 a proposed Decision Log entry names its status (Binding or Working approach)'
  - 'DW-S480 2026-11-08 - v4.11.6: Step 3.14 branch for a hub-project session that edited files of a solo project (Registry 15.0 exception; D173)'
  - 'DW-S480 2026-11-08 - v4.11.6: the v4.11.0 line moved in verbatim from SKILL.md frontmatter (rolling window)'
  - 'DW-S456 2026-11-02 - v4.11.5: Pre-close reflection - dead link to a maintainer-only note replaced with its two-sentence rationale (release smoke test blocker; Fable-reviewed)'
  - 'DW-S446 2026-10-31 - Seed error-check fixes: v4.11.4 gate rows, board ids, Harvest Log'
  - 'DW-S446 2026-10-31 - v4.11.4: the v4.10.4 line moved in verbatim from SKILL.md frontmatter (rolling window)'
  - 'DW-S443 2026-10-28 - v4.11.3: Step 3.5 tool-behavior bullet - close the source note and its board ask in the same pass as the plant'
  - 'DW-S443 2026-10-28 - v4.11.3: the v4.10.3 line moved in verbatim from SKILL.md frontmatter (rolling window)'
  - 'DW-S433 2026-10-21 - v4.11.2: Step 2 a proposed Decision Log entry is written into the entry or a working doc before close (Community Stack ask); Step 3.11 uses the 30 / 50 KB sizes and points at Conventions Registry 7.0'
  - 'DW-S433 2026-10-21 - v4.11.2: the v4.10.2 line moved in verbatim from SKILL.md frontmatter (rolling window)'
  - 'DW-S424 2026-10-19 - v4.11.1: Step 3.10 also surfaces pending Look-Back Reports (session look-back scan, leak prevention fix 3)'
  - "DW-S424 2026-10-19 - v4.11.1: the v4.10.1 line moved in verbatim from
    SKILL.md frontmatter (rolling window)"
  - 'DW-S422 2026-10-18 - v4.11.0: landing rule - Step 4 action-items bullet made a required landing rule with one dated Waiting-on checklist; Step 2.6 ledger next: is the owed list; Step 3.5 tracking-claim verification; Step 0 lite list; output-format landing check and Waiting-on pointer; Common Mistakes bullet (leak prevention fix 1)'
  - 'DW-S422 2026-10-18 - v4.10.4: sectioned - output templates, multi-operator flag steps, no-ledger roster, triage guidance and old edit_log moved verbatim to references/; steps unchanged'
  - "DW-S422 2026-10-18 - v4.11.0: the v4.10.0 line moved in verbatim from
    SKILL.md frontmatter (rolling window)"
  - "DW-S422 2026-10-18 - created: moved verbatim from session-closer SKILL.md
    v4.10.3"
  - 'DW-S402 2026-10-13 - v4.10.3: Step 3.14 board asks posted at write time; close verifies and backfills (B-0081)'
  - 'DW-S400 2026-10-12 - v4.10.2: Step 3.8 link-resolution check (dw_lint C5 or find recipe)'
  - 'DW-S398 2026-10-12 - v4.10.1: Step 3.14 awareness posting question (intent: awareness, ruling R8)'
  - "DW-S388 2026-10-06 - v4.10.0: Step 3.14 board rule (asks for outbound items,
    claims released; Cowork hand path per ruling R4); Step 3.13 claim-expiry
    pointer (Coordination Board T20 Chunk 3)"
  - "DW-S366 2026-09-22 - v4.9.0: Step 3.14 cross-project write check
    (canon write gate, closer-side)"
  - DW-S158 2026-06-08
  - DW-S159 2026-06-08
  - DW-S161 2026-06-09
  - DW-S167 2026-06-10
  - DW-S168 2026-06-11
  - DW-S183 2026-06-14 - repointed archived Protocol Summary refs (D99)
  - DW-S186 2026-06-15
  - "DW-S196 2026-06-22 - v4.0 ceremony diet: D88 thresholds table, D98
    session-lite tier, D93 protocol-version drop, orphan 3.7 + Step 2.5 edit_log
    fixes, S179 stub guard, renumber"
  - "DW-S198 2026-06-23 - v4.1: defer shell embed to close + strip claim_id
    (verify-after-claim)"
  - "DW-S211 2026-06-29 - v4.2: Active Threads ledger maintenance (D105);
    in-place + entry pointer, legacy in-entry roster kept as fallback"
  - "DW-S235 2026-08-04 - v4.2.1: Step 2.6 no-ledger fallback made explicit and
    mandatory (mode-selector line + REQUIRED lead-in; field failure in a
    multi-operator project)"
  - "DW-S235 2026-08-04 - v4.2.1 (cont.): Step 3.12 re-flag merge rule (flag_for
    is a shared unread-queue; never overwrite pending state)"
  - "DW-S243 2026-08-05 - v4.2.2: Step 3.5 header-variant tolerance note (###
    Findings learnings-equivalent)"
  - "DW-S250 2026-08-06 - v4.3.0: Step 3.10 threshold nudges retired ->
    pending-review-report surfacing only; cadence numbers moved to Review
    Automation guide (D114 supersedes D88 home)"
  - "DW-S258 2026-08-08 - v4.4.0: Step 4.5 next-session recap + suggested-model
    send-off, delivered just before the thread name (Step 5 unchanged)"
  - "DW-S258 2026-08-08 - v4.4.1: Step 5 presents the thread name in a fenced
    code block (renders as a one-click-to-copy box in chat)"
  - "DW-S270 2026-08-15 - v4.5.0: Step 3 stub overwrite + move_note rename
    replaces delete_note (no destructive-op permission prompt); rename
    verification step added"
  - "DW-S272 2026-08-18 - v4.6.0: flag anatomy at set-time + budget +
    defer-keeps-name (3.12); expiry pass (new 3.13, sole automatic writer of
    expired-unread); sweep-trace carry-forward (Step 3 + Output Format);
    approval-gate restated to lean form (Steps 2-4: files-touched + What's next
    only, three judgment-class stop-and-asks kept); KY_06 hardening (3.9
    add-not-offer + orphan sweep excl. in-progress stubs; parallel-instance
    whole-window listing + collision recovery; 4 Common Mistakes)"
  - DW-S279 2026-08-18 - generic-names sweep of the two 3.12 examples (C2, Seed
    depersonalization; Flag Surfacing Chain B2)
  - "DW-S284 2026-08-24 - v4.6.1: Step 3.5 gains the Environment / tool-behavior
    triage class routing to the Platform and Environment Behaviors cluster (S216
    support-session failure mode; meta-learning review S210-S220)"
  - "DW-S284 2026-08-24 - v4.6.2: What's next standing-proposals rule - check
    before carrying, strike on resolution (S248; meta-learning review
    S247-S255)"
  - "DW-S289 2026-08-26 - v4.6.3: Step 4 gains the Tool inventory bullet
    (designed / built / live rows in the project's 0.6 Registry; a
    designed-but-unbuilt tool is inventoried too) - the structural fix for a
    tool being re-designed in a collaborator project because the existing one
    was not on any reader's path"
  - "DW-S303 2026-08-30 - v4.6.4: Step 3.8 array-safe stamping - the
    update_frontmatter-for-efficiency line replaced with the append rule (bare
    array = wipe; append at the array tail, not the last item line;
    re-read-and-verify fallback)"
  - "DW-S309 2026-08-30 - placeholder sweep: Alice/Ben/Cara -> Operator-A/B/C in
    examples (cosmetic, no version bump; S289 rule; meta-learning review
    S288-S300)"
  - "DW-S308 2026-08-31 - v4.7.0: Step 4 gains the Operator Gate Queue feeding
    bullet (D126; replaces the tool-inventory gate line); Step 4.5 model
    heuristic slimmed to the Registry's Model routing pointer; Step 2.6
    sectioned-ledger note"
  - "DW-S324 2026-09-04 - v4.8.0: Step 3.8 rolling edit_log window (last 5,
    quote-on-write, trim-in-same-write) + origin field verification/backfill +
    manifest declared canonical per-file provenance, required at every close
    tier (D127)"
  - 'DW-S330 2026-09-04 - v4.8.1: Step 3.10 listing path moved to the infrastructure folder Learning Reports (Weave FR WV_2026-09-02_AA_01; single home = Review Automation guide)'
```

## Why these rules exist (incident notes)

Story sentences moved out of SKILL.md at v4.12.0 (DW-S539), word for word, with the step each belongs to. SKILL.md keeps the rule and its short provenance stamp. v4.14.0 (DW-S581) moved nine more the same way.

- **Step 1 - cross-cutting synthesis first** (rationale, moved with the v4.14.0 size pass): "Rationale: synthesis degrades across context boundaries but mechanical execution doesn't -- synthesis and cross-item pattern recognition are the first capabilities to degrade as a context window fills, while tool use and file operations are the last; capturing the thinking before the mechanical close steps protects the part that is most at risk."
- **Step 2 - a proposed Decision Log entry is written down before close** (Community Stack, 2026-10): "one project had to rebuild a proposed decision from the records a session later."
- **Step 2 - judgment-class gate (ceremony diet)** (rationale, moved with the v4.14.0 size pass): "The gate sits only where a write is irreversible or speaks for others; a blanket gate everyone silently skips erodes the rules that matter (ceremony diet, S196)."
- **Step 2.6 - no-ledger mode is REQUIRED** (Field failure, 2026-07, multi-operator project): "three consecutive closes correctly detected the missing ledger, then dropped the roster entirely -- leaving that operator's open arcs invisible to the rest of the team."
- **Step 2.6 - standing proposals: check before carrying, strike on resolution** (DataWizard, 2026-08): "One proposal propagated through roughly ten handoffs after its spec was already complete."
- **Step 3.5 - Environment / tool-behavior class** (DataWizard): "six environment facts from one such session sat unrouted for two months until a meta-learning review found them."
- **Step 3.5 - close the source note in the same pass as the plant** (DataWizard, 2026-10): "one sweep found 8 of 13 incoming notes already planted in earlier releases but still open, with their board asks."
- **Step 3.5 - the session log is a handoff document** (rationale, moved with the v4.14.0 size pass): "The session log is a handoff document, not a knowledge store: future instances read the last 2-3 entries for orientation, then work from design docs and skills, so detailed findings, patterns, tool evaluations and architectural implications belong where they will meet them during task-specific work. A finding that exists only in the session log will likely be missed."
- **Step 3.5 - tracking-claim verification** (rationale, moved with the v4.14.0 size pass): "A claim written from memory is the worst leak: the log says the item is safe when no list holds it."
- **Step 3.6 - convention-change check:** "Five weeks of undocumented convention change (the _ prefix migration, S58-S63) is the pattern this prevents." "This step catches drift at the source (the _ prefix migration, S58-S63)."
- **Step 3.9 - section-shell sync** (rationale, moved with the size pass): "This catches the most common drift pattern -- adding sections without updating the shell -- at the point of creation, plus the parallel-instance variant where one instance writes its entry and skips the patch."
- **Step 3.8 - metadata verification** (rationale, moved with the size pass): "This step catches metadata drift at the source rather than requiring periodic remediation passes."
- **Step 3.11 - file size check** (rationale, moved with the v4.14.0 size pass): "This catches growth before overflow."
- **Step 3.12 - operator field** (rationale, moved with the v4.14.0 size pass): "This field powers the "Recent Team Activity" section of the team dashboard and makes authorship queryable via Bases/Dataview." "The field is still useful if the project gains team members later."
- **Step 3.14 - cross-project write check** (rationale, moved with the v4.14.0 size pass): "The offending session is the only place with perfect knowledge of what it wrote; target-side detection (lint) is the backstop, not the primary. (DataWizard, 2026-09)"
- **Step 4 - the landing rule** (DataWizard, 2026-10): "two look-backs found about one open item in three not where the next reader would look."
- **Step 4 - Tool inventory** (rationale; the full case is in Working Principles, "Check the tool inventory before designing a tool"): "the inventory exists so a later instance in any project can ask 'does something like this already exist?' before designing it again."
