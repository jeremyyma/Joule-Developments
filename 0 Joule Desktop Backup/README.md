# Joule Work Backup & Restore

**Platform:** macOS only
**Version:** 2.2.0
**Author:** Jeremy Ma

---

## Overview

This skill provides guided backup and restore for Joule Work desktop app data on macOS. It protects your chat history, custom skills, personal settings, and connector configurations by copying them to a local OneDrive sync folder.

The installable, self-contained skill package is in [`skills/joule-work-backup/`](../skills/joule-work-backup/).

## What Gets Backed Up

| Data | Included | Storage |
|------|----------|--------|
| Chat history | Yes | Encrypted SQLite database |
| Custom skills (SKILL.md, scripts, assets) | Yes | Full directory tree |
| Personal instructions & settings | Yes | Encrypted database |
| Connector definitions (name, URL, auth type) | Yes | Encrypted database + human-readable `connectors.md` |
| Connector credentials (tokens, secrets) | Yes* | In encrypted database (*may require re-auth after restore) |
| Spaces and cards | Yes | Encrypted database |

## Prerequisites

- **macOS** (tested on macOS Ventura and later)
- **OneDrive desktop sync app** installed and signed in (creates a local sync folder on your Mac)
- **Joule Work** desktop app installed

## Installation

### Install manually

1. Download [`joule-work-backup-2.2.0.zip`](./joule-work-backup-2.2.0.zip).
2. In Joule Work, open **Extensions** → **Skills** → **New** → **Add Skill** → **Upload**.
3. Select the ZIP. Keep the companion launcher, `scripts/`, and `assets/` together when installing.

### SAP Skills Library

The repository includes a library-shaped package at [`skills/joule-work-backup/`](../skills/joule-work-backup/). It is prepared for library review; the skill will be available from the catalog only after maintainer approval.

## How It Works

### Architecture

Joule Work stores all app data in an **AES-256 encrypted SQLite database** at:
```
~/Library/Application Support/com.sap.joule-desktop/
```

The backup copies this entire directory (excluding runtime-only files) to a timestamped snapshot folder inside your OneDrive sync folder:
```
~/OneDrive - SAP SE/JouleWork-Backup/YYYY-MM-DD_HHMMSS/
```

OneDrive then syncs this to the cloud automatically — no additional configuration needed.

### Backup

1. **Double-click** `joule-backup.command` in Finder (or run from Terminal)
2. Script prompts for backup target folder (default: `OneDrive/JouleWork-Backup/`)
3. Checks last backup date — warns if overdue (7+ days)
4. Uses `rsync` to copy app data, excluding runtime files
5. Runs connector export script (carries forward `connectors.md` from previous backups)
6. Writes `backup-metadata.json` after the copy and connector export complete
7. Shows summary with next due date; reports an error instead of success if a required step fails

### Restore

1. In Joule Work, say *"restore Joule Work from backup"*
2. Skill lists available snapshots — you pick one and type CONFIRM
3. Skill generates `joule-restore.command` on your Desktop
4. Quit Joule Work → double-click the restore file
5. Script auto-quits Joule if still running, restores data, and shows next steps
6. Relaunch Joule Work — if connectors need re-auth, go to Extensions > Connectors > Reconnect

The restore launcher rejects missing or empty snapshots, stages the selected snapshot before changing current app data, and attempts to roll back if copying fails. A successful restore replaces the current data; the previous copy is removed after success. Confirm the selected snapshot carefully.

## Runtime Output

Screenshots are shown at 38% width; click any image to open the full-size version.

### Triggering from Joule Work

<a href="assets/Joule%20Work%20Backup%20Command.jpg"><img src="assets/Joule%20Work%20Backup%20Command.jpg" width="38%" alt="Joule Work backup command"></a>

*Backup command triggered from a Joule Work conversation.*

