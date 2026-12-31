#!/bin/bash
# update_seed.sh - Download or update the DataWizard Seed from GitHub
# Lives in the Seed folder and works from anywhere.
#
# Usage:
#   bash update_seed.sh [--vault /path/to/vault]
#   bash update_seed.sh --install-autosync [--hour N] [--vault /path]
#   bash update_seed.sh --uninstall-autosync
#   bash update_seed.sh --print-paths [--vault /path]
#   bash update_seed.sh --help
#
# Two Seed layouts are supported:
#   nested (default): <vault>/_DataWizard/Seed/ holds the Seed
#   flat (a git clone): <vault>/_DataWizard/ itself holds the Seed
# Run from inside the Seed, the script finds the layout from its own folder.
# With --vault it probes <vault>/_DataWizard/Seed, then a populated flat
# <vault>/_DataWizard; a fresh install is always nested.
# The Seed Sync Log sits in _DataWizard/ in both layouts.
#
# --print-paths prints the resolved layout and paths, then exits 0 without
# writing anything or touching the network.
#
# --install-autosync (macOS only) installs a launchd agent that runs this
# script daily at --hour (default 6:00) AND at every login. launchd runs a
# missed calendar job once on wake from sleep; the login trigger covers a
# machine that was powered off at the scheduled hour. The machine does NOT
# need to be awake at the scheduled time to stay in sync.
#
# If the Seed is a git clone (a .git folder in the Seed folder), sync uses git fetch +
# fast-forward merge instead of the zip download, and refuses to touch a
# working tree with local changes or local commits. Git mode verifies that
# origin points at the canonical repo; a clone whose origin is a fork is
# measured against the canonical remote too and is never certified current
# by the fork alone (fork-topology guard). A clone that shares no commit with
# the canonical main (the old history from before 2.0.0) is skipped with a
# recovery message.
#
# The Seed maintainer's machine must never auto-sync (upstream pushes,
# everyone else pulls). Guard: a `seed_role` row containing `upstream` in
# the vault's Vault Config.md blocks --install-autosync and sync runs.
#
# Working-Seed marker: a file named WORKING-SEED-NO-UPDATE.txt in the Seed
# folder marks the maintainer's private working Seed. When it is there, sync
# runs and --install-autosync refuse and nothing is copied. A public install
# never has it. A downloaded copy that carries it by mistake has it removed
# before the copy.
#
# Exit codes: 0 = updated/ok, 1 = error, 2 = already current,
#             3 = skipped (local git changes, old-history clone, fork-shaped
#                 clone, upstream guard, or working-Seed marker)

set -euo pipefail

main() {

REPO_URL="https://github.com/andrewalan11/DataWizard/archive/refs/heads/main.zip"
# Canonical repo slug (owner/name), derived from REPO_URL - single source.
CANONICAL_SLUG=$(printf '%s' "$REPO_URL" | sed -E 's#^https://github\.com/([^/]+/[^/]+)/archive/.*$#\1#')
TMP_DIR="/tmp/dw-seed-update"
TMP_ZIP="/tmp/dw-seed.zip"
AGENT_LABEL="com.datawizard.seed-update"
PLIST_PATH="$HOME/Library/LaunchAgents/$AGENT_LABEL.plist"

# --- Parse arguments ---
VAULT_ROOT=""
INSTALL_AUTOSYNC=false
UNINSTALL_AUTOSYNC=false
SYNC_HOUR=6
PRINT_PATHS=false

usage() {
  echo "Usage:"
  echo "  bash update_seed.sh [--vault /path/to/vault]"
  echo "  bash update_seed.sh --install-autosync [--hour N] [--vault /path]"
  echo "  bash update_seed.sh --uninstall-autosync"
  echo "  bash update_seed.sh --print-paths [--vault /path]"
  echo "  bash update_seed.sh --help"
  echo ""
  echo "--print-paths shows the Seed layout and paths, then exits without changes."
}

while [ $# -gt 0 ]; do
  case "$1" in
    --vault)
      VAULT_ROOT="$2"
      shift 2
      ;;
    --install-autosync)
      INSTALL_AUTOSYNC=true
      shift
      ;;
    --uninstall-autosync)
      UNINSTALL_AUTOSYNC=true
      shift
      ;;
    --hour)
      SYNC_HOUR="$2"
      shift 2
      ;;
    --print-paths)
      PRINT_PATHS=true
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown argument: $1"
      usage
      exit 1
      ;;
  esac
