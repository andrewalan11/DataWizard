---
title: Signal Ingest Setup
type: guide
created: '2026-12-15'
updated: '2026-12-16'
status: active
tags:
  - harvesting
  - DataWizard
  - signal
edit_log:
  - "2026-12-15 - created"
  - "2026-12-15 - matched to the fixed scripts: escaping, disappearing default, git guard, stop signals, new messages"
  - "2026-12-16 - tested-on lines filled after the Mac acceptance test"
---

# Signal Ingest Setup

This works on a Mac only. Three scripts in the DataWizard Seed copy new messages from the Signal Desktop chats you choose into one markdown file per day in your Obsidian vault, and a nightly job keeps them current. It has not been built or tested for Linux or Windows.

Scripts last tested: 2026-12-16 (macOS 27.2.1).
Signal Desktop version: 8.38.0.

## What it does and does not do

Each chat you choose becomes a stream. Every night the job reads that chat's new messages from Signal Desktop's database, appends them to a dated note (`Signal Capture - 2026-12-14.md`), and records how far it got in a small state note, so the next run starts where the last one stopped. A night the Mac misses is picked up the night after. Nothing is lost as long as Signal Desktop still holds the messages.

It writes markdown text and nothing else. Know these limits before you start.

- **Files and images are not copied.** A message that carried a photo, a voice note or a document gets the line `[attachment not captured]` under its text, so you can see what is missing and fetch it from Signal yourself.
- **Long messages may be cut short.** Signal stores very long messages differently from ordinary ones, and this version may keep only the first part.
- **Signal Desktop is the source.** The scripts read the copy of your chats that Signal Desktop keeps on the Mac. They never talk to your phone or to Signal's servers.
- **It does not send, delete or change anything in Signal.** The database is copied, read and thrown away.

Signal changes its database layout without notice. If a Signal update breaks the read, the `--check` command below will say so.

## Before you start: other people's messages

A captured chat is mostly text that other people wrote in a private conversation. Treat it that way.

- Tell the group, or ask, before you turn capture on. Use it only for chats where that is fine with the people in them.
- Disappearing messages are respected by default. When a message has a timer, its day-file entry says the content was not kept, and the text never reaches the file. Only the line `honor_disappearing: false` in a chat's state note keeps that text. A missing or misspelled value counts as respect.
- Senders appear under the name Signal Desktop shows for them, which is a contact name, a profile name, a phone number, or failing those an id.
- Rules about recording and storing other people's messages differ by country. You are responsible for your own use. This guide is not legal advice.
- The day files go wherever your vault goes. If the vault syncs through a cloud service, the messages sync with it. If you give a day file to an AI tool, you are handing other people's messages to a third party.

The scripts help a little. Captures go under a `_Private/` folder by default. The scripts refuse to write captures that git would publish (see "If your vault is a git repo"). The logs hold counts and stream names but never message text.

The decrypted copy of the Signal database is deleted from disk as soon as it has been read into memory, also when a run fails or is stopped. If a crash still leaves one behind, the next run removes it, and `--check` fails until it is gone. While a run is going, the whole database sits in the Mac's memory for a moment.

Message text is made safe before it is written. Markdown characters in messages and sender names get a backslash in front, so a chat cannot plant code, a query, an embed, a link to another note or a remote image that Obsidian or a plugin would run or load. Plain web addresses stay as they are.

## Get the scripts

The scripts are `signal_ingest.py`, `signal_find_conversations.py` and `signal_adapter.py`, in the Seed's `Scripts/` folder. Pick the path that fits you.

### You already have DataWizard

Update the Seed so it carries the Signal scripts:

```bash
cd ~/path/to/vault
bash _DataWizard/Seed/update_seed.sh
```

Then check they arrived:

```bash
ls _DataWizard/Seed/Scripts/signal_*.py
```

You should see the three file names. If your Seed is a flat clone (the Seed files sit directly in `_DataWizard/` with no `Seed/` folder), update it the way you normally do, and in every command below write `_DataWizard/Scripts/` where this guide writes `_DataWizard/Seed/Scripts/`.

