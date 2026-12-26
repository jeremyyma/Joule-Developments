#!/bin/bash
# Run this once to copy the screenshot assets from the skill directory.
# After running, you can delete this script.

SKILL_DIR="$HOME/Library/Application Support/com.sap.joule-desktop/skills/a9d40211-e144-4a20-8df8-2faab5ccfab4"
TARGET_DIR="$(dirname "$0")/assets"

mkdir -p "$TARGET_DIR"

cp "$SKILL_DIR/assets/backup-terminal-output.png" "$TARGET_DIR/"
cp "$SKILL_DIR/assets/restore-terminal-output.png" "$TARGET_DIR/"

echo "Done. Copied 2 screenshots to $TARGET_DIR/"
echo "You can now delete this script: rm \"$0\""