done

# --- Resolve layout and paths ---
# SEED_DIR is the folder that holds the Seed files. DW_DIR is _DataWizard/.
# nested: DW_DIR/Seed = SEED_DIR.  flat: DW_DIR = SEED_DIR (a git clone).
# A flat Seed is recognized by these two files at the _DataWizard/ root.
is_flat_seed() {
  [ -f "$1/VERSION.md" ] && [ -f "$1/update_seed.sh" ]
}

if [ -z "$VAULT_ROOT" ]; then
  # No --vault: the script's own folder is the Seed.
  SEED_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
  SEED_PARENT="$(dirname "$SEED_DIR")"
  if [ "$(basename "$SEED_DIR")" = "Seed" ] && [ "$(basename "$SEED_PARENT")" = "_DataWizard" ]; then
    LAYOUT="nested"
    DW_DIR="$SEED_PARENT"
  elif [ "$(basename "$SEED_DIR")" = "_DataWizard" ]; then
    LAYOUT="flat"
    DW_DIR="$SEED_DIR"
  else
    echo "ERROR: cannot tell where the Seed is."
    echo "  This script is in: $SEED_DIR"
    echo "  Expected <vault>/_DataWizard/Seed/ (nested) or <vault>/_DataWizard/ (flat clone)."
    echo "  Run the copy inside your Seed, or pass --vault /path/to/vault."
    exit 1
  fi
  VAULT_ROOT="$(dirname "$DW_DIR")"
else
  # --vault given: probe a populated nested Seed first (VERSION.md, not just
  # the folder - a flat clone may hold a config-only Seed/ subfolder), then a
  # populated flat Seed. Anything else is a fresh install, always nested.
  case "$VAULT_ROOT" in
    */) [ "$VAULT_ROOT" = "/" ] || VAULT_ROOT="${VAULT_ROOT%/}" ;;
  esac
  DW_DIR="$VAULT_ROOT/_DataWizard"
  if [ -f "$DW_DIR/Seed/VERSION.md" ]; then
    LAYOUT="nested"
    SEED_DIR="$DW_DIR/Seed"
  elif is_flat_seed "$DW_DIR"; then
    LAYOUT="flat"
    SEED_DIR="$DW_DIR"
  else
    LAYOUT="nested"
    SEED_DIR="$DW_DIR/Seed"
  fi
fi

SYNC_LOG="$DW_DIR/Seed Sync Log.md"
VAULT_CONFIG="$SEED_DIR/Vault Config.md"
RECOVERY_GUIDE="$SEED_DIR/Guides/Git Guide/7.0 Safety and Recovery.md"
if [ -d "$SEED_DIR/.git" ]; then GIT_MODE="yes"; else GIT_MODE="no"; fi

if [ "$LAYOUT" = "flat" ]; then
  echo "Flat layout detected (_DataWizard/ is the Seed). Agent sessions under the current Project Instructions expect _DataWizard/Seed/. To nest it, see Guides/Seed Install and Update.md, section \"Nesting a flat clone\"."
  if [ -f "$SEED_DIR/Seed/VERSION.md" ]; then
    echo "WARNING: a second Seed copy sits at $SEED_DIR/Seed. This run updates $SEED_DIR only."
  fi
elif is_flat_seed "$DW_DIR"; then
  echo "WARNING: $DW_DIR also looks like a flat Seed. This run updates $SEED_DIR only."
fi

if [ "$PRINT_PATHS" = true ]; then
  echo "layout:     $LAYOUT"
  echo "SEED_DIR:   $SEED_DIR"
  echo "DW_DIR:     $DW_DIR"
  echo "VAULT_ROOT: $VAULT_ROOT"
  echo "sync log:   $SYNC_LOG"
  echo "git mode:   $GIT_MODE"
  exit 0
fi

