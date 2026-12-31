
seed: 2.0.0
protocol: 1.8
project_instructions: 5.0

**Canon write gate:** edits to this file come only from a claimed session of the project that owns it. An instance governed by another project's instructions files a proposal at the owning project's intake (or an exchange note in its Session Exchange) instead of editing. Reviewed exceptions are whitelisted in the lint config. (Conventions Registry: "Cross-project canon write gate"; DataWizard, 2026-09)

## NOTICE - The Seed restarted with a new history at 2.0.0 (instances: read this)

On 2026-12-31 the public Seed repo started again with one new commit. That commit is Seed 2.0.0. The old git history and the old pull requests are no longer public. They are kept in a private archive. Every file you need to use the Seed is in the new commit. Old release notes and a few retired files are not.

Why: old versions of some files held private data. A new history removes them from the public repo for good.

**Zip installs** (no `.git` folder in your Seed folder): nothing special to do. Run `update_seed.sh` (Mac, Linux) or `update_seed.ps1` (Windows) as usual. Seed 2.0.0 comes with Project Instructions 5.0, so paste the instructions again (see "If your Project Instructions version doesn't match" below).

**Git clones made before 2026-12-31:** the new history shares no commit with your clone. You see one or more of these:

- `git pull` stops with `fatal: refusing to merge unrelated histories`.
- DW Save reports `ERROR: could not reach GitHub`. The message is misleading. The connection is fine, and nothing is pushed.
- `update_seed.sh` says `SKIPPED: this Seed clone holds the old Seed history` (2.0.0 script) or `SKIPPED: ... local commit(s) ahead of origin/main` (older script).
- `git status` after a fetch shows `[ahead N, behind M]`, with N in the hundreds and M small.

Do not merge. Do not use `--allow-unrelated-histories`. Do not push. A push would put the old history back in public. The older script's message says "Push or reconcile"; ignore it here.

**The simple path (works for every old clone).** Quit Obsidian. Move the old Seed folder out of the vault and keep it. Install a fresh Seed in its place. Copy back your own files by hand. In Terminal, with your vault path in place of `<vault>`:

```bash
mv "<vault>/_DataWizard/Seed" ~/Seed-old-$(date +%Y%m%d)
```

Then install again with the zip command in the README, Step 4. That is the normal path for everyone. Only if you want to follow the Seed with git, make a fresh clone in place of the zip install:

```bash
git clone https://github.com/andrewalan11/DataWizard.git "<vault>/_DataWizard/Seed"
```

Then copy back `Vault Config.md` and `.env` if you have them, and any Seed file you changed yourself. Keep the old folder until you are sure nothing is missing. Then open Obsidian again.

Two cases need one more step. If you use DW Save and installed from the zip, open `~/.datawizard-sync.conf` and delete the line that names the old Seed folder, before the next save. The new folder is not a git repo of its own, and DW Save must not run there. If your Seed folder is `_DataWizard/` itself (a flat clone), put `_DataWizard` in place of `_DataWizard/Seed` in the `mv` command above. The install then makes a new `_DataWizard/Seed`. `Vault Config.md` and `.env` go into `_DataWizard/Seed/`. Your own notes and logs go back into `_DataWizard/`. If you use auto-sync, install it again from the new folder.

**Keep your clone instead.** If you have local commits, or you want to keep the clone, follow `Guides/Git Guide/7.0 Safety and Recovery.md`, section "Recovering a Seed Clone (Remote-Agnostic)", Step 4, the bullet "The 2.0.0 fresh start". It needs no commit id. It uses the record your own clone keeps of the old history. If that record is gone, the guide sends you back to the simple path.

**Forks:** a fork made before 2026-12-31 still holds the old history. Delete it and fork again. Work in the old fork cannot be rebased onto the new `main`, because they share no commit. Carry it over as a patch. Never merge a pull request that says "unrelated histories" or lists hundreds of commits.

