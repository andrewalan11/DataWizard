
seed: 1.17.1
protocol: 1.8
project_instructions: 4.10

**Canon write gate:** edits to this file come only from a claimed session of the project that owns it. An instance governed by another project's instructions files a proposal at the owning project's intake (or an exchange note in its Session Exchange) instead of editing. Reviewed exceptions are whitelisted in the lint config. (Conventions Registry: "Cross-project canon write gate"; DataWizard, 2026-09)

## NOTICE - Seed git history rewritten again 2026-10-17 (instances: read this)

On 2026-10-17 the Seed repo's git history was rewritten a second time (privacy and security hygiene). Removed from every past commit: a Telegram session file that an auto-sync had committed, a copy of the operator's private `Vault Config.md`, every committed `*.bak` rollback copy, and two `.pyc` files. Replaced in old file versions: private chat identifiers, local home-directory paths and a private event name (placeholders such as `1234567890` and `/Users/USERNAME` now stand in). Computer names in automatic commit messages now read "on Mac". Today's files did not change; every commit kept its author, date and message text.

**Every commit id changed, including the very first one.** What a clone made before 2026-10-17 sees:

- `git pull` stops with `fatal: refusing to merge unrelated histories`. Nothing is merged. Good. A plain `git push` is rejected (non-fast-forward).
- `git status` after a fetch shows `[ahead N, behind M]` with N equal to M, or one less (a clone from before the rewrite's preparatory commit).
- DW Save from before 1.10.1 (most clones) reports `ERROR: could not reach GitHub - check your connection` on every run. The message is misleading - the connection is fine, the pull refused - and nothing is pushed. DW Save 1.10.1 and later instead reports `BLOCKED: secret file(s) would be published` for the old commits. **Do not follow that message's generic fix (`git reset --soft ...`) in this case** - it would re-stage the old example ids.

**Zip installs** (no `_DataWizard/Seed/.git` folder): nothing to do; run `update_seed.sh` as usual.

**Git clones:** follow `Guides/Git Guide/7.0 Safety and Recovery.md`, section "Recovering a Seed Clone (Remote-Agnostic)". Step 4 there names this rewrite's signature and the command for it: Step 0 backup (branch, plus stash if anything is uncommitted), fetch the canonical remote, run `git diff --stat main <canonical>/main` and confirm it lists nothing or only the three placeholder files (`Guides/Telegram Harvesting.md`, `Scripts/datawizard-aliases.sh`, `Scripts/tg_harvest_thread.py`), then `git reset --keep <canonical>/main`, then `git stash pop` if Step 0 stashed. Any other file in that diff is local committed work: branch it first, re-apply it after the reset. Untracked and ignored files (`Vault Config.md`, `Scripts/.env`, session files) are never touched. A propose-then-review rule applies as before: no reset on one Claude instance's say-so (D109).

**Forks:** a fork made before 2026-10-17 still serves the old commits. Delete it and fork again; re-apply any local work as a new branch on the new `main`. Never merge a pull request that lists hundreds of commits or says "unrelated histories" - that is the old history coming back.

Never use `git pull --allow-unrelated-histories` or any merge to recover. (DataWizard, 2026-10)

## What's New in 1.17.1

**Patch release (2026-12-18): DW Save hold switch.** One script change, one doc section, one `.gitignore` line. Shipped in the Seed:

- `Scripts/datawizard-sync.sh`: a file, folder or link named `.dwsave-hold` in a repo's root folder holds that repo. DW Save skips it fully: nothing added, committed, pulled or pushed, and its `.git` folder is not touched. The result line ends with `(held: <repo>)` and the DW Save Status card says `HELD - not saved, not pushed (<first line>)`. A hold is not an error. Only deleting the file releases it; there is no expiry. `--doctor` lists each held repo as `HELD since <date>`, warns when a hold is older than 14 days, points out a near-miss name such as `.dwsave-hold.txt` (which does not hold), and no longer says "press DW Save" for a held repo. The doctor's git reads no longer refresh any index.
- `Scripts/datawizard-sync-setup.md`: new section "Hold a repo" (make the file in Terminal, not TextEdit); Step 5 gains a note: point the hotkey at the Seed copy of the script, and check it with `--doctor`.
- `.gitignore`: ignores `.dwsave-hold*` (renamed copies too).

**Action for other projects:** to use a hold in your own repo, add `.dwsave-hold*` to that repo's `.gitignore`. If your DW Save hotkey or launchd agent runs a `~/Scripts` copy, re-run `--install` so it runs the Seed copy, or the hold does nothing.

**Propagation:** `update_seed.sh`. No Project Instructions change and no re-paste. `protocol` stays 1.8. (DataWizard, 2026-12)

## What's New in 1.17.0

**Minor release (2026-12-16): Signal ingest.** A new opt-in tool copies new messages from the Signal Desktop chats you choose into one markdown file per day in the vault, and a nightly job keeps them current. Mac only. Shipped in the Seed:

- `Scripts/signal_ingest.py` (new): one chat (`--stream`), the nightly pass (`--all`), `--init` for a new stream (written with `enabled: false`), `--check` (health lines with no message text, names or ids), `--make-plist` (launchd label `com.datawizard.signal-ingest`). Message text is escaped before it is written. Disappearing messages are respected by default. Capture folders must be ignored by git.
- `Scripts/signal_adapter.py` (new): reads one chat's new messages past a cursor. It decrypts Signal Desktop's database into a temp folder that is always removed. `--self-test`.
- `Scripts/signal_find_conversations.py` (new): read-only lookup of a chat's id by a loose name; hides one-to-one chat names. `--self-test`.
- `Scripts/test_signal_ingest.py` (new): fixture tests, no real data.
- `Guides/Signal Ingest Setup.md` (new): setup, consent, the night job, troubleshooting, and the Signal Desktop version last tested.
- `GUIDES.md`: the row.

**Needs:** macOS, Signal Desktop linked to your phone, Python 3.9 or newer, `sqlcipher` (Homebrew), the Python package `cryptography`.

**Known gaps:** files and images are not copied (a `[attachment not captured]` line marks them); very long messages may be cut short; no Linux or Windows; Signal can change its database without notice.

**What to do:** nothing breaks and nothing runs until you set it up. Run `update_seed.sh`. To use it, follow `Guides/Signal Ingest Setup.md`. The night job runs the Seed copy of the script, so a later Seed update changes what runs at night.

**Propagation:** opt-in tool. Seed users get it through `update_seed.sh` (or a pull) and find it through the `GUIDES.md` row and this note. Nothing reaches other projects on its own: no Registry rule, no lint check, no Project Instructions change, no re-paste. (DataWizard, 2026-12)

## What's New in 1.16.9

**Patch release (2026-12-12): the tool-behavior pass.** Docs only; no script changes. Shipped in the Seed:

- `Skills/research-tracking/` 1.6.1 (was 1.6.0): `look_write.py add` - `--for` takes the upper-case abbreviation; a `url:` key needs its scheme; `--view-note` is one wikilink; an exact re-run is refused, a changed one writes a second line (check the ledger after a timeout).
- `Skills/harvest-router/` 1.3.3 (was 1.3.2): Long calls - a long transcript can also come back inline in the tool result.
- `Guides/Cowork Build Environment/`: 1.0 a lock-free branch test with `git archive` outside the vault; 4.0 `os.rename` into `mnt/` fails with `EXDEV`; 5.0 a shallow clone for the true licence and date, and Claude API sampling settings that can be refused (vendor docs); 8.1 guarded write-and-run, `device_commit_files` refuses to overwrite a file the chat has not staged, a refused folder request for Dropbox or `~/Documents`; 8.2 resume to save reports, a blocked heredoc report, recount totals, the shared cloud workspace, Read without Grep, a sub-agent that stops when the computer sleeps; 8.3 a renamed connected folder, a session with no shell folder; 9.0 the system Chrome by path, `file://` pages that lose localStorage.
- `Guides/Chrome MCP and Web Tool Behaviors/`: 4.0 artifact links readable only when owned or shared, terms pages refused, a quote that echoes the prompt, YouTube routes; 6.0 `og:image` icons, Reddit media files, the container's egress allowlist; 10.0 more `javascript_tool` blocks, stale element refs; 12.0 the Miro connector on a free account, a long Fathom transcript inline.
- `Guides/Published Artifacts and ArtifactData Behaviors/`: 1.0 a base64 picture in a page others wrote to; 2.0 the narrow pane, the Whiteboard type in the artifact database.
- `Guides/Cowork Scheduled Tasks.md`: which model a task runs on (open), a folder grant in an unattended auto-approve run, deleting a task deletes its sessions (reported, not tested).
- Also: `Editing the Claude Desktop Config.md` (computer use permissions), `Script Portability.md` (bash 3.2 `case` inside `$( )`; paste blocks run first in zsh), MCP Reliability 10.0 (a parallel close can write into a tree mid-scan).

**Propagation:** `update_seed.sh`, only if your Seed is not the shared vault Seed. No Project Instructions change and no re-paste. `protocol` stays 1.8. (2026-12)

## What's New in 1.16.8

**Patch release (2026-12-10): closer wording fixes.** Docs only; no script changes. Shipped in the Seed (`Skills/session-closer/` 4.14.3):

- **Priority 1 by meaning.** Priority 1 is the first thing to pick up in What's next, whatever words the entry uses for it; What's next has no Priority 1 only when it names nothing to pick up (`references/close-out-chat.md`).
- **Sub-agent section, third case.** When another live session holds Priority 1, the sub-agent's relay section holds the recap, the model line and the thread name box (`references/close-out-chat.md`).
- **Unattended close.** Step 5 skips the thread name box at an unattended close (`SKILL.md`). The catalog row in `SKILLS.md` reads more clearly.

**Propagation:** `update_seed.sh`, only if your Seed is not the shared vault Seed. No Project Instructions change and no re-paste. `protocol` stays 1.8. (DataWizard, 2026-12)

## What's New in 1.16.7

**Patch release (2026-12-09): the close-out block reaches the operator.** Docs only; no script changes. Many closes ended without the starter prompt for the next session: the reference that builds it was often not read, a close run by a sub-agent read itself as unattended, and a lead that used a sub-agent did not pass the block on. Shipped in the Seed (`Skills/session-closer/` 4.14.2):

- **Decided before the trace line.** `SKILL.md` reads `references/close-out-chat.md` at every close, before the closer trace line. The trace line records the decision: `starter prompt: yes`, or `no` with one of three fixed reasons. One test: What's next has a Priority 1. A yes with no box in chat is a failed close.
- **A close run by a sub-agent is attended.** Unattended means a scheduled task, or a run that no operator started in chat and no operator will read. In doubt, the close is attended. The sub-agent ends its report with a section headed `For the operator - give word for word`, at every attended close; the lead gives it to the operator word for word (`references/close-out-chat.md`; `Guides/Cowork Build Environment/8.2 Device Bridge - Sub-agents and Orchestration.md`).
- **No opener key: the task lines alone.** With no `next_session_opener` set in Vault Config, the starter prompt is the task lines that point to Priority 1 (was: no prompt) (`references/close-out-chat.md`; `Templates/Vault Config - Template.md`).

**Action for other projects:** a project's own close agent brief gains the relay line: the lead gives the sub-agent's `For the operator - give word for word` section to the operator word for word, boxes as boxes, as the last thing in its message.

**Propagation:** `update_seed.sh`. No Project Instructions change and no re-paste. `protocol` stays 1.8. (DataWizard, 2026-12)

## What's New in 1.16.6

**Patch release (2026-12-07): never copy a board file.** Docs only; no script changes. One rule said where a copy of a board file goes. The board header says never copy one. Now the rule, the header and the template agree. Shipped in the Seed:

- `Protocols/Conventions Registry/10.0 Archiving.md`: the "Board copies" case becomes "Board files": never copy a shared coordination board file before you edit it; the board table and its nightly snapshot are the rollback.
- `Protocols/Conventions Registry/26.0 Coordination board.md`: one sentence in "Who writes the table" names the rollback.
- `Templates/Coordination Board - Template.md`: the header gains the "Do not copy" line that the render writes.

**Action for other projects:** a project skill that asks for a rollback copy before an edit leaves the board files and inboxes out. Copies that already exist are kept. They move to an archive mirror only in a tidy the operator rules (Archiving, 10.0).

**Propagation:** `update_seed.sh`. No Project Instructions change and no re-paste. `protocol` stays 1.8. (DataWizard, 2026-12)

## What's New in 1.16.5

**Patch release (2026-12-07): session-closer 4.14.1, a board sentence and four tool-behavior lines.** Docs only; no script changes. Shipped in the Seed:

- `Skills/session-closer/` 4.14.1 (was 4.14.0): at a full close of a project with two or more operators, the flag expiry pass always runs and writes one result line that starts with `flag expiry:`; the operator chooses refresh or expire for each flag past its date, and no flag changes when nobody can choose; a rule can turn off only the team flag prompt (and with it the automatic flag). Four wording fixes.
- `Protocols/Conventions Registry/26.0 Coordination board.md`: change a board field by its key, never by a text replace of its old value.
- Guides: two sub-agent lines in `Cowork Build Environment/8.2`, one scheduled-task line in `Cowork Scheduled Tasks.md`, one Python line in `Cowork Build Environment/3.0`.

**Propagation:** `update_seed.sh`. No Project Instructions change and no re-paste. `protocol` stays 1.8. (DataWizard, 2026-12)

## What's New in 1.16.4

**Patch release (2026-12-04): session-closer 4.14.0 - a moves-only size pass, a Step 0 branch table and a closer trace line.** Docs only; no script changes. Shipped in the Seed:

- `Skills/session-closer/` 4.14.0 (was 4.13.1): 16 rows moved word for word into reference files, including the new `references/harvest-close.md`. 9 rationale stories moved to `references/changelog.md`. 8 pointer lines stand where moved text was. Step 0 gains a branch table. A closer trace line is written last, on both tiers; `references/output-format.md` carries a trace placeholder.

**Propagation:** `update_seed.sh`. No Project Instructions change and no re-paste. `protocol` stays 1.8. (DataWizard, 2026-12)

## What's New in 1.16.3

**Patch release (2026-12-03): session-closer 4.13.1 - five should-fixes from the watched 4.13.0 close and three review fixes; one YAML Schema sentence.** Docs only; no script changes. Shipped in the Seed:

- `Skills/session-closer/` 4.13.1 (was 4.13.0): while a Seed release is staged (pinned hashes) or Seed writes are on hold, Step 3.5 records a tool behavior as a Backlog item to plant once the release lands, and `references/review-reports-and-plants.md` carries the same exception; Step 3 sub-step 2 and `references/stub-and-collision.md` name `mv` in the device shell beside `move_note` for the stub rename; Step 3.9 asks for a one-line orphan-sweep result in the entry; Step 3.8 item 3 keeps one hand-edit clause (single-quote, double any apostrophe) and points to YAML Schema 4.0; the team flag prompt (`references/multi-operator-flags.md`, two or more operators only) asks in chat by default, the picker only when the operator asks; the Step 2.5 edit_log example uses single quotes. `references/changelog.md` holds the story.
- `Protocols/YAML Schema/4.0`: the edit_log quoting sentence - hand-written entries single-quoted; `stamp_editlog.py` quotes only when YAML needs it.

**Propagation:** `update_seed.sh`. No Project Instructions change and no re-paste. `protocol` stays 1.8. (DataWizard, 2026-12)

## What's New in 1.16.2

**Patch release (2026-12-03): the tool-behavior pass, the Fireflies read, three published-page behaviors, and two YAML Schema lines.** Docs only; no script changes. Shipped in the Seed:

- `Guides/Chrome MCP and Web Tool Behaviors/2.0`: new rung 19 - a Fireflies shared transcript, read from the page the operator opened signed in.
- `Guides/Chrome MCP and Web Tool Behaviors/4.0`: WebFetch refuses Fireflies pages; the read is in rung 19.
- `Guides/Harvest Workflow Guide.md`: check 4 gains the Fireflies line (signed out, the shared page holds only the start of the call).
- `Guides/Published Artifacts and ArtifactData Behaviors/1.0`: a `publish_files` republish on the same slug keeps the declared capabilities.
- `Guides/Published Artifacts and ArtifactData Behaviors/2.0`: write nothing to the store before the first server snapshot; the artifact frame refuses `<a download>` and script downloads.
- `Guides/Cowork Build Environment/5.0`: the cloud agent proxy masks 64-character hex strings (sha256) in fetched bodies.
- `Guides/Cowork Build Environment/8.1`: more tools that delete as a side effect (pip, `venv --clear`, tar symlinks); the device shell's own `TMPDIR` is on the session disk.
- `Guides/Cowork Build Environment/8.2`: one scratch subfolder per parallel sub-agent; a tool that asks for approval on each call fails inside a sub-agent; verify a sub-agent's file by listing it from the shell.
- `Guides/Cowork Build Environment/8.3`: the harness can say the bridge tools are gone while a loaded tool still runs; a copy of a repository with `.git` can drop the bridge.
- `Guides/Cowork Build Environment/9.0`: a test that compares exact layout with a recording is tied to the recording machine.
- `Guides/Cowork Build Environment/11.0`: a private repository attach passed after an explicit yes; a push against the operator's chosen option is refused; a git bundle fallback; `gh pr create` and the REST form; a git worktree for a second builder.
- `Guides/Git Guide/2.0`: a working folder that holds private data - copy the code into a new repository.
- `Guides/Git Guide/10.0`: before the first commit of code that handled private data - read README and CHANGELOG in full; prove the privacy check with planted leaks.
- `Guides/MCP Reliability and Write Verification/9.0`: repair of a broken frontmatter block has the same shape as a backfill.
- `Guides/MCP Reliability and Write Verification/12.0`: `search_notes` with a wrong-case path prefix returns nothing and no error.
- `Protocols/Conventions Registry/28.0`: harvest point ids - scan every transcript's `point_id_prefix` in the vault before you take a date letter.
- `Protocols/YAML Schema/4.0`: `ai-generated` on AI-written tool evaluation notes and entity cores (not person cores; new notes only); write an apostrophe twice in a quoted edit_log entry.

**Propagation:** `update_seed.sh`. No Project Instructions change and no re-paste. `protocol` stays 1.8: the new lines add rules for new notes and new work, and nothing that exists has to change. (DataWizard, 2026-12)

## What's New in 1.16.1

**Patch release (2026-12-02): ruled tool-behavior plants and Registry texts, and a size rotation.** Docs only; no script changes. Shipped in the Seed:

- `Guides/Chrome MCP and Web Tool Behaviors/12.0`: Supabase connector - `execute_sql` asks the operator before a destructive statement, even in a rolled-back transaction; a large `execute_sql` result is saved to a file; leaked-password protection is Pro-plan only.
- `Guides/Chrome MCP and Web Tool Behaviors/10.0`: a transient "Cannot access a chrome-extension:// URL of different extension" error; retry once.
- `Guides/Published Artifacts and ArtifactData Behaviors/2.0`: `publish_files` stores the file as given; `publish_version` adds a wrapper.
- `Guides/Cowork Build Environment/8.2`: a resumed sub-agent's token count is cumulative (seen twice); a percentage usage meter cannot isolate one run.
- `Guides/Harvest Workflow Guide.md`: new check "4. Check the recording is whole (meeting recorders)" - Fathom stops when its recorder leaves; speaker labels also drift when someone rejoins from another device (Fireflies).
- `Protocols/Conventions Registry/7.0`: How to split safely - run each reader of the file in step 1 and again after the shell is written (step 6); a shell in `_Companions/` keeps its sections in `_Companions/`.
- `Protocols/Conventions Registry/10.0`: one block for pre-edit, rollback and archive copies - new copies end in `.bak` and go to the archive mirror (D195 clause 8); named cases for the companion layer, pre-split copies, board copies and scripts.
- `Protocols/Conventions Registry/28.0`: harvest thread, position and confirm ids (pilot rows; old ids keep their numbers and gain a call prefix; retired ids are never reused); ids stay out of the reading text of new harvest notes.
- `Protocols/Conventions Registry/33.0`: Bulk vault edits - renames that must keep links use a link-repairing tool, or `obsidian:move_note` plus a link-repair pass.
- `VERSION.md` rotated: What's New 1.14.5 to 1.15.4 moved word for word to a new closed part, `VERSION History - 1.14.5 to 1.15.4.md`. Nothing deleted. `VERSION History.md` and `README.md` name the new part.

**Propagation:** `update_seed.sh`. No Project Instructions change and no re-paste. (DataWizard, 2026-12)

## What's New in 1.16.0

**Minor release (2026-12-02): session-closer 4.13.0 and own-file writes.** A close now writes the session's own files, ends with a starter prompt for the next session, and records the close time. Projects with two or more operators no longer get shared files stamped at close. Shipped in the Seed:

- `Skills/session-closer/` 4.13.0 (was 4.11.7): ends with a starter prompt for the next session (Step 4.5, `references/close-out-chat.md`, keys in `Vault Config.md` "Session prompts"); writes `closed: 2026-12-02THH:MMZ` (UTC, to the minute, unquoted) on the entry; keeps the claimed session number; adds one edit_log line at close and trims none; with two or more operators, no `updated:` or edit_log stamps on shared files at close (Registry 40.0). SKILL.md is sectioned: eight new `references/` files (active-threads-ledger, board-at-close, close-out-chat, common-mistakes, infrastructure-at-close, metadata-and-links, review-reports-and-plants, stub-and-collision). Story sentences moved word for word to `references/changelog.md`.
- `Protocols/Conventions Registry/40.0 Own-file writes.md` (new): at orientation and close a session writes its own files; the shared files a close still writes are named in the closer; static or legacy 0.2 page; the `closed:` field; union merge pointer. `Conventions Registry.md` embeds it. Pointer edits in 2.0 (0.2 row), 7.0 (growth bullet), 13.0 (one file per decision with two or more operators), 29.0 (shared counters) and 39.0 (register lines are operator-directed writes).
- `Protocols/YAML Schema/1.0 YAML Schema - Core Fields.md`: `closed:`, `section` and `log_view: folder` fields; the `updated:` exception for shared multi-writer files. `4.0 YAML Schema - Dates, Provenance and AI Content.md`: date exception for `closed:`; new heading "Shared Multi-Writer Files (Two or More Operators)".
- `Templates/Session Log Page - Template.md` (new, a static 0.2 page; nothing changes for a project until its 0.2 page carries `log_view: folder`) and `Templates/Vault Config - Template.md` (new, the starter-prompt keys and common Paths rows).
- `Guides/Git Guide/9.0 Troubleshooting.md`: new section "Union Merge for Add-Only Files (`merge=union`)" - safe only for add-only, unstamped files. Smaller wording edits in `Harvest Workflow Guide.md`, `Team Attention Rollout.md`, and MCP Reliability 8.0 and 10.0 (session details go to the session entry; shell patches are for legacy shells only).
- Skills: document-harvest v0.5.5, transcript-harvest v0.10.2 (harvest details go to the session entry, not `0.2 Session Log.md`); meta-learning-scan v1.4.5, content-interests-review v1.4.3 (read the session log folder); project-health-audit v2.1.4 (no stamp findings on shared files with two or more operators; a static 0.2 page is not a shell).
- `SKILLS.md`: the six rows. `README.md`: the Templates line.

**Not in this release:** Project Instructions 5.0 (the PI stays 4.10); the YAML Schema 4.0 sentence on doubled apostrophes in quoted edit_log lines (moved to 2.0.1); the edit_log trim-to-archive rule (2.0.1); rollback copies to an archive mirror; lint changes for the 0.2 shell.

**What to do:** nothing breaks. Run `update_seed.sh`. Optional: copy `Templates/Vault Config - Template.md`'s "Session prompts" section into your own `Vault Config.md` to fill the starter prompt.

**Heads-up for projects with two or more operators:** from your next close on 4.13.0, the closer stops stamping shared files (the 0.2 shell, 0.5 action items and other shared multi-writer files). The close adds only its own embed and runs no orphan sweep. This is not yet run in a project with two or more operators; watch the first close and check the entry.

**Propagation:** `update_seed.sh`. No Project Instructions change and no re-paste. (DataWizard, 2026-12)

## What's New in 1.15.8

**Patch release (2026-11-27): finishing a merge commit from the device shell.** Guide wording only; no script or skill changes.

- `Guides/Git Guide/9.0 Troubleshooting.md`, section "Agent-Left HEAD.lock and maintenance.lock": new paragraph. Request the delete grant before `git commit`; the device shell has no git identity (pass `-c user.name` and `-c user.email` from the last local commit, no config change); the device shell cannot push (no GitHub sign-in), so the operator pushes from the Mac Terminal and checks with `git status -sb`. The narrow exception for git through the device shell does not change.

**What to do:** nothing breaks. Run `update_seed.sh`.

**Propagation:** `update_seed.sh`. No Project Instructions change and no re-paste. (DataWizard, 2026-11)

## What's New in 1.15.7

**Patch release (2026-11-26): browser tests in the cloud workspace first, no tool kit copied into each chat's home, and a disk check at orientation.** Guide wording only; no script or skill changes.

- `Guides/Cowork Build Environment/8.1 Device Bridge - Staging, Commits and Transport.md`, the session-disk bullet: a new session disk filled by space in one day, because a browser-test kit (about 1.2 GB) was copied into the home of each chat that ran browser tests. New rules: never copy a tool kit into each chat's home; use one copy in place by full path (tested recipe). Where the one copy lives: first a connected folder on the operator's computer, run in place (uses no session disk; running a kit from the mount is not tested yet), then `/tmp` (on the VM's root disk, about 3 GB free), never a chat's home; another chat's home is not reliably readable. Measure a home with `du -x` or `df` (plain `du` follows the mounts). Before an install or copy above 100 MB in the device shell, run `df -h /sessions` and stop if less than 3 GB is free; a sub-agent does not install or copy tool setups. Whether a chat open before a disk swap keeps a device shell is now marked not constant, with both sightings.
- `Guides/Cowork Build Environment/9.0 Verification Discipline for Builds.md`: new bullet - run browser tests in the cloud workspace first, where Playwright and Chromium are preinstalled, so they use no session disk. Use the device shell only when a test needs WebKit or Firefox, and then one shared kit in place.
- `Guides/Cowork Build Environment/8.0 Device Bridge.md`: the session-disk bullet points to 8.1 for the one-day fill; the no-shell bullet says a pre-swap chat may keep or lose its shell (not constant).
- `Guides/Cowork Build Environment/8.2 Device Bridge - Sub-agents and Orchestration.md`: the device-shell worker bullet points to the 8.1 rule, and says a sub-agent runs as the lead's own device-shell user, with the same home, mounts and `/tmp` (seen once), so its files count against the same disk. The shared folder view is not constant (one sub-agent once lacked the vault folder), so a sub-agent runs `ls "$HOME/mnt/"` first.
- `Guides/Cowork Build Environment/9.0 Verification Discipline for Builds.md` also: the device VM has no browser either (python3, node, npm and pip3 only).
- `Guides/Orientation Flag Sweep - Query Spec.md`, sub-check (b): new line "Device disk (one line, same check)". With a device shell, run `df -h /sessions; df -i /sessions` once at orientation; tell the operator at 70%, say the swap must be planned at 80%, and flag a fast fill when a disk under about two weeks old is above 50%. Reported in the orientation message; the trace format does not change, and the Project Instructions do not change.

**What to do:** nothing breaks. Run `update_seed.sh`. If a project has a test setup script that copies a browser kit into each chat's home, change it to run Chromium tests in the cloud workspace, and to use one shared kit in place when a test truly needs WebKit or Firefox.

**Propagation:** `update_seed.sh`. No Project Instructions change and no re-paste. (DataWizard, 2026-11)

## What's New in 1.15.6

**Patch release (2026-11-22): harvest point ids when several projects harvest one call.** Registry and YAML Schema wording only; no script changes.

- `Protocols/Conventions Registry/28.0 ID families.md`: the Harvest point ids row. One call has one id space, kept on the transcript. Whoever files the transcript writes `point_id_prefix:`. Each project that harvests the call claims its own number block there, in the new list field `point_id_blocks:` (one line per block, with `project` and `range`; blocks are 001-999, then 1000-1999, and so on). A claim is checked by a re-read; on a clash, the later line moves to the next free block. A retired id stays in its harvest note as a line marked retired. A planted passage cites its point with a normal block citation. The row is still a pilot.
- `Protocols/Conventions Registry/11.0 Citation format.md`: new paragraph "Harvest point ids" - a harvest point id is a valid block anchor, a planting link is a normal citation, and a passage gets its own `^bN` only when something cites it.
- `Protocols/YAML Schema/2.0 YAML Schema - Harvest and Federation.md`: new section "Harvest point ids (pilot)" - the form of the two transcript fields `point_id_prefix:` and `point_id_blocks:`; the rules stay in Registry 28.0.

**What to do:** nothing breaks. Run `update_seed.sh`. Projects that do not harvest calls need no change. A project that already mints point ids on a call adds `point_id_prefix:` and its block line to the transcript before its next id.

**Propagation:** `update_seed.sh`. No Project Instructions change and no re-paste. (DataWizard, 2026-11)

## What's New in 1.15.5

**Patch release (2026-11-22): seven tool behaviors planted in the guides, and optional status words for decision-log entries.** Guide, Registry and skill wording only; no script changes.

- `Guides/Chrome MCP and Web Tool Behaviors/4.0 web_fetch Behaviors.md`: parallel WebFetch calls to one site are rate limited - groups of at most 4, no two links of one site; YouTube video pages mostly fail.
- `Guides/Chrome MCP and Web Tool Behaviors/6.0 Scripted Downloads from the Shells (Container and Device).md`: a `device_bash` curl loop over many links can be denied by the auto-mode classifier; use WebFetch in small groups or the operator's Terminal.
- `Guides/Cowork Build Environment/8.2 Device Bridge - Sub-agents and Orchestration.md`: a sub-agent has a large fixed token cost; size link-reading batches at 30 or more.
- `Guides/Git Guide/5.5 DW Save.md`: `launchctl unload` without `-w` lasts until logout (RunAtLoad syncs at the next login), `launchctl load` starts one sync; the hotkey is an Obsidian Shell Commands binding (works with the job unloaded, not with Obsidian closed).
- `Protocols/Conventions Registry/13.0 Decision-log conventions.md`: optional decision status - `Status: Binding` or `Status: Working approach - test and revise` with `Revisit when:`, a `Guardrail (binding):` line, and four guards. Entries without a Status line are unchanged.
- `Skills/session-closer/SKILL.md` (v4.11.7): Step 2 asks whether a proposed Decision Log entry is Binding or Working approach.

**What to do:** nothing breaks. Run `update_seed.sh`. Existing decision logs need no edits; use the status words on new entries if you want them.

**Propagation:** `update_seed.sh`. The session-closer change is in the skill file, so it takes effect at the next close. No Project Instructions change and no re-paste. (DataWizard, 2026-11)

## Older releases

The What's New entries for 1.14.5 to 1.15.4 are in `VERSION History - 1.14.5 to 1.15.4.md`, 1.14.0 to 1.14.4 are in `VERSION History - 1.14.0 to 1.14.4.md`, 1.11.16 to 1.13.5 are in `VERSION History - 1.11.16 to 1.13.5.md`, 1.11.4 to 1.11.15 are in `VERSION History.md`, 1.10.0 to 1.11.3 are in `VERSION History - 1.10.0 to 1.11.3.md`, and 1.0.0 to 1.9.5 are in `VERSION History - 1.0.0 to 1.9.5.md` (moved there word for word, 2026-10 and 2026-11). Expired notices (the 2026-06-10 git history rewrite) are in `VERSION History.md`, section "Retired notices".

## Versioning

Seed uses major.minor.patch:
- **Major** (1.x to 2.0): Breaking changes. Project Instructions
  must be re-pasted, folder structure changed, or protocol rewritten.
- **Minor** (1.0 to 1.1): Meaningful additions. New skills, agents,
  taxonomy changes, significant protocol updates. Worth knowing about.
- **Patch** (1.0.0 to 1.0.1): Bug fixes, typos, small refinements.
  Not worth interrupting you for.

How instances handle version mismatches:
- Major mismatch: always prompt, recommend updating before continuing
- Minor mismatch: prompt with What's New summary, user decides
- Patch mismatch: don't prompt, just continue
- Project Instructions mismatch: always prompt (separate from Seed)

## If your Seed version doesn't match

Seed version mismatches are not checked during orientation.
The Seed is updated separately via update_seed.sh or git
sync. If a user suspects their Seed is out of date, tell
them to run:
  bash _DataWizard/Seed/update_seed.sh

If this is a fresh install and update_seed.sh doesn't exist
yet, give them the install command:
  cd ~/path/to/vault && \
  curl -sL https://github.com/andrewalan11/DataWizard/archive/refs/heads/main.zip -o /tmp/dw-seed.zip && \
  unzip -qo /tmp/dw-seed.zip -d /tmp/dw-seed && \
  mkdir -p _DataWizard/Seed && \
  cp -R /tmp/dw-seed/DataWizard-main/. _DataWizard/Seed/ && \
  rm -rf /tmp/dw-seed /tmp/dw-seed.zip && \
  echo "DataWizard Seed installed to _DataWizard/Seed/"

## If your Project Instructions version doesn't match

Compare two values:
- **Local PI version**: the project_instructions field in your
  local _DataWizard/Seed/VERSION.md (this file)
- **Running PI version**: the version in the header of your
  pasted Project Instructions (e.g., "v4.0" or "v4.0-local";
  ignore the "-local" suffix)

Compare the numbers part by part, not as decimals: 4.10 is
newer than 4.9.

Handle each case:

**Local > running (Seed has a newer PI):** Tell the user:
  "Your Project Instructions are v[running] but your Seed has
  v[local]. Copy the updated PI from
  _DataWizard/Seed/DataWizard Project Instructions.md
  into Settings - Project Instructions."
Remind them to keep their Home folder line.

**Running > local (user is ahead of Seed):** The user has
pasted a newer PI version that hasn't been pushed to the
Seed yet. This is normal. Continue with current instructions.

**Running matches but local VERSION.md is stale:** If the
local VERSION.md project_instructions field doesn't match
the running PI version but the running PI is clearly newer,
update VERSION.md silently using patch_note to keep it in
sync. This prevents future instances from seeing a false
mismatch.

**All match:** No action needed.