log_entry() {
  local timestamp
  timestamp=$(date '+%Y-%m-%d %H:%M:%S')
  local message="$1"

  # Create sync log if it doesn't exist
  if [ ! -f "$SYNC_LOG" ]; then
    local today
    today=$(date '+%Y-%m-%d')
    printf '%s\n' \
      "---" \
      "title: Seed Sync Log" \
      "type: project-doc" \
      "created: $today" \
      "updated: $today" \
      "---" \
      "" \
      "# Seed Sync Log" \
      "" \
      "Reverse-chronological log of Seed sync events. Written automatically by update_seed.sh / update_seed.ps1 and visible in Obsidian." \
      "" \
      "---" \
      "" > "$SYNC_LOG"
  fi

  echo "**$timestamp** - $message" >> "$SYNC_LOG"
  echo "$message"
  trim_sync_log
}

# Keep the Seed Sync Log bounded without discarding history: the active note
# keeps its header plus the last SYNC_LOG_KEEP entry lines; older entries are
# appended to "Seed Sync Log Archive.md" beside it (created with a header on
# first use). Entry lines start with "**"; the header is everything before the first.
SYNC_LOG_KEEP=1000
trim_sync_log() {
  local first n excess tmp archive
  first=$(grep -n -m1 '^\*\*' "$SYNC_LOG" 2>/dev/null | cut -d: -f1) || true
  [ -n "$first" ] || return 0
  n=$(wc -l < "$SYNC_LOG" | tr -d ' ')
  excess=$((n - first + 1 - SYNC_LOG_KEEP))
  [ "$excess" -gt 0 ] || return 0
  archive="${SYNC_LOG%.md} Archive.md"
  if [ ! -f "$archive" ]; then
    printf '%s\n' "---" "title: Seed Sync Log Archive" "type: project-doc" \
      "created: $(date '+%Y-%m-%d')" "updated: $(date '+%Y-%m-%d')" "---" "" \
      "# Seed Sync Log Archive" "" \
      "Older entries rotated out of Seed Sync Log.md by update_seed.sh (oldest first). Nothing is discarded." "" "---" "" > "$archive"
  fi
  tmp="$SYNC_LOG.tmp.$$"
  if sed -n "${first},$((first + excess - 1))p" "$SYNC_LOG" >> "$archive" 2>/dev/null \
     && { head -n $((first - 1)) "$SYNC_LOG"; tail -n "$SYNC_LOG_KEEP" "$SYNC_LOG"; } > "$tmp" 2>/dev/null; then
    mv -f "$tmp" "$SYNC_LOG"
  else
    rm -f "$tmp"
  fi
  return 0
}

# --- Upstream guard ---
# The maintainer's Seed is the upstream source; auto-syncing it would
# overwrite local edits with the last push. Detect via Vault Config.md.
is_upstream() {
  [ -f "$VAULT_CONFIG" ] && grep -qi 'seed_role.*upstream' "$VAULT_CONFIG"
}

# --- Working-Seed marker guard ---
# A second guard beside seed_role: Vault Config.md is git-ignored, the marker
# is tracked, so a restored vault keeps this one. Anything at the path counts.
WORKING_MARKER="WORKING-SEED-NO-UPDATE.txt"
is_working_seed() {
  [ -e "$SEED_DIR/$WORKING_MARKER" ] || [ -L "$SEED_DIR/$WORKING_MARKER" ]
}
MARKER_MSG="this Seed is a private working Seed ($WORKING_MARKER is in $SEED_DIR). Public files are never copied over it; it is published by the publish step, not updated by this script."

# --- Lossless-reset check ---
# True when every file in origin/main exists in the working tree with identical
# content. Uses a throwaway index loaded from origin/main so files that origin
# added (untracked locally after a zip-over-git copy) are compared too -- a plain
# `git diff origin/main` reports those as "deleted" and would refuse the heal.
# Extra untracked files the user owns are ignored (reset --hard leaves them).
worktree_matches_origin() {
  local tmp_index="$TMP_DIR.index"
  rm -f "$tmp_index"
  local rc=1
  if GIT_INDEX_FILE="$tmp_index" git -C "$SEED_DIR" read-tree origin/main 2>/dev/null \
     && GIT_INDEX_FILE="$tmp_index" git -C "$SEED_DIR" diff --quiet 2>/dev/null; then
    rc=0
  fi
  rm -f "$tmp_index"
  return $rc
}

