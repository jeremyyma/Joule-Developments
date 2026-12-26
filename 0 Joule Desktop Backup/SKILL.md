---
name: joule-work-backup
description: >-
  Back up and restore Joule Work app data on macOS to a local OneDrive sync folder. Use this skill when the user asks to back up Joule Work, restore from a backup, or check backup status. Trigger phrases include: "back up Joule Work", "backup my Joule data", "run a Joule backup", "restore Joule Work", "restore from backup", "recover my Joule data", "when was my last backup", "check backup status", "set up Joule backup". Also activates if the user mentions losing chat history, skills, or settings and wants to prevent it in future. Platform: macOS only.
allowed-tools: execute ls read_file write_file glob get_current_time
metadata:
  author: Jeremy Ma
  version: 2.2.0
  tags: backup restore macos onedrive data-protection disaster-recovery
  license: Apache-2.0
---


# Joule Work Backup & Restore (macOS + OneDrive)

This skill backs up and restores Joule Work app data (chat history, skills, settings, and connectors) to a local OneDrive sync folder on macOS.

> **Connector export note:** Joule's database is AES-256 encrypted. The full backup protects all data for restore. The connector export produces a `connectors.md` template — fill it in once and future backups carry it forward.

> **Sandbox note:** The macOS sandbox permanently blocks the `execute` tool from accessing `~/Library/`. Backup and restore operations use double-clickable `.command` files instead. Status checks work fully inside Joule Work using native tools.

---

## Step 0 — Determine Intent

If the user's message does not already make the intent clear, ask:
> "Would you like to **back up** your data, **restore** from a previous backup, or **check backup status**?"

---

## BACKUP FLOW

Backup runs via the `joule-backup.command` file (double-clickable in Finder). The skill's role is to guide the user and verify the result.

### B1 — Find the OneDrive sync folder

Use `glob` (native tool) to find OneDrive folders:
- `glob(pattern="OneDrive*", path="/Users/<username>")` and
- `glob(pattern="OneDrive*", path="/Users/<username>/Library/CloudStorage")`

Make both calls in a **single message** (parallel).

### B2 — Prompt for backup target folder (every time)

ALWAYS ask — never assume from previous sessions:
> "Where should I save this backup? Default: `<OneDrive>/JouleWork-Backup/`"

Wait for the user to confirm or provide a custom path.

### B3 — Check last backup status

Use `read_file` on `<backup-destination>/backup-metadata.json` (native tool).

### B4 — Direct user to run backup

Use `glob` to locate `joule-backup.command` under the Joule Work skills directory:
`/Users/<username>/Library/Application Support/com.sap.joule-desktop/skills/`.
If no launcher is found, tell the user to reinstall the complete skill package; do not
claim the backup has started.

Tell the user:
> **Double-click `joule-backup.command` in Finder** to run the backup:
> ```
> <path to joule-backup.command>
> ```
> It will prompt you to confirm the backup folder, run the full backup, and show a summary.
> Come back here after it finishes and I'll verify the new snapshot.

### B5 — Verify after backup

When the user returns, use `read_file` on `backup-metadata.json` and `ls` on the backup folder to confirm the new snapshot was created. Report the result.

---

## RESTORE FLOW

> **Warning:** A successful restore replaces your current Joule Work data, and this
> skill removes the previous data after the restored snapshot is copied successfully.
> The launcher stages the snapshot first and attempts to roll back the previous data
> if copying the snapshot fails. Do not proceed unless you have selected the intended
> snapshot and typed `CONFIRM`.

### R1 — Locate backups

Use `ls` (native tool) to list the backup destination. Present a numbered list of snapshots (most recent first).

### R2 — Select and confirm

Ask: "Which backup would you like to restore? (number)"

After selection:
> **You are about to restore from:** `YYYY-MM-DD_HHMMSS`
>
> This will **replace ALL current Joule Work data** with the backup.
>
> Type **CONFIRM** to proceed.

Do NOT proceed without `CONFIRM`.

### R3 — Generate the restore launcher