### You are new to DataWizard

You need only the Seed folder. The Signal scripts use plain Python, they do not need Claude, the DataWizard Project Instructions, or any Obsidian plugin, and they work out where your vault is from where they sit inside it. This command puts the Seed into `_DataWizard/Seed/` inside your vault:

```bash
cd ~/path/to/vault && \
curl -sL https://github.com/andrewalan11/DataWizard/archive/refs/heads/main.zip -o /tmp/dw-seed.zip && \
unzip -qo /tmp/dw-seed.zip -d /tmp/dw-seed && \
mkdir -p _DataWizard/Seed && \
cp -R /tmp/dw-seed/DataWizard-main/. _DataWizard/Seed/ && \
rm -rf /tmp/dw-seed /tmp/dw-seed.zip && \
echo "DataWizard Seed installed to _DataWizard/Seed/"
```

The rest of the Seed (protocols, skills, guides) can sit there unused. The full DataWizard setup is in the Seed's `README.md` if you want it later.

### About `~/path/to/vault`

Every command in this guide uses `~/path/to/vault` for the folder that holds your Obsidian vault. Replace it with your own path each time. If the path has a space in it, wrap it in double quotes and write it in full, starting with `/Users/`. A path in quotes does not expand `~`.

Values in angle brackets, such as `<stream-name>` and `<conversation-id>`, are also yours to fill in. Type them without the brackets.

### Where everything goes

The scripts never write inside the Seed folder. With the default settings, in a vault that holds just the Seed, they write these:

| What | Where |
|---|---|
| One state note per chat | `Signal Ingest/Stream State/Stream State - <stream-name>.md` |
| Day files and a log note listing them | `_Private/Signal/<stream-name>/Signal Captures/` |
| Run log and lock folder | `_Private/Signal/logs/` |
| The nightly job file | `~/Library/LaunchAgents/`, outside the vault |

All vault paths are relative to the vault root. One exception: if your vault already has a folder `_DataWizard/_Infrastructure - DataWizard/`, the state notes go into `Stream State/` inside it instead. To put the state notes somewhere else, add `--state-dir <folder>` to every command, including the one that makes the nightly job.

## Install what it needs

You need Python 3.9 or newer, the `sqlcipher` tool, and the Python package `cryptography`.

The nightly job will run whichever Python you use to set it up, and that Python must be the one that has `cryptography`. This is the most common way the setup fails. Pick one Python and use it for every command. See which one `python3` is:

```bash
python3 -c "import sys; print(sys.executable, sys.version)"
```

Install `sqlcipher` with Homebrew. If you do not have Homebrew yet, install it from https://brew.sh first.

```bash
brew install sqlcipher
```

Install `cryptography` into that same Python:

```bash
python3 -m pip install cryptography
```

If pip refuses with an "externally-managed-environment" message, your `python3` is a Homebrew Python that does not take packages this way. Use the Mac's own Python instead, by writing `/usr/bin/python3` everywhere this guide writes `python3`, and install the package with:

```bash
/usr/bin/python3 -m pip install --user cryptography
```

## Run the check

```bash
cd ~/path/to/vault
python3 _DataWizard/Seed/Scripts/signal_ingest.py --check
```

The check prints one line per test, starting with PASS, FAIL, SKIP or INFO, and ends with `check: N FAIL`. It never prints message text, names or chat ids. It tests macOS, the Python version, Signal Desktop's data folder, `sqlcipher`, `cryptography`, the Keychain and the database key, the decrypt, leftover decrypted copies in the temp folder, the database tables, the vault, whether every state note can be read, whether each enabled chat is still found, whether a capture folder that should exist is missing, and whether the capture folders are safe from git.

Fix the first FAIL line and run it again. The Keychain test runs only once everything above it passes, and the decrypt test shows SKIP until the Keychain test passes. Signal Desktop must be installed and linked to your phone before the check can pass.

### The Keychain prompt

The first time the check reaches the Keychain, macOS asks whether the `security` tool may use the "Signal Safe Storage" item in your keychain. Choose **Always Allow**.