# --- Canonical-remote lookup ---
# Prints the name of the remote whose fetch URL points at the canonical repo
# (https or ssh form, case-insensitive), preferring origin; prints nothing
# when no remote matches. Owner AND repo name must both match - a fork named
# DataWizard under another owner is not canonical.
find_canonical_remote() {
  local names
  names=$(git -C "$SEED_DIR" remote -v 2>/dev/null \
    | grep -iE "github\.com[:/]${CANONICAL_SLUG}(\.git)?[[:space:]]" \
    | grep -F '(fetch)' | awk '{print $1}') || true
  if printf '%s\n' "$names" | grep -qx 'origin'; then
    printf 'origin'
  else
    printf '%s' "$(printf '%s\n' "$names" | head -n 1)"
  fi
  return 0
}

# --- Uninstall autosync ---
if [ "$UNINSTALL_AUTOSYNC" = true ]; then
  if [ "$(uname)" != "Darwin" ]; then
    echo "--uninstall-autosync is macOS-only. On Windows use: update_seed.ps1 -UninstallAutosync"
    exit 1
  fi
  launchctl bootout "gui/$(id -u)/$AGENT_LABEL" 2>/dev/null || \
    launchctl remove "$AGENT_LABEL" 2>/dev/null || true
  rm -f "$PLIST_PATH"
  log_entry "Auto-sync uninstalled (launchd agent $AGENT_LABEL removed)."
  exit 0
fi

# --- Install autosync ---
if [ "$INSTALL_AUTOSYNC" = true ]; then
  if [ "$(uname)" != "Darwin" ]; then
    echo "--install-autosync is macOS-only (launchd)."
    echo "  Windows: powershell -ExecutionPolicy Bypass -File update_seed.ps1 -InstallAutosync"
    echo "  Linux:   add a cron entry, e.g.:"
    echo "           0 6 * * * /bin/bash \"$SEED_DIR/update_seed.sh\" --vault \"$VAULT_ROOT\""
    exit 1
  fi

  if is_upstream; then
    log_entry "REFUSED: --install-autosync blocked. Vault Config marks this machine as the Seed upstream (seed_role: upstream). The maintainer pushes; auto-sync would overwrite local edits."
    exit 3
  fi
  if is_working_seed; then
    log_entry "REFUSED: --install-autosync blocked: $MARKER_MSG"
    exit 3
  fi

  case "$SYNC_HOUR" in
    ''|*[!0-9]*)
      echo "ERROR: --hour must be a number 0-23 (got: $SYNC_HOUR)"
      exit 1
      ;;
  esac
  if [ "$SYNC_HOUR" -gt 23 ]; then
    echo "ERROR: --hour must be 0-23 (got: $SYNC_HOUR)"
    exit 1
  fi

  mkdir -p "$HOME/Library/LaunchAgents"
  cat > "$PLIST_PATH" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
  "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>$AGENT_LABEL</string>
    <key>ProgramArguments</key>
    <array>
        <string>/bin/bash</string>
        <string>$SEED_DIR/update_seed.sh</string>
        <string>--vault</string>
        <string>$VAULT_ROOT</string>
    </array>
    <key>StartCalendarInterval</key>
    <dict>
        <key>Hour</key>
        <integer>$SYNC_HOUR</integer>
        <key>Minute</key>
        <integer>0</integer>
    </dict>
    <key>RunAtLoad</key>
    <true/>
    <key>StandardOutPath</key>
    <string>/tmp/datawizard-seed-update.log</string>
    <key>StandardErrorPath</key>
    <string>/tmp/datawizard-seed-update.err</string>
