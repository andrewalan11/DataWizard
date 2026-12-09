---
title: Vault Config - Template
type: template
created: 2026-12-02
updated: 2026-12-09
status: active
edit_log:
  - '2026-12-01 - created (starter-prompt keys; DataWizard)'
  - 'DW-S564 2026-12-01 - review fixes'
  - '2026-12-02 - added to the Seed (Seed 1.16.0; DataWizard, 2026-12)'
  - '2026-12-09 - no opener: the starter prompt is the task lines alone (Seed 1.16.7; DataWizard, 2026-12)'
---

*Template for your own `Vault Config.md`. Copy this file to your Seed folder (`_DataWizard/Seed/Vault Config.md`, or `_DataWizard/Vault Config.md` in a flat clone), set `title: Vault Config` and `type: project-doc`, then delete this italic paragraph. Your copy holds your own paths and settings: it is git-ignored and never published with the Seed. Fill in only the rows you use; an empty or missing row means "not set", and every skill or script that reads a row says what it does without it. Add other rows when a guide or skill asks for them.*

# Vault Config

User-specific settings for this vault. Claude instances read this file during orientation to find local paths and preferences.

This file is NOT shared - each user keeps their own. It is NOT published to GitHub with the Seed.

## Paths

| Key | Value |
|---|---|
| vault_root | `` (absolute path of the vault, for example `~/Vaults/My Vault`) |
| seed_role | `` (empty for a normal install; `upstream` only on the machine that publishes the Seed - `update_seed.sh` then refuses to sync or install auto-sync there) |
| board_dir | `` (vault-relative folder of the coordination board, if the vault runs one - Conventions Registry 26.0) |
| spelling_list | `` (vault-relative path of the vault-wide spelling list, if any - Conventions Registry 39.0) |
| shared_registers | `` (vault-relative paths, `; `-separated, of the files other projects' sessions may add lines to - Conventions Registry 39.0) |

## User

| Key | Value |
|---|---|
| name | `` |
| email | `` |

## Session prompts

These two keys feed the session-closer's next-session starter prompt (session-closer Step 4.5, `references/close-out-chat.md`). Both start empty.

| Key | Value |
|---|---|
| next_session_opener | `` |
| next_session_opener_drop_clause | `` |

- `next_session_opener` - your usual opening text for a new session. Empty or absent: the starter prompt is the task lines that point to Priority 1, with no opener text.
- `next_session_opener_drop_clause` - an exact piece of the opener text. The closer removes it when the suggested model is the model this clause names (for example, a clause that keeps a model for review "only if necessary" does not fit when that model runs the session). Empty or absent: nothing is removed.
