#!/bin/bash
# ============================================================
# Joule Work Backup — macOS + OneDrive
# Double-click this file in Finder to run a backup.
# v2.1.1
# ============================================================

APP_DATA="$HOME/Library/Application Support/com.sap.joule-desktop"
SKILL_DIR="$HOME/Library/Application Support/com.sap.joule-desktop/skills/a9d40211-e144-4a20-8df8-2faab5ccfab4"

echo ""
echo "============================================"
echo "  Joule Work Backup"
echo "============================================"
echo ""

# --- Check app data exists ---
if [ ! -d "$APP_DATA" ]; then
  echo "ERROR: Joule Work app data not found at: $APP_DATA"
  read -p "Press Enter to close..."
  exit 1
fi

# --- Find OneDrive folder ---
ONEDRIVE=""
for dir in "$HOME/OneDrive - SAP SE" "$HOME/OneDrive" "$HOME"/Library/CloudStorage/OneDrive*; do
  if [ -d "$dir" ]; then
    ONEDRIVE="$dir"
    break
  fi
done

if [ -z "$ONEDRIVE" ]; then
  echo "ERROR: No OneDrive folder found."
  echo "Make sure the OneDrive desktop app is installed and signed in."
  read -p "Press Enter to close..."
  exit 1
fi

echo "OneDrive: $ONEDRIVE"

# --- Prompt for backup folder ---
DEFAULT_BACKUP="$ONEDRIVE/JouleWork-Backup"
echo ""
echo "Default backup folder: $DEFAULT_BACKUP"
read -p "Press Enter to use default, or type a custom path: " CUSTOM_PATH

if [ -n "$CUSTOM_PATH" ]; then
  BACKUP_ROOT="$CUSTOM_PATH"
else
  BACKUP_ROOT="$DEFAULT_BACKUP"
fi

TIMESTAMP=$(date +"%Y-%m-%d_%H%M%S")
SNAPSHOT="$BACKUP_ROOT/$TIMESTAMP"
METADATA="$BACKUP_ROOT/backup-metadata.json"

# --- Check last backup ---
if [ -f "$METADATA" ]; then
  python3 -c "
import json, datetime
with open('$METADATA') as f:
    data = json.load(f)
last = data.get('last_backup', '')
if last:
    dt = datetime.datetime.fromisoformat(last)
    days = (datetime.datetime.now() - dt).days
    print(f'  Last backup: {last} ({days} days ago)')
    if days >= 7:
        print('  WARNING: Backup is overdue (7+ days).')
    else:
        print('  Status: Current')
" 2>/dev/null || echo "  Could not read metadata."
else
  echo "  No previous backup found — this is your first backup."
fi

echo ""
echo "Destination: $SNAPSHOT"
echo ""

# --- Create snapshot ---
mkdir -p "$SNAPSHOT/app-data"

# --- Copy app data ---
echo "Copying app data..."
rsync -a \
  --exclude='tmp/' \
  --exclude='SingletonSocket' \
  --exclude='SingletonCookie' \
  --exclude='SingletonLock' \
  --exclude='*.lock' \
  --exclude='lockfile' \
  --exclude='GPUCache/' \
  --exclude='Cache/' \
  --exclude='Code Cache/' \
  --exclude='DawnGraphiteCache/' \
  --exclude='DawnWebGPUCache/' \
  --exclude='GrShaderCache/' \
  --exclude='ShaderCache/' \
  "$APP_DATA/" "$SNAPSHOT/app-data/"
echo "  Done."

# --- Export connectors ---
echo "Exporting connector list..."
if [ -f "$SKILL_DIR/scripts/export-connectors.py" ]; then
  python3 "$SKILL_DIR/scripts/export-connectors.py" "$SNAPSHOT" "$BACKUP_ROOT"
else
  echo "  Connector export script not found. Skipping."
  echo "  (Full backup still contains all connector data.)"
fi

# --- Write metadata ---
echo "Writing backup metadata..."
python3 -c "
import json, datetime
metadata = {
    'last_backup': datetime.datetime.now().isoformat(),
    'latest_snapshot': '$TIMESTAMP',
    'app_data_source': '$APP_DATA'
}
with open('$METADATA', 'w') as f:
    json.dump(metadata, f, indent=2)
print('  Done.')
"

# --- Summary ---
NEXT_DUE=$(python3 -c "import datetime; print((datetime.datetime.now() + datetime.timedelta(days=7)).strftime('%Y-%m-%d'))" 2>/dev/null)
echo ""
echo "============================================"
echo "  Backup Complete"
echo "============================================"
echo "  Snapshot : $TIMESTAMP"
echo "  Location : $SNAPSHOT"
echo "  OneDrive : Syncing automatically"
echo "  Next due : $NEXT_DUE"
echo "============================================"
echo ""
read -p "Press Enter to close this window..."