</dict>
</plist>
PLIST

  # (Re)load the agent: bootout any old copy, then bootstrap (modern) with
  # legacy load as fallback for older macOS.
  launchctl bootout "gui/$(id -u)/$AGENT_LABEL" 2>/dev/null || true
  if ! launchctl bootstrap "gui/$(id -u)" "$PLIST_PATH" 2>/dev/null; then
    launchctl load "$PLIST_PATH" 2>/dev/null || true
  fi

  # Verify it registered
  if launchctl print "gui/$(id -u)/$AGENT_LABEL" >/dev/null 2>&1 || \
     launchctl list 2>/dev/null | grep -q "$AGENT_LABEL"; then
    log_entry "Auto-sync installed: daily at $(printf '%02d' "$SYNC_HOUR"):00 + at login, with catch-up on wake ($AGENT_LABEL)."
    echo ""
    echo "Note: RunAtLoad means the first sync runs right now (that's expected)."
    echo "To remove later: bash update_seed.sh --uninstall-autosync"
    exit 0
  else
    log_entry "ERROR: Auto-sync plist written to $PLIST_PATH but the launchd agent did not register. Try logging out and back in, then run: launchctl list | grep datawizard"
    exit 1
  fi
fi

# --- Sync run below this point ---

if is_upstream; then
  log_entry "SKIPPED: sync refused on the upstream (maintainer) machine per Vault Config seed_role."
  exit 3
fi
if is_working_seed; then
  log_entry "REFUSED: sync blocked, nothing copied: $MARKER_MSG"
  exit 3
fi

# --- Capture current version (if Seed exists) ---
OLD_VERSION=""
OLD_PI=""
FRESH_INSTALL=false

if [ -f "$SEED_DIR/VERSION.md" ]; then
  OLD_VERSION=$(grep '^seed:' "$SEED_DIR/VERSION.md" | awk '{print $2}' || echo "unknown")
  OLD_PI=$(grep '^project_instructions:' "$SEED_DIR/VERSION.md" | awk '{print $2}' || echo "unknown")
else
  FRESH_INSTALL=true
fi

