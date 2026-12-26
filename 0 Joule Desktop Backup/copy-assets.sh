#!/bin/bash
# Run this once to copy the screenshot assets from the skill directory.
# After running, you can delete this script.

SKILLS_DIR="$HOME/Library/Application Support/com.sap.joule-desktop/skills"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SOURCE_ASSETS=""

for candidate in "$SKILLS_DIR"/*/assets; do
  if [ -f "$candidate/backup-terminal-output.png" ] && [ -f "$candidate/restore-terminal-output.png" ]; then
    SOURCE_ASSETS="$candidate"
    break
  fi
done

if [ -z "$SOURCE_ASSETS" ]; then
  echo "ERROR: Could not find the backup screenshots in an installed Joule Work skill."
  exit 1
fi

TARGET_DIR="$SCRIPT_DIR/assets"

mkdir -p "$TARGET_DIR"

cp "$SOURCE_ASSETS/backup-terminal-output.png" "$TARGET_DIR/"
cp "$SOURCE_ASSETS/restore-terminal-output.png" "$TARGET_DIR/"

echo "Done. Copied 2 screenshots to $TARGET_DIR/"
echo "You can now delete this script: rm \"$0\""