<a href="assets/Joule%20Work%20Backup%20Records.jpg"><img src="assets/Joule%20Work%20Backup%20Records.jpg" width="38%" alt="Joule Work backup records"></a>

*Backup records (last backup status) reported back in Joule Work.*

<a href="assets/Joule%20Work%20Restore%20Command.jpg"><img src="assets/Joule%20Work%20Restore%20Command.jpg" width="38%" alt="Joule Work restore command"></a>

*Restore command triggered from a Joule Work conversation.*

### Backup

<a href="assets/backup-terminal-output.png"><img src="assets/backup-terminal-output.png" width="38%" alt="Backup runtime output"></a>

*Shows OneDrive detection, last backup status, the `rsync` copy, connector carry-forward, and completion summary.*

### Restore

<a href="assets/restore-terminal-output.png"><img src="assets/restore-terminal-output.png" width="38%" alt="Restore runtime output"></a>

*Shows app data replacement, completion confirmation, and next steps for reconnecting connectors.*

### Status Check

Say *"when was my last backup?"* in any Joule Work conversation. The skill reads the metadata file using native tools — no folder change or Terminal needed.

## Technical Notes

### macOS Sandbox Limitation

Joule Work's terminal sandbox (`sandbox-exec`) permanently blocks the `execute` tool from accessing `~/Library/`. This is a hardcoded macOS security boundary. As a result:

- **Backup** runs via a `.command` file (double-clickable in Finder)
- **Restore** runs via a generated `.command` file on the Desktop
- **Status checks** work fully inside Joule Work (native `read_file`/`ls` tools are not sandbox-restricted)

### Encrypted Database

Joule Work's main database (`data/joule.db`) is encrypted with AES-256 (key stored in macOS Keychain). Standard `sqlite3` cannot read it. The backup copies the encrypted file as-is — no decryption needed. On restore, the full binary is copied back and Joule Work decrypts it using the keychain.

### File Exclusions

The following are excluded from backups (runtime-only, regenerated on launch):

| Excluded | Reason |
|----------|--------|
| `tmp/` | Temporary files |
| `SingletonSocket` | Unix domain socket (cannot be copied) |
| `SingletonCookie`, `SingletonLock` | Transient Electron lock files |
| `*.lock` | Runtime lock files |
| `GPUCache/`, `Cache/`, `Code Cache/` | GPU and code caches |
| `DawnGraphiteCache/`, `DawnWebGPUCache/` | Graphics caches |
| `GrShaderCache/`, `ShaderCache/` | Shader caches |

## Repository Contents

| File | Purpose |
|------|---------|
| `SKILL.md` | Main skill instructions for Joule |
| `README.md` | This documentation |
| `joule-backup.command` | Double-clickable backup launcher for macOS |
| `scripts/export-connectors.py` | Connector list export with carry-forward logic |
| `assets/backup-terminal-output.png` | Screenshot of backup execution |
| `assets/restore-terminal-output.png` | Screenshot of restore execution |
| `joule-work-backup-2.2.0.zip` | Versioned manual-install package |
| `LICENSE` | Apache License 2.0 |
| `../skills/joule-work-backup/` | Self-contained package for skills-library discovery |

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "Operation not permitted" during backup | Run via the `.command` file, not inside Joule Work |
| `SingletonSocket` copy errors | Update to v2.0+ which uses `rsync` with exclusions |
| Connector export shows "ACTION REQUIRED" | One-time only — fill in `connectors.md`, future backups carry it forward |
| Restore relaunch doesn't work | Ensure `/Applications/Joule Work.app` exists; try `open "/Applications/Joule Work.app"` manually |
| .command file won't open on double-click | Right-click → Open, or run `chmod +x <file>` in Terminal |
| Connectors need re-auth after restore | Go to Extensions > Connectors > click Reconnect on each |

## License

Copyright 2026 Jeremy Ma. Licensed under the Apache License, Version 2.0. See [LICENSE](./LICENSE).