# --- Git mode: Seed is a git clone ---
if [ "$GIT_MODE" = "yes" ]; then
  if ! command -v git >/dev/null 2>&1; then
    log_entry "ERROR: Seed is a git clone but git is not installed."
    exit 1
  fi

  # Resolve the canonical remote before any comparison. Every check below
  # measures origin; if origin is a fork, origin-based answers describe the
  # fork's world, not the canonical Seed (fork-topology defect).
  CANONICAL_REMOTE="$(find_canonical_remote)"
  ORIGIN_IS_CANONICAL=false
  BEHIND_CANONICAL="unknown"
  if [ "$CANONICAL_REMOTE" = "origin" ]; then
    ORIGIN_IS_CANONICAL=true
  elif [ -n "$CANONICAL_REMOTE" ]; then
    log_entry "WARNING: this clone's origin is not the canonical Seed repo ($CANONICAL_SLUG); canonical is remote '$CANONICAL_REMOTE'. Sync measures your fork, not the canonical Seed."
  else
    log_entry "WARNING: no remote on this clone points at the canonical Seed repo ($CANONICAL_SLUG). Canonical staleness cannot be checked. See Git Guide 7.0 (Recovering a Seed Clone, Remote-Agnostic)."
  fi

  # Fetch first so we can compare the working tree against origin/main. The
  # full ref is named, so a clone with its own fetch setting is updated too.
  if ! git -C "$SEED_DIR" fetch origin "+refs/heads/main:refs/remotes/origin/main" --quiet 2>/dev/null; then
    log_entry "ERROR: git fetch failed. Check network connection."
    exit 1
  fi

  AHEAD=$(git -C "$SEED_DIR" rev-list --count origin/main..HEAD 2>/dev/null || echo 0)
  BEHIND=$(git -C "$SEED_DIR" rev-list --count HEAD..origin/main 2>/dev/null || echo 0)

  # On a fork-shaped clone, also measure against the canonical remote so the
  # report below can be honest about real staleness.
  if [ "$ORIGIN_IS_CANONICAL" = false ] && [ -n "$CANONICAL_REMOTE" ]; then
    if git -C "$SEED_DIR" fetch "$CANONICAL_REMOTE" "+refs/heads/main:refs/remotes/$CANONICAL_REMOTE/main" --quiet 2>/dev/null; then
      BEHIND_CANONICAL=$(git -C "$SEED_DIR" rev-list --count "HEAD..$CANONICAL_REMOTE/main" 2>/dev/null \
        || git -C "$SEED_DIR" rev-list --count HEAD..FETCH_HEAD 2>/dev/null \
        || echo "unknown")
    fi
  fi

  # Fresh-start guard (Seed 2.0.0): the public repo restarted with one new
  # root commit. A clone that shares no commit with the canonical main still
  # holds the old history. It cannot fast-forward and must never push or merge.
  # This runs before the dirty-tree check, so a clone with new files copied
  # over it gets this message too. A shallow clone cut by a manual
  # `fetch --depth`, or a damaged clone, can match by mistake; the steps are
  # right for it too.
  FS_REF=""
  if [ "$ORIGIN_IS_CANONICAL" = true ]; then
    FS_REF="origin/main"
  elif [ -n "$CANONICAL_REMOTE" ]; then
    FS_REF="$CANONICAL_REMOTE/main"
  fi
  if [ -n "$FS_REF" ] \
    && git -C "$SEED_DIR" rev-parse --verify --quiet "$FS_REF^{commit}" >/dev/null 2>&1 \
    && git -C "$SEED_DIR" rev-parse --verify --quiet "HEAD^{commit}" >/dev/null 2>&1 \
    && ! git -C "$SEED_DIR" merge-base HEAD "$FS_REF" >/dev/null 2>&1; then
    log_entry "SKIPPED: this Seed clone holds the old Seed history (from before 2.0.0). It cannot update by git. Nothing was changed. See the steps on screen, or the NOTICE in the new VERSION.md."
    echo ""
    echo "What happened:"
    echo "  At version 2.0.0 the public DataWizard Seed started a new git history."
    echo "  This clone still has the old one. The two share no commit, so this"
    echo "  clone cannot update by git. This run changed none of your files."
    echo ""
    echo "Do NOT push this clone. Do NOT merge. Do NOT use --allow-unrelated-histories."
    echo "A push would put the old history back in public."
    echo ""
    echo "What to do next (one time):"
    echo "  1. Read the NOTICE at the top of the new VERSION.md:"
    echo "       https://github.com/$CANONICAL_SLUG/blob/main/VERSION.md"
    echo "     or in Terminal:"
    echo "       git -C \"$SEED_DIR\" show $FS_REF:VERSION.md"
    echo "  2. The simple path: quit Obsidian, move this Seed folder out of the"
    echo "     vault (keep it), install a fresh Seed in its place with the zip"
    echo "     command in the README (Step 4), then copy back your own files"
    echo "     (Vault Config.md, .env, and any Seed file you changed). Make a"
    echo "     fresh git clone in place of the zip install only if you want to"
    echo "     follow the Seed with git."
    echo "     If you use DW Save and installed from the zip: before the next save,"
    echo "     delete the line that names this Seed folder in ~/.datawizard-sync.conf."
    if [ "$LAYOUT" = "flat" ]; then
      echo "     Your Seed folder is _DataWizard/ itself (a flat clone). Move that"
      echo "     folder out. The install makes a new _DataWizard/Seed/. Your Seed"
      echo "     files (Vault Config.md, .env) go there. Your own notes and logs go"
      echo "     back into _DataWizard/. If you use auto-sync, install it again"
      echo "     from the new folder."
    fi
    echo "  3. Not sure? Ask your AI assistant to read the NOTICE with you first,"
    echo "     or open an issue: https://github.com/$CANONICAL_SLUG/issues"
    exit 3
  fi

  # Never clobber local work: a tracked-file edit normally means the user has
  # changes to keep. But a "zip-over-git collision" (an earlier zip-mode run
  # copied files over a git clone without committing) leaves the tree dirty
  # while its content is byte-identical to origin/main -- a lossless case we
  # self-heal. Untracked files (e.g. a user's Vault Config.md) are fine.
  if [ -n "$(git -C "$SEED_DIR" status --porcelain --untracked-files=no 2>/dev/null)" ]; then
    if [ "$ORIGIN_IS_CANONICAL" = true ] && [ "$AHEAD" -eq 0 ] && worktree_matches_origin; then
      # Tracked working tree already equals origin/main and no local commits
      # exist: resetting HEAD to origin/main discards nothing.
      if git -C "$SEED_DIR" reset --hard --quiet origin/main 2>/dev/null; then
        NEW_VERSION=$(grep '^seed:' "$SEED_DIR/VERSION.md" | awk '{print $2}' || echo "unknown")
        NEW_PI=$(grep '^project_instructions:' "$SEED_DIR/VERSION.md" | awk '{print $2}' || echo "unknown")
        log_entry "Self-healed a zip-over-git collision: the working tree was dirty but byte-identical to origin/main, so HEAD was reset to match (no content lost). Now at Seed $NEW_VERSION, PI $NEW_PI."
        echo ""
        echo "Seed self-healed and up to date at $SEED_DIR"
        exit 0
      fi
      log_entry "ERROR: detected a zip-over-git collision but the reset failed. Follow the recovery procedure in $RECOVERY_GUIDE (Recovering a Seed Clone, Remote-Agnostic)."
      exit 1
    fi
    if [ "$ORIGIN_IS_CANONICAL" = true ]; then
      log_entry "SKIPPED: Seed git working tree has local edits to tracked files. Commit, stash, or discard them, then sync again. If this is a stuck clone (files show as modified but are identical to the remote), follow the recovery procedure in $RECOVERY_GUIDE (Recovering a Seed Clone, Remote-Agnostic) - do not reset by hand."
    else
      log_entry "SKIPPED: Seed git working tree has local edits to tracked files, and this clone's origin is not the canonical Seed repo. Do NOT run 'git reset --hard origin/main' here - on a fork-shaped clone it can roll the Seed back to a stale state. Follow $RECOVERY_GUIDE (Recovering a Seed Clone, Remote-Agnostic)."
    fi
    exit 3
  fi

  # Skip if local commits are ahead of origin (maintainer work, or a
  # fork-shaped clone whose HEAD origin has never seen)
  if [ "$AHEAD" -gt 0 ]; then
    if [ "$ORIGIN_IS_CANONICAL" = true ]; then
      log_entry "SKIPPED: Seed git clone has $AHEAD local commit(s) ahead of origin/main. Nothing was changed. Do not push: the public Seed takes no pushes. To keep your commits and update, follow $RECOVERY_GUIDE (Recovering a Seed Clone, Remote-Agnostic)."
    else
      log_entry "SKIPPED: this clone is $AHEAD commit(s) ahead of origin/main, but origin is not the canonical Seed repo - usually a fork-shaped clone, not unpushed work ($BEHIND_CANONICAL commit(s) behind canonical). Do not push or reset; fast-forward from the canonical remote per Git Guide 7.0 (Recovering a Seed Clone, Remote-Agnostic)."
    fi
    exit 3
  fi

  if [ "$BEHIND" -eq 0 ]; then
    if [ "$ORIGIN_IS_CANONICAL" = true ]; then
      log_entry "Already current (git, Seed $OLD_VERSION, PI $OLD_PI). No update needed."
      exit 2
    fi
    if [ "$BEHIND_CANONICAL" = "0" ]; then
      log_entry "Current with canonical (git, Seed $OLD_VERSION, PI $OLD_PI). Note: origin is a fork; sync tracks it, not the canonical Seed repo."
      exit 2
    fi
    log_entry "SKIPPED: in sync with your FORK (origin), but $BEHIND_CANONICAL commit(s) behind the canonical Seed repo ($CANONICAL_SLUG). A stale fork reports current forever; this clone will not update until it syncs from canonical. Fast-forward from the canonical remote per Git Guide 7.0 (Recovering a Seed Clone, Remote-Agnostic)."
    exit 3
  fi

  if ! git -C "$SEED_DIR" merge --ff-only origin/main --quiet; then
    log_entry "ERROR: git fast-forward merge failed (divergent history?). Do not merge and do not reset by hand - follow $RECOVERY_GUIDE (Recovering a Seed Clone, Remote-Agnostic)."
    exit 1
  fi

  NEW_VERSION=$(grep '^seed:' "$SEED_DIR/VERSION.md" | awk '{print $2}' || echo "unknown")
  NEW_PI=$(grep '^project_instructions:' "$SEED_DIR/VERSION.md" | awk '{print $2}' || echo "unknown")

  log_entry "Updated via git: Seed $OLD_VERSION -> $NEW_VERSION, PI $OLD_PI -> $NEW_PI ($BEHIND commit(s))."

  if [ "$OLD_PI" != "$NEW_PI" ]; then
    log_entry "ACTION REQUIRED: PI version changed ($OLD_PI -> $NEW_PI). Re-paste Project Instructions into Claude project settings."
    echo ""
    echo "!!! PROJECT INSTRUCTIONS CHANGED !!!"
    echo "Re-paste from: $SEED_DIR/DataWizard Project Instructions.md"
  fi

  echo ""
  echo "Seed updated successfully at $SEED_DIR"
  exit 0
