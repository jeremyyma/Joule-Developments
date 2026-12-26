#!/usr/bin/env python3
"""
Joule Work Connector Exporter

Joule's main database is AES-256 encrypted and cannot be read directly.
This script instead:
  1. Looks for a connectors.md from a previous backup snapshot and carries
     it forward (so the user only has to document connectors once).
  2. If none is found, generates a clean manual-entry template.

Usage:
  python3 export-connectors.py <snapshot_dir> [backup_root]

  snapshot_dir  - the timestamped folder for this backup (output goes here)
  backup_root   - optional: root of all backups, used to find previous
                  connectors.md to carry forward
"""

import json
import pathlib
import sys
import datetime
import shutil


TEMPLATE_NOTE = (
    "Joule Work's database is encrypted (AES-256), so connector data cannot "
    "be extracted automatically. Fill in your connectors below once — future "
    "backups will carry this file forward automatically."
)


def find_previous_connectors_md(backup_root):
    """
    Search all snapshot folders (sorted newest first) for a connectors.md
    that has been filled in (i.e. contains at least one real table row).
    Returns the Path if found, else None.
    """
    root = pathlib.Path(backup_root)
    if not root.exists():
        return None

    snapshots = sorted(
        [d for d in root.iterdir() if d.is_dir() and d.name[0].isdigit()],
        reverse=True  # newest first
    )

    for snapshot in snapshots:
        candidate = snapshot / "connectors.md"
        if candidate.exists():
            text = candidate.read_text(errors="replace")
            # Check if the user has filled it in (more than the template placeholder)
            if "(add connector" not in text and "|" in text:
                lines = [l for l in text.splitlines() if l.strip().startswith("|")]
                # Need at least 3 lines: header, separator, and one real data row
                data_rows = [l for l in lines if "---" not in l and "Name" not in l and "add connector" not in l]
                if data_rows:
                    return candidate
    return None


def write_template(md_path, carried_from=None):
    with open(md_path, "w") as f:
        f.write("# Joule Work — Connector Backup\n\n")
        if carried_from:
            f.write(f"> Carried forward from previous backup: `{carried_from}`\n\n")
        else:
            f.write(f"> {TEMPLATE_NOTE}\n\n")
            f.write("## How to fill this in\n\n")
            f.write("1. Open Joule Work → Extensions (bottom of left nav) → Connectors tab\n")
            f.write("2. For each connector, note the Name and URL shown in the list\n")
            f.write("3. Edit this file and add a row per connector\n\n")
        f.write("| Name | URL | Auth Type | Notes |\n")
        f.write("|------|-----|-----------|-------|\n")
        if not carried_from:
            f.write("| (connector name) | (https://...) | (none / bearer / oauth2) | |\n")


def write_json(json_path, connectors, note, carried_from=None):
    payload = {
        "exported_at": datetime.datetime.now().isoformat(),
        "source": "manual" if not carried_from else f"carried_from:{carried_from}",
        "note": note,
        "connectors": connectors
    }
    with open(json_path, "w") as f:
        json.dump(payload, f, indent=2)


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 export-connectors.py <snapshot_dir> [backup_root]")
        sys.exit(1)

    snapshot_dir = pathlib.Path(sys.argv[1])
    snapshot_dir.mkdir(parents=True, exist_ok=True)

    backup_root = sys.argv[2] if len(sys.argv) > 2 else None

    md_path = snapshot_dir / "connectors.md"
    json_path = snapshot_dir / "connectors.json"

    # --- Try to carry forward a filled-in connectors.md from a previous backup ---
    previous_md = find_previous_connectors_md(backup_root) if backup_root else None

    if previous_md:
        shutil.copy2(str(previous_md), str(md_path))
        # Rebuild JSON as an empty shell (actual data lives in the .md)
        write_json(json_path, [], "Connector list carried forward from previous backup. See connectors.md.", str(previous_md))
        print(f"CARRIED: Connector list copied from {previous_md.parent.name}/connectors.md")
    else:
        write_template(md_path)
        write_json(json_path, [], "Database is AES-256 encrypted. Fill in connectors.md manually.")
        print("ACTION REQUIRED: Connector list needs to be documented manually.")
        print("  Open: " + str(md_path))
        print("  Fill in your connector names and URLs from Extensions -> Connectors.")
        print("  Future backups will carry this file forward automatically.")


if __name__ == "__main__":
    main()
