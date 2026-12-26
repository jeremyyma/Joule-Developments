# Joule Work Backup & Restore

macOS Joule Work skill and companion launcher for backing up app data to a local OneDrive sync folder and restoring a selected snapshot.

## Contents

- `SKILL.md` — assistant instructions for backup, restore, and status checks.
- `joule-backup.command` — interactive backup launcher for Finder or Terminal.
- `scripts/export-connectors.py` — creates a connector inventory template and carries a completed template forward.
- `assets/` — example backup and restore terminal output.

## Requirements and safety

- macOS, Joule Work Desktop, and a signed-in OneDrive sync client.
- The backup contains Joule Work app data, including encrypted database content that may include sensitive information. Keep the backup destination protected and do not share snapshots publicly.
- Backup and restore launchers access the Joule Work application-support directory. Review the destination before confirming the backup.
- Restore replaces the current Joule Work data after the user selects a snapshot and types `CONFIRM`. The launcher rejects missing or empty snapshots, stages the snapshot, and attempts to roll back the current data if copying fails. After a successful restore, the prior app data is removed.
- Connector credentials are not exported as readable text. They remain in the encrypted app-data backup and may require re-authentication after restore.

## Use

Install `SKILL.md` in Joule Work, then follow its prompts. The companion launcher and `scripts/` directory must remain together; the launcher locates the connector-export script relative to itself. For manual installation, use the [versioned ZIP](../../0%20Joule%20Desktop%20Backup/joule-work-backup-2.2.0.zip).

## License

Copyright 2026 Jeremy Ma. Licensed under the Apache License, Version 2.0. See [LICENSE](./LICENSE).
