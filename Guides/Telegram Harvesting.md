---
title: Telegram Harvesting
type: guide
created: '2026-05-31'
updated: 2026-12-27
status: active
tags:
  - protocol
  - harvesting
  - DataWizard
  - telegram
---

# Telegram Harvesting

Pull messages and links from any Telegram group or channel you belong to. Uses the Telegram API via the `tg_harvester.py` script in `Seed/Scripts/`.

## Prerequisites

- Python 3.8+
- A Telegram account
- `pip install telethon`

## One-Time Setup - API Credentials

You need a Telegram API app (free, takes 30 seconds):

1. Go to https://my.telegram.org and log in with your phone number
2. Click "API development tools"
3. Fill in the form (title and short name are just labels for your reference -- use anything)
4. Select "Desktop" as the platform
5. Click "Create application"
6. Note your **api_id** (a number) and **api_hash** (a hex string)

Create a private folder outside the vault (`mkdir -p ~/.config/datawizard/telegram && chmod 700 ~/.config/datawizard/telegram`) and put a `.env` file in it. To use another folder, set `DW_TG_DIR` to its full path. The `.env` file holds:

```
TG_API_ID=12345678
TG_API_HASH=abcdef1234567890abcdef1234567890
```

Alternatively, set `TG_API_ID` and `TG_API_HASH` as environment variables.

**Security notes:**
- These are app-level credentials, not your account password. They identify your app to Telegram's API.
- User authentication (phone + one-time code) happens on first run and is cached in a `.session` file.
- Do not commit `.env` or `.session` files to git. They live in the private folder, not beside the script. If an old `.env` or session file still sits in `Scripts/`, the scripts stop and name the file to move. They do not check for an old `Scripts/output/` folder. It holds other people's messages: move it to the private folder too. (The Seed's `.gitignore` still excludes `Scripts/.env`, `Scripts/*.session`, and `Scripts/output/`.)
- Keep any note recording these credentials OUT of git-tracked vault folders. Use a gitignored private folder (e.g. a vault-root `_Private/`) or a password manager.

## Cowork note - run from a local folder, not the vault mount

Under Cowork's device shell, running the harvester from the mounted vault fails with `sqlite3.OperationalError: disk I/O error` - Telethon's `.session` file is SQLite, and SQLite locking does not work on the mount. Put `.env` and the `.session` file in a folder under `$HOME` (outside `mnt/`), set `DW_TG_DIR` to that folder, run the script, then copy what you need from its `output/` folder into the vault. `pip3 install --user telethon` works in the device shell when egress allows PyPI. (2026-09)

## First Run - Authentication

The first time you run the script, Telethon will prompt for:
1. Your phone number (international format, e.g. +15551234567)
2. A confirmation code sent via Telegram (not SMS)

After this, a session file is created in the private folder. Subsequent runs authenticate automatically.

Run the first login without a pipe. `tg_harvester.py --list | grep ...` hides Telethon's phone prompt, so the command looks stuck while it waits for input. Log in once with the plain command, then pipe later runs. (2026-10)

## Usage

Run from the directory containing the script, or use the full path.

**List all your groups and channels:**
```bash
python tg_harvester.py --list
```

**Harvest a group by name (substring match):**
```bash
python tg_harvester.py "ARK"
```
If multiple groups match, you'll be prompted to pick one (by number or group ID).

**Harvest by group ID (no ambiguity):**
```bash
python tg_harvester.py -id 1234567890
```

**Limit to the most recent N messages:**
```bash
python tg_harvester.py "ARK" --limit 100
```

**Extract only URLs (skip the full message dump):**
```bash
python tg_harvester.py "ARK" --links-only
```

**Interactive mode (lists all groups, you pick):**
```bash
python tg_harvester.py
```

## Output

All output goes to the `output/` folder inside the private folder. It holds other people's messages: copy only what you need into the vault. `tg_harvest_thread.py` takes another folder with `--out`.

### group_name_messages.json

Full message dump. Each message includes:
- `id` -- Telegram message ID
- `date` -- ISO timestamp
- `sender_id`, `sender_name` -- who sent it
- `text` -- message content
- `urls` -- list of URLs extracted from the message
- `reply_to` -- message ID this replies to (if any)
- `forwards`, `views` -- engagement metrics (channels only)

Skipped when using `--links-only`.

### group_name_links.txt

Deduplicated list of all URLs found, sorted alphabetically, one per line. Useful for quick scanning or feeding into other tools.

### group_name_links.json

Every URL occurrence with context:
- `url` -- the link
- `sender` -- who posted it
- `date` -- when
- `context` -- first 200 characters of the message
- `message_id` -- for tracing back to the full message

This is the most useful file for research triage -- you can see who shared each link and what they said about it.

## Processing Output in DW

After harvesting, the output files are ready for research triage:

1. **Quick scan:** Open `_links.txt` to eyeball the URL landscape -- how many GitHub repos, articles, tools, etc.
2. **Contextual triage:** Use `_links.json` to understand why links were shared. The `context` field often contains the poster's assessment or recommendation.
3. **RTI integration:** Evaluate links against the Research Tracking Index to avoid duplicate research. Add new entries for items worth investigating.
4. **Batch processing:** For large link sets (100+), categorize by domain or topic first, then triage in batches.

The full `_messages.json` dump is useful when you need the complete conversation flow -- for example, to understand a multi-message discussion thread or find messages without links that still contain valuable ideas.

## Tips

- **Re-running is safe.** Output files are overwritten, not appended. Run as often as you want.
- **Large groups.** For groups with thousands of messages, use `--limit` on the first run to test, then run without it for the full pull.
- **Multiple groups.** Run the script once per group. Output files are named by group, so they don't collide.
- **Session persistence.** The `.session` file caches your auth. It is a login: keep it in the private folder. You can move or update the script without a new login.
- **Rate limits.** Telegram has API rate limits. For very large groups (10K+ messages), the script may slow down. This is normal.
- **Why the API and not "Export Chat History"?** Telegram Desktop does not offer the export option for every group type, so it cannot be relied on as a harvesting path. The API route works for any group or channel you belong to, is repeatable, and is scriptable. (2026-05)
- **Why not copy-paste from Telegram Web?** The web client virtualizes the message DOM and limits the clipboard on large selections, so copy-paste only captures the handful of messages currently visible. Anything beyond that needs the script. (2026-05)