Use `write_file` to create `~/Desktop/joule-restore.command` with this content (replace `SNAPSHOT_PATH` with the selected snapshot's full `app-data/` path, encoded as a shell-safe single-quoted string. For paths containing a single quote, escape it using the standard `'\''` shell sequence. Never insert an unquoted path into executable shell code):

```bash
#!/bin/bash
set -u
echo ""
echo "============================================"
echo "  Joule Work Restore"
echo "============================================"
echo ""

APP_DATA_PARENT="$HOME/Library/Application Support"
APP_DATA="$HOME/Library/Application Support/com.sap.joule-desktop"
SOURCE='SNAPSHOT_PATH'

if [ ! -d "$SOURCE" ] || [ -z "$(find "$SOURCE" -mindepth 1 -print -quit 2>/dev/null)" ]; then
  echo "ERROR: Backup snapshot is missing or empty: $SOURCE"
  read -p "Press Enter to close..."
  exit 1
fi

# --- Stage and verify the backup before touching current data ---
echo "Staging restore files..."
mkdir -p "$APP_DATA_PARENT"
STAGING="$(mktemp -d "$APP_DATA_PARENT/.joule-restore.XXXXXX")" || {
  echo "ERROR: Could not create a staging directory."
  read -p "Press Enter to close..."
  exit 1
}
if ! mkdir "$STAGING/new-data"; then
  echo "ERROR: Could not prepare the staging directory. Current Joule Work data was not changed."
  rm -rf "$STAGING"
  read -p "Press Enter to close..."
  exit 1
fi
if ! cp -R "$SOURCE/." "$STAGING/new-data/"; then
  echo "ERROR: Failed to stage the backup. Current Joule Work data was not changed."
  rm -rf "$STAGING"
  read -p "Press Enter to close..."
  exit 1
fi
echo "  Done."

# --- Confirm Joule is not running ---
if pgrep -f "Joule Work" > /dev/null 2>&1; then
  echo ""
  echo "Joule Work is still running. Quitting now..."
  osascript -e 'quit app "Joule Work"' 2>/dev/null
  sleep 3
fi

# --- Preserve current data until the staged restore succeeds ---
HAD_CURRENT_DATA=false
if [ -e "$APP_DATA" ]; then
  if ! mv "$APP_DATA" "$STAGING/original-data"; then
    echo "ERROR: Could not move current app data aside. Nothing was restored."
    rm -rf "$STAGING"
    read -p "Press Enter to close..."
    exit 1
  fi
  HAD_CURRENT_DATA=true
fi

echo "Restoring app data..."
if ! mkdir "$APP_DATA" || ! cp -R "$STAGING/new-data/." "$APP_DATA/"; then
  echo "ERROR: Restore failed. Attempting to put the previous app data back."
  rm -rf "$APP_DATA"
  if [ "$HAD_CURRENT_DATA" = true ]; then
    if mv "$STAGING/original-data" "$APP_DATA"; then
      echo "Previous app data was restored."
    else
      echo "ERROR: Automatic rollback failed."
      echo "Your previous app data is preserved at: $STAGING/original-data"
      read -p "Press Enter to close..."
      exit 1
    fi
  fi
  rm -rf "$STAGING"
  read -p "Press Enter to close..."
  exit 1
fi

# A successful restore intentionally replaces the previous app data.
rm -rf "$STAGING"
echo "  Done."

# --- Relaunch ---
echo ""
echo "============================================"
echo "  Restore Complete!"
echo "============================================"
echo ""
echo "  1) Close this window"
echo "  2) Relaunch Joule Work and close"
echo ""
read -p "Choose (1 or 2): " CHOICE

if [ "$CHOICE" = "2" ]; then
  echo "Relaunching Joule Work..."
  sleep 2
  open "/Applications/Joule Work.app"
fi
```

### R4 — Instruct the user

> **To complete the restore:**
>
> 1. **Quit Joule Work** — press Cmd+Q
> 2. **Double-click** `joule-restore.command` on your Desktop
> 3. Wait for "Restore Complete!" — choose option 2 to relaunch Joule Work
> 4. After relaunching, start a new conversation and say **"continue restore"** to set up connectors

### R5 — Guided connector re-entry

Use `read_file` on `connectors.md` from the snapshot folder.

If it contains filled-in rows, walk through each connector:

> **Connector [N of TOTAL]: [NAME]**
> - URL: `[URL]`
> - Auth type: `[AUTH_TYPE]`
>
> To re-add: **Extensions** → **Connectors** → **New** → **Add Connector** → enter Name and URL → **Add**.
>
> Done? (yes / skip)

If `connectors.md` is empty or missing:
> "No connector list was saved. Check Extensions → Connectors — your connectors may already be restored from the database backup."

### R6 — Cleanup

> **Restore complete.** The `joule-restore.command` file on your Desktop can be deleted.

---

## BACKUP STATUS CHECK

This flow uses only native tools (`read_file`, `ls`, `glob`) — works in any conversation.

1. Use `glob` to find OneDrive, then check `<OneDrive>/JouleWork-Backup/`.
2. Use `read_file` on `backup-metadata.json`.
3. Use `ls` to list snapshot folders.
4. Report:
   - Last backup date/time and days since
   - Current (< 7 days) or overdue (>= 7 days)
   - Two most recent snapshot dates
   - Full path to backup folder
   - Reminder if overdue
