#!/bin/bash
set -Ee
trap 'status=$?; echo; echo "ERROR: Backup failed (exit $status)."; read -p "Press Enter to close..."; exit "$status"' ERR

# ============================================================
# Joule Work Backup — macOS + OneDrive
# Double-click this file in Finder to run a backup.
# v2.2.0
# ============================================================

APP_DATA="$HOME/Library/Application Support/com.sap.joule-desktop"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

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

BASE_TIMESTAMP=$(date +"%Y-%m-%d_%H%M%S")
TIMESTAMP="$BASE_TIMESTAMP"
COUNTER=1
while [ -e "$BACKUP_ROOT/$TIMESTAMP" ]; do
  printf -v SUFFIX '%06d' "$COUNTER"
  TIMESTAMP="${BASE_TIMESTAMP}_${SUFFIX}"
  COUNTER=$((COUNTER + 1))
done
SNAPSHOT="$BACKUP_ROOT/$TIMESTAMP"
METADATA="$BACKUP_ROOT/backup-metadata.json"

# --- Check last backup ---
if [ -f "$METADATA" ]; then
  python3 - "$METADATA" <<'PY' || echo "  Could not read metadata."
import json, datetime
import sys

with open(sys.argv[1]) as f:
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
PY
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
if [ -f "$SCRIPT_DIR/scripts/export-connectors.py" ]; then
  python3 "$SCRIPT_DIR/scripts/export-connectors.py" "$SNAPSHOT" "$BACKUP_ROOT"
else
  echo "  Connector export script not found. Skipping."
  echo "  (Full backup still contains all connector data.)"
fi

# --- Write metadata ---
echo "Writing backup metadata..."
python3 - "$METADATA" "$TIMESTAMP" "$APP_DATA" <<'PY'
import json, datetime
import sys

metadata_path, timestamp, app_data = sys.argv[1:]
metadata = {
    'last_backup': datetime.datetime.now().isoformat(),
    'latest_snapshot': timestamp,
    'app_data_source': app_data
}
with open(metadata_path, 'w') as f:
    json.dump(metadata, f, indent=2)
print('  Done.')
PY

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