That choice matters, and you should make it knowingly. Signal Desktop locks its database with a key, and that key is protected by the "Signal Safe Storage" item. "Always Allow" lets the `security` tool read the item without asking again. The nightly job needs that, because nobody is there at night to click a button. It also means any program running under your user account can read the key through that tool, and with it your whole Signal Desktop history. If that cost is too high for you, stop here.

If you choose "Allow" instead, the check passes, but the nightly job meets the same prompt with nobody there to answer it and fails. Run the check again and choose "Always Allow". The exact wording of the dialog, and whether a Signal update brings it back, are still to be confirmed on a Mac.

## Find the chat

Look up the chat by part of its name. Case, spaces, punctuation and emoji do not matter.

```bash
python3 _DataWizard/Seed/Scripts/signal_find_conversations.py "part of the group name"
```

Each match prints one line like this:

```
== 'part of the group name': 1 hit(s)
  id=<conversation-id>  type=group  messages=812  first=2025-03-02  last=2026-12-14  name='The Group Name'
```

Copy the `id=` value. Group chats show their name. One-to-one chats show `name=<private, hidden>`, because the stored name is a person's name, so use the message count and the dates to tell them apart. The lookup is read-only and prints no message text.

## Set up your first chat

### Create the stream

Pick a short stream name made of letters, digits, dots, dashes or underscores, such as `my-group`. Then create its state note:

```bash
python3 _DataWizard/Seed/Scripts/signal_ingest.py --init --stream <stream-name> --conversation-id <conversation-id> --since 2026-12-01
```

`--since` takes a date as YYYY-MM-DD and starts the capture at midnight on that day. Leave it out and the first run copies everything Signal Desktop holds for that chat, which can be years.

The new note starts with `enabled: false`, so the nightly job skips it until you have seen one run work. It also holds `honor_disappearing: true`. Change that line to `honor_disappearing: false` only if you want the text of disappearing messages kept and the people in the chat are fine with it.

### Dry run

```bash
python3 _DataWizard/Seed/Scripts/signal_ingest.py --stream <stream-name> --dry-run
```

A dry run reads the chat and reports what it would do, starting each line with `[dry-run]`, and writes nothing. "captured 40 message(s) across 3 day(s)" here means that is what a real run would write.

### First live run

```bash
python3 _DataWizard/Seed/Scripts/signal_ingest.py --stream <stream-name>
```

Open the day files in `_Private/Signal/<stream-name>/Signal Captures/` and read one. Then run the same command again. The second run should print a line ending in "nothing to do." That is a quiet run, and it shows the cursor works.

### Turn it on

Open the state note (`Stream State - <stream-name>.md`) in Obsidian or any text editor and change `enabled: false` to `enabled: true`. From then on the nightly job includes this chat. To pause a chat later, set it back to `false`. Write `true` or `false` and nothing else. Any other value stops that chat with "enabled must be true or false" until you fix it.

Add more chats the same way: find, `--init`, dry run, live run, enable.

## If your vault is a git repo

Add `_Private/` to the `.gitignore` file at the top of the repo before the first live run:

```bash
cd ~/path/to/vault
echo "_Private/" >> .gitignore
git check-ignore -v "_Private/Signal/test.md"
```

The last command should print the `.gitignore` line it matched. If the vault is inside a larger repo, run these in that repo's top folder instead.

The scripts check this on every run, in every git repo found above the capture folder, so a repo nested inside the vault counts too. A run stops before writing anything when git would not ignore the folder ("capture folder is NOT git-ignored"), or when files in it were committed before the ignore line was added ("files in the capture folder are already tracked by git"). In the second case, untrack them with `git rm -r --cached` and commit, or they stay in the repo's history. `--allow-tracked` turns the check off. Use it only for a repo that never leaves your Mac.

## The nightly job

The job is a macOS launchd agent that runs `signal_ingest.py --all` once a day. `--all` runs every stream whose note says `enabled: true`, decrypts the Signal database once for all of them, writes one log line per stream, and shows a macOS notification if any stream failed.

Make the job file with the same Python you used above:

```bash
mkdir -p ~/Library/LaunchAgents
python3 ~/path/to/vault/_DataWizard/Seed/Scripts/signal_ingest.py --make-plist > ~/Library/LaunchAgents/com.datawizard.signal-ingest.plist
```

The job runs at 03:00 by default. For another time, add `--at` with a 24-hour time, for example `--at 22:30`. If you use `--state-dir`, `--log-dir`, `--signal-dir`, `--hook` or `--allow-tracked`, add them here too and the job will use them. `--plaintext-db` and `--dry-run` are refused here. The file records the full path of your Python, of the script and of your vault, so nothing in the Seed holds a path of yours. The command also prints the four commands below, filled in for you.

Load the job:

```bash
launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.datawizard.signal-ingest.plist
```

Run it once now, to see it work without waiting for the night:

```bash
launchctl kickstart gui/$(id -u)/com.datawizard.signal-ingest
```

See its status (look for the state and the last exit code):

```bash
launchctl print gui/$(id -u)/com.datawizard.signal-ingest
```

Stop and unload it:

```bash
launchctl bootout gui/$(id -u)/com.datawizard.signal-ingest
```

These are the commands the script prints. They have not yet been run on a Mac against this job, so verify them on yours.

Read what the job did in the run log:

```bash
tail -n 20 ~/path/to/vault/_Private/Signal/logs/signal-ingest.log
```

Each line reads `<time> stream=<stream-name> rc=<code> <first line of that stream's output>`. `rc=0` is fine. If the job is stopped in the middle (by `bootout`, a shutdown or a logout), it deletes the decrypted copy, releases its lock, logs "pass stopped by a signal" and exits with code 143 or 129. The launchd output and errors go to `signal-ingest.out.log` and `signal-ingest.err.log` in the same folder.

To change the time or the Python later, unload the job, make the file again, and load it again.

### Keep Signal Desktop open

Signal Desktop receives messages only while it runs. If it was closed all day, its database holds nothing new and the job finds nothing new. Leave Signal Desktop open, and let it finish syncing after the Mac wakes.

So a quiet night is not proof that nobody wrote. A run of quiet nights on a busy chat usually means Signal Desktop was closed or not synced. Open it, let it catch up, and the next run collects what arrived.

### When the Mac sleeps

If the Mac is asleep at the set time, launchd runs the missed job once when it wakes. If the Mac is shut down, that night is skipped. Neither loses messages, because the next run starts from the cursor and collects everything since.

## How updates reach you

The nightly job runs the script inside your Seed folder. When you update the Seed, with `update_seed.sh` or its daily auto-sync, the next night runs the new version. Read the "What's New" section of the Seed's `VERSION.md` after an update. Any change to these scripts will be named at the top of its entry.

If you change which Python you use, make the job file again so the job uses the new one.

## When something goes wrong

Run the check first and read the first FAIL line:

```bash
python3 _DataWizard/Seed/Scripts/signal_ingest.py --check
```

Then look for the message below.

