---
title: Script Portability
type: guide
created: '2026-09-23'
updated: '2026-12-12'
operator: Andrew
status: active
edit_log:
  - "DW-S374 2026-09-23 - created (meta-learning review S324-S337): consolidates
    the scattered cross-platform script-shipping rules (ASCII-only, PowerShell
    encoding, BSD vs GNU, trace-verify)"
  - "DW-S421 2026-10-18 - S419a-2"
  - "DW-S433 2026-10-21 - new section SQLite builds differ: pointer to the WAL read-only failure in Cowork Build Environment 6.0 (meta-learning review S405-S422)"
  - "Seed 1.11.11 2026-10-26 - new section A launchd job can run the system Python (/usr/bin/python3 3.9; DataWizard backlog)"
  - "DW-S440 2026-10-27 - Shell dialect - an unmatched zsh glob leaves a command substitution empty; refuse an empty file name (DataWizard backlog)"
  - "DW-S443 2026-10-28 - new section The macOS temp folder is a symlink (realpath in tests; board B-0269, Mesocosm)"
  - "DW-S456 2026-11-02 - 1.12.1: Shell dialect - set -e does not stop inside an && chain; guard each step (B-0267, Rootland)"
  - 'DW-S500 2026-11-11 - Case-insensitive disks: the cloud container is case-sensitive; run file-creating tests on the Mac (fm_edit 0.3.0)'
  - 'DW-S510 2026-11-15 - Case-insensitive disks: the fixture folder, not the test file location, decides the disk'
  - 'Seed 1.16.9 2026-12-12 - bash 3.2 and case inside $( ); paste blocks run first in zsh'
---

# Script Portability

> Rules for scripts that ship in the Seed to other operators. The target matrix is macOS (BSD userland, zsh), Linux (GNU userland, bash), and Windows (PowerShell 5.1). A script that runs on the author's machine has been tested against one cell of that matrix.

## ASCII-only, and why it is not cosmetic

Seed-shipped scripts are ASCII-only - no em-dashes, curly quotes, ellipsis characters, or non-breaking spaces, in code OR comments. This is a correctness rule, not a style rule: Windows PowerShell 5.1 reads a BOM-less `.ps1` file as ANSI, so a UTF-8 em dash decodes to a stray curly quote that can close a string literal early - the whole script then fails to parse, silently doing nothing. (Project field case: one em dash in a comment took down a shipped installer for every Windows adopter; DataWizard, 2026-09.)

Check before shipping: `tr -d '\0-\177' < file | wc -c` must print `0`.

## BSD vs GNU userland

macOS ships BSD versions of `sed`, `awk`, `date`, `stat`, `mktemp`; Linux ships GNU. The common traps: `sed -i` (BSD requires an explicit backup suffix argument, `sed -i ''`), `date -d` (GNU-only; BSD uses `-v`), `stat` format flags (completely different), and `readlink -f` (missing on older macOS). Write to the intersection, or branch explicitly on `uname`. Test constructs you are unsure about on both, not from memory.

## Shell dialect

Target `bash` explicitly (`#!/usr/bin/env bash`), never `sh`, and do not assume the interactive shell: macOS defaults to zsh, so anything an operator pastes into a terminal runs under zsh semantics (word-splitting differs, `**` globbing differs). Instructions handed to operators must be paste-safe under both. The device shell and the cloud container have no zsh (checked: neither has one), so sub-agent tests run bash or dash; the operator's paste is the first zsh run. In paste blocks, quote every variable as `"${X}"`, and avoid `==`, unquoted globs, a `!` next to text, and a `:` modifier (such as `:r`) right after a bare `$X`. (2026-12)

In zsh an unmatched glob is an error, not an empty list. `CAP="$(ls -t ~/Downloads/name-*.json | head -1)"` with no matching file prints an error and leaves `CAP` empty (bash passes the pattern through and `ls` fails, with the same empty result), and the next command then runs with an empty file name. A script that takes a file name must refuse an empty one and say so. (DataWizard, 2026-10)

macOS `/bin/bash` 3.2 misreads `case ... in pattern) ... ;; esac` inside `$( )`: it stops with "syntax error near unexpected token" at the `;;`, and bash 5 in a Linux shell does not show the fault. Use an `if` test there. Have the operator run `/bin/bash -n <script>` (silent when the script parses) before the first real run. (2026-12)

`set -e` does not stop a script on a failure inside an `&&` chain unless the failing command is the last one in the chain, so a failed first step can let the script go on to the next. Guard each operator step with an explicit stop, for example `step_a || { echo "STOP: step A failed"; exit 1; }`. (Rootland, 2026-10)

## Case-insensitive disks

A default macOS disk treats `Out/data` and `out/DATA` as one folder. Linux treats them as two. A test that creates case-variant paths in one repo passes on Linux and fails on the Mac. Give each case variant its own folder, or its own repo. Run the test suite on a Mac once before the script ships. (DataWizard, 2026-10) The cloud container's disk is case-sensitive, so a passing container run does not prove the Mac result: a new-file twin test passed there and failed on the Mac, because on the Mac the plain exists check already matched the twin and refused with a different message (the refusal itself was right). Run any test that creates files on the Mac before the build counts as done. (DataWizard, 2026-11)

The test's fixture folder, not the test file's location, decides which disk the test really runs on. Running the suite from the mounted folder does not help if the test creates its fixtures in a temp folder on the cloud container's case-sensitive disk: a case-twin test then passes there and fails on the Mac. Create the fixtures in a folder on the Mac disk, or run the suite on the Mac, before calling the build done. (DataWizard, 2026-11)

## The macOS temp folder is a symlink

`tempfile.mkdtemp()` on macOS returns a path under `/var/folders/...`, which is a symlink to `/private/var/folders/...`. A script that resolves real paths and a test that compares the raw path then disagree: in one rename script, two crash-simulation tests silently skipped their fake crash and failed. In tests, pass the temp path through `os.path.realpath()`; a quick workaround is `TMPDIR=/private/tmp`. (Mesocosm, 2026-10)

## SQLite builds differ

The macOS SQLite (3.51 in one case) refused a read-only open of a WAL-mode database that had no `-shm` file. The container's older SQLite, running as root, allowed it, so the script passed every cloud test. Run a script that reads a shared database on a Mac once before it ships. Symptom and fix: [[6.0 SQLite on the Vault Mount]]. (DataWizard, 2026-10)

## A launchd job can run the system Python

A tool started from a launchd job (a hub, a scheduled job) can run under `/usr/bin/python3` - Python 3.9 on one Mac - not the Homebrew Python that Terminal finds. Code that ran from Terminal failed only when the hub started it: `str | None` type hints need `from __future__ import annotations` under 3.9. Test every tool that launchd starts under `/usr/bin/python3` before it ships. (DataWizard, 2026-10)

## Trace-verify before shipping

Visual review passes what the runtime rejects. Before a script ships, run it end to end - on a fixture if not on live data - and read the trace, not just the exit code. For self-replacing scripts (updaters), the whole body must run inside a function so the interpreter never streams a file that is being overwritten; verification and the transition-run caveat live in [[Git Hook and CI Behaviors]] ("Self-updating scripts overwrite themselves mid-run").

## See also

- [[Filename Safety]] - the character rules for file *names* (this guide covers file *contents*)
- [[Git Hook and CI Behaviors]] - self-updating scripts, hook environments
- [[Cowork Build Environment]] - the sandbox-side quirks of building and testing scripts