fi

# --- Zip mode: download from GitHub ---
echo "Downloading DataWizard Seed from GitHub..."
rm -rf "$TMP_DIR" "$TMP_ZIP"

if ! curl -sL "$REPO_URL" -o "$TMP_ZIP"; then
  log_entry "ERROR: Failed to download from GitHub. Check network connection."
  exit 1
fi

if ! unzip -qo "$TMP_ZIP" -d "$TMP_DIR"; then
  log_entry "ERROR: Failed to unzip download."
  rm -rf "$TMP_DIR" "$TMP_ZIP"
  exit 1
fi

# --- Compare versions before copying ---
NEW_VERSION=$(grep '^seed:' "$TMP_DIR/DataWizard-main/VERSION.md" | awk '{print $2}' || echo "unknown")
NEW_PI=$(grep '^project_instructions:' "$TMP_DIR/DataWizard-main/VERSION.md" | awk '{print $2}' || echo "unknown")

if [ "$FRESH_INSTALL" = false ] && [ "$OLD_VERSION" = "$NEW_VERSION" ]; then
  log_entry "Already current (Seed $OLD_VERSION, PI $OLD_PI). No update needed."
  rm -rf "$TMP_DIR" "$TMP_ZIP"
  exit 2
fi

# --- Copy to Seed directory ---
# A public copy must never carry the working-Seed marker; if one does, drop it
# so this install keeps updating.
if [ -e "$TMP_DIR/DataWizard-main/$WORKING_MARKER" ] || [ -L "$TMP_DIR/DataWizard-main/$WORKING_MARKER" ]; then
  rm -rf "$TMP_DIR/DataWizard-main/$WORKING_MARKER"
  log_entry "WARNING: the downloaded Seed carried $WORKING_MARKER; it was left out of the copy. Please report this to the Seed maintainer."