| Message or symptom | What to do |
|---|---|
| `could not read the Keychain item 'Signal Safe Storage' (run once by hand and choose Always Allow)` | Run `--check` by hand and choose "Always Allow" in the dialog. |
| `sqlcipher not found (brew install sqlcipher)` | Install it. The scripts also look in `/opt/homebrew/bin` and `/usr/local/bin`. |
| `the Python package 'cryptography' is missing` | The message names the Python that ran. Install the package into that one, or make the job file again with the Python that has it. |
| `conversation not found` | The `conversation_id` in the state note is wrong, or the chat was deleted from Signal Desktop. Find the chat again and fix the id in the note. |
| `capture folder is NOT git-ignored: git-ignore the capture folder (for example add _Private/ to .gitignore), or pass --allow-tracked` | Add `_Private/` to `.gitignore`. See "If your vault is a git repo". |
| `files in the capture folder are already tracked by git (untrack them with git rm -r --cached)` | Run `git rm -r --cached` on the capture folder in that repo, commit, and keep the ignore line. |
| `--vault is required` | The script is not in `_DataWizard/Seed/Scripts/` inside a vault. Move it there, or add `--vault ~/path/to/vault` to every command. |
| `stream state note not found for stream` | Spelling of `--stream` differs from the note's name, or the note is in another folder (`--state-dir`). |
| `--stream must be letters, digits, dot, dash, underscore` | Use a stream name made of those characters only. |
| `enabled must be true or false` | Set `enabled:` in that state note to `true` or `false`. |
| `bad number in <key>` | The cursor or the count in that state note was edited by hand. Put back a whole number. |
| `frontmatter key missing in stream state note` | A line was deleted from the note's frontmatter. Put the named key back. |
| `could not decrypt the database key`, `sqlcipher export failed` or `decrypt produced no messages table (wrong key?)` | Signal may have changed how it stores its key or database. Note your Signal Desktop version and report it. |
| `no decrypted copies left in the temp folder (N found)` fails | A run was killed before it could clean up. The next run removes copies older than ten minutes. Run `--check` again after that. |
| `plain database file not found` | The file given to `--plaintext-db` does not exist. |
| `--plaintext-db and --dry-run are not written into a plist` | Make the job file without those two flags. |
| `BUSY: ingest already running` | Another run holds the lock. Wait. A lock older than an hour is taken over on the next run. |
| `no enabled streams` | No state note has `enabled: true`. |
| Quiet every night | Signal Desktop was closed or not synced. See "Keep Signal Desktop open". |
| A macOS notification says streams failed | Read the run log. Then run that stream by hand with `--stream <stream-name>` to see the full message. |

## What a day file looks like

Each day file holds the messages sent that day, grouped by the run that collected them. Your own messages show as `self`. Markdown characters from the chat carry a backslash, so a message reading `- item one` is written `\- item one` and shows as plain text. The `prov:` line lists Signal's message ids, which the script uses to never write the same message twice (a `*` marks a disappearing one).

```markdown
---
type: signal-capture
date: "2026-12-14"
stream: my-group
created: "2026-12-14"
updated: "2026-12-15"
---

## Signal Capture - 2026-12-14

### Run 2026-12-15 03:00 (5 message(s))

**2026-12-14 09:12 -- contact-1**
Morning all. Notes from yesterday are in the \[\[shared\]\] folder.

**2026-12-14 09:40 -- contact-2**
Thanks. Agenda: https://example.com/agenda
\- item one
\#planning

**2026-12-14 18:05 -- contact-1**
Photo from the site visit
[attachment not captured]

**2026-12-14 21:30 -- self**
See you Thursday.

**2026-12-14 22:00 -- contact-1** [disappearing]
*[disappearing message -- content not persisted (honor_disappearing: true)]*

prov: m1,m2,m3,m4,m5*
```

In a real file the senders carry the names Signal Desktop shows, and the `prov:` ids are long strings. Next to the day files, `Signal Capture Log.md` embeds each day in order, so one note shows the whole chat. Its `harvested_through` field is yours to move as you read through the captures. The script never changes it.

The state note keeps a line per run, such as `- 2026-12-15T03:00 run: 5 new, 0 dedup-skipped, cursor -> <time>/<message-id>`, so you can see every night the job ran.

## For the technically inclined

- `signal_adapter.py` prints a chat's new messages as JSON lines. It leaves out the text of disappearing messages unless you add `--include-disappearing`.
- `--plaintext-db <file>` makes every script read an already-decrypted copy of the database. It skips the Keychain and `sqlcipher`, and it is how the reading and writing parts can be tested off a Mac. Getting the key on Linux or Windows is the one missing piece. If you build that, tell us through the repo.
- `--hook <file.py>` runs your own function after the day files are written and before the cursor moves. The file defines `ingest_hook(records, info)`. If it raises an error, the cursor stays put and the next run tries again.
- `python3 _DataWizard/Seed/Scripts/signal_adapter.py --self-test` and `python3 _DataWizard/Seed/Scripts/signal_find_conversations.py --self-test` run built-in tests on a made-up database. They need no Signal and write nothing in your vault.