**Help:** ask your AI assistant to read this NOTICE and Git Guide 7.0 with you before you run anything. Or open an issue at https://github.com/andrewalan11/DataWizard/issues. Issues are public, so leave out vault names, people's names and home folder paths. (2026-12)

## What's New in 2.0.0

**Major release (2026-12-31): a new public history, Project Instructions 5.0, and a license.** If your Seed is a git clone, read the NOTICE above first.

- **New git history.** The public repo starts again with one commit. Zip installs update as usual. A git clone made before this release needs a one-time recovery: the NOTICE above, and `Guides/Git Guide/7.0 Safety and Recovery.md`, Step 4.
- **Project Instructions 5.0.** One bump for the fixes that waited: a session writes its own files (Rule 11); the orientation sweep has five checks (flags you set, a board folder that cannot be read, the Waiting-on checklist); a thread name at orientation; the Claude Code appendix; a corrected Cowork line (overwrite works on the vault mount, only delete is refused). Detail: `Project Instructions - Changelog.md`. Companion text: `Guides/Orientation Flag Sweep - Query Spec.md`, Working Principles 11, Multi-Instance Coordination Patterns.
- **A license.** PolyForm Shield 1.0.0: see `LICENSE` and the README, "License". A copy made before 2.0.0 keeps the terms it came with.
- **Plain public text.** Examples use placeholders in place of real project and people names. Source stamps keep the date only. The public files carry no `operator`, `edit_log` or `origin` lines, except sample lines in the four templates. Release notes from before 2.0.0 are not part of the public Seed.
- **`edit_log` is never trimmed.** `Protocols/YAML Schema/4.0`: add the new line at the tail and keep every older line. A list that grows too long moves its oldest lines, word for word, to an archive that stays with the file. The old window of five is gone. The session-closer and `stamp_editlog.py` already work this way.
- **Telegram harvest files live outside the Seed.** `Scripts/tg_harvester.py` and `Scripts/tg_harvest_thread.py` read the credentials file and the session file from the folder in `DW_TG_DIR` (default `~/.config/datawizard/telegram/`). If an old `.env` or session file sits beside the script, it stops with one line that says so. It does not look for an old `Scripts/output/` folder: move that yourself.
- **Recovery and safety text.** Git Guide 7.0: the 2.0.0 bullet, and four short rules for a repo that may hold private data (ignore a new data folder before its first write; push the commit you scanned; a hit that lives only in old commits; already public: accept or stop).
- **Repairs.** Skill links that pointed at a vault-root path. Template files no longer carry the Seed's own change history. The worked example in `Guides/Agent Tool Contract Checklist.md` follows items 3 and 13. The board template and Conventions Registry 26.0 say that the board script and its snapshot are not part of the Seed.
- **`update_seed.sh` and old clones.** A git clone from before 2.0.0 gets a clear message with the steps. The script changes none of its files. It also reads the public repo correctly on a clone with an unusual fetch setting, and it no longer tells anyone to push.
- **DW Save.** The secret-file guard also blocks `task-manager-config.md`. An optional line `publish_cmd:` in `~/.datawizard-sync.conf` runs a publish script after the save; without the line nothing changes.

**What to do:**

1. Zip installs: run `update_seed.sh` (Mac, Linux) or `update_seed.ps1` (Windows, not tested yet).
2. Git clones: follow the NOTICE once, before your next save.
3. Everyone: paste the Project Instructions again (see "If your Project Instructions version doesn't match" below).
4. Telegram harvest users: before the next harvest, make the private folder (`mkdir -p ~/.config/datawizard/telegram && chmod 700 ~/.config/datawizard/telegram`) and move `.env`, the session files and the `output/` folder from `Scripts/` into it. Or set `DW_TG_DIR` to another private folder.

**Propagation:** `update_seed.sh` for the files; a re-paste for the Project Instructions; the NOTICE for git clones. (2026-12)

## Older releases

Release notes from before 2.0.0 are not part of the public Seed.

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
