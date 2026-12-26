# Joule Work Backup & Restore

**Platform:** macOS only
**Version:** 2.1.1
**Author:** Jeremy Ma

---

## Overview

This skill provides automated backup and restore for Joule Work desktop app data on macOS. It protects your chat history, custom skills, personal settings, and connector configurations by syncing them to a local OneDrive folder — giving you cloud-backed protection with zero manual effort.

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

### Option A — Install from Joule Work
1. Download the `.zip` from this repository
2. Open Joule Work → **Extensions** → **Skills** → **New** → **Add Skill** → **Upload**
3. Select the `.zip` file

### Option B — Install via chat
1. Download the `.zip` from this repository
2. In Joule Work, say: *"Install a skill"* and attach the `.zip` file

### Option C — Install from SAP Skill Library
1. Open Joule Work → **Extensions** → **Discover Extensions** → **Skills**
2. Search for "Joule Work Backup"
3. Click **Add to Joule Work**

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
6. Writes `backup-metadata.json` with timestamp
7. Shows summary with next due date

### Restore

1. In Joule Work, say *"restore Joule Work from backup"*
2. Skill lists available snapshots — you pick one and type CONFIRM
3. Skill generates `joule-restore.command` on your Desktop
4. Quit Joule Work → double-click the restore file
5. Script auto-quits Joule if still running, restores data, and shows next steps
6. Relaunch Joule Work — if connectors need re-auth, go to Extensions > Connectors > Reconnect

## Runtime Output

The screenshots below show the terminal output produced by the backup and restore workflows.

### Backup

![Backup runtime output](assets/backup-terminal-output.png)
*Shows OneDrive detection, last backup status, the `rsync` copy, connector carry-forward, and completion summary.*

### Restore

![Restore runtime output](assets/restore-terminal-output.png)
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

Internal SAP use.