fi
# Trailing /. (not /*) so dotfiles like .gitignore are included
mkdir -p "$SEED_DIR"
cp -R "$TMP_DIR/DataWizard-main/." "$SEED_DIR/"

# --- Cleanup ---
rm -rf "$TMP_DIR" "$TMP_ZIP"

# --- Verify ---
if [ ! -f "$SEED_DIR/VERSION.md" ]; then
  log_entry "ERROR: Update appeared to succeed but VERSION.md not found. Check $SEED_DIR."
  exit 1
fi

# --- Log results ---
if [ "$FRESH_INSTALL" = true ]; then
  log_entry "Fresh install complete. Seed $NEW_VERSION, PI $NEW_PI."
  echo ""
  echo "Next steps:"
  echo "  1. Paste Project Instructions into your Claude project settings."
  echo "     Source: $SEED_DIR/DataWizard Project Instructions.md"
  echo "  2. (Recommended) Turn on daily auto-sync:"
  echo "     bash \"$SEED_DIR/update_seed.sh\" --install-autosync"
else
  log_entry "Updated: Seed $OLD_VERSION -> $NEW_VERSION, PI $OLD_PI -> $NEW_PI."

  # PI change notification
  if [ "$OLD_PI" != "$NEW_PI" ]; then
    log_entry "ACTION REQUIRED: PI version changed ($OLD_PI -> $NEW_PI). Re-paste Project Instructions into Claude project settings."
    echo ""
    echo "!!! PROJECT INSTRUCTIONS CHANGED !!!"
    echo "Re-paste from: $SEED_DIR/DataWizard Project Instructions.md"
  fi
fi

echo ""
echo "Seed updated successfully at $SEED_DIR"
}

main "$@"
