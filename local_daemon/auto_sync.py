#!/usr/bin/env python3
"""
Local Auto-Sync Daemon for VOLP Cloud Submitter (Windows Edition)
=================================================================
Watches your Documents assignment folders (Data Structures, DBMS, LDM)
using periodic file scanning.

Whenever you save or modify a completed .docx file locally:
1. Copies it to ~/Projects/volp-automation/cloud_submitter/assignments/
2. Commits and git pushes it to your GitHub cloud submitter repo automatically!
3. Sends a Windows toast notification confirming it is synced to the cloud.

Usage:
    python auto_sync.py           # Run as continuous daemon (polls every 10s)
    python auto_sync.py --once    # Run a single sync pass and exit (for Task Scheduler)
"""

import os
import sys
import io
import time
import shutil
import signal
import subprocess
import argparse
from pathlib import Path

# Fix Windows terminal encoding for emoji output
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

REPO_DIR = Path(__file__).resolve().parent.parent
ASSIGNMENTS_DEST = REPO_DIR / "cloud_submitter" / "assignments"
ASSIGNMENTS_DEST.mkdir(parents=True, exist_ok=True)

DOCUMENTS_BASE = Path.home() / "Documents"

WATCH_FOLDERS = [
    Path(r"C:\Users\aryan gupta\OneDrive\Desktop\assignments"),
    Path.home() / "OneDrive" / "Desktop" / "assignments",
    Path.home() / "Desktop" / "assignments",
    DOCUMENTS_BASE / "DATA STRUCTURES-I Assignments",
    DOCUMENTS_BASE / "DATABASE MANAGEMENT SYSTEMS Assignments",
    DOCUMENTS_BASE / "LOGID DESIGN & MICROPROCESSORS Assignments",
    DOCUMENTS_BASE / "LDM Lab Assignments",
    DOCUMENTS_BASE / "LOGIC DESIGN & MICROPROCESSORS Assignments",
    DOCUMENTS_BASE / "Data Structures",
    DOCUMENTS_BASE / "DBMS",
    DOCUMENTS_BASE / "LDM",
]

# Supported assignment extensions
SUPPORTED_EXTENSIONS = [".docx", ".pdf"]

# --- Windows Toast Notification ---
def notify(title, message):
    """Send a Windows 10/11 toast notification (falls back to print if unavailable)."""
    try:
        from win10toast import ToastNotifier
        toaster = ToastNotifier()
        toaster.show_toast(title, message, duration=5, threaded=True)
    except ImportError:
        # Fallback: use PowerShell BurntToast or simple print
        try:
            ps_cmd = (
                f'[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, '
                f'ContentType = WindowsRuntime] > $null; '
                f'$template = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent(0); '
                f'$text = $template.GetElementsByTagName("text"); '
                f'$text.Item(0).AppendChild($template.CreateTextNode("{title} - {message}")) > $null; '
                f'$toast = [Windows.UI.Notifications.ToastNotification]::new($template); '
                f'[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier("VOLP Sync").Show($toast)'
            )
            subprocess.run(["powershell", "-Command", ps_cmd],
                           capture_output=True, timeout=10)
        except Exception:
            pass
    except Exception:
        pass
    # Always print to console as well
    print(f"  🔔 {title}: {message}")


def git_push_file(file_name):
    """Stage, commit, and push the synced file to GitHub."""
    try:
        subprocess.run(["git", "add", "."], cwd=REPO_DIR, check=True,
                        capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
        # Check if there are changes to commit
        status = subprocess.run(["git", "status", "--porcelain"], cwd=REPO_DIR,
                                capture_output=True, text=True,
                                creationflags=subprocess.CREATE_NO_WINDOW)
        if status.stdout.strip():
            subprocess.run(["git", "commit", "-m", f"Auto-synced {file_name}"],
                           cwd=REPO_DIR, check=True, capture_output=True,
                           creationflags=subprocess.CREATE_NO_WINDOW)
            subprocess.run(["git", "push", "origin", "HEAD"], cwd=REPO_DIR,
                           check=True, capture_output=True,
                           creationflags=subprocess.CREATE_NO_WINDOW)
            print(f"☁️ Successfully auto-pushed {file_name} to GitHub cloud!")
            notify("☁️ Synced to Cloud", f"{file_name} is now backed up and ready for auto-submission.")
    except Exception as e:
        print(f"❌ Git push error: {e}")


def sync_once():
    """Scan all watched folders for new/modified assignment files and sync them."""
    synced_any = False
    seen_folders = set()

    for folder in WATCH_FOLDERS:
        resolved_folder = folder.resolve() if folder.exists() else folder
        if not folder.exists() or resolved_folder in seen_folders:
            continue
        seen_folders.add(resolved_folder)

        for ext in SUPPORTED_EXTENSIONS:
            for file_path in folder.rglob(f"*{ext}"):
                # Ignore temporary Word lock files and templates
                if file_path.name.startswith("~$") or "Template" in file_path.name:
                    continue

                dest_file = ASSIGNMENTS_DEST / file_path.name

                # If new file or modified since last sync
                if not dest_file.exists() or file_path.stat().st_mtime > dest_file.stat().st_mtime:
                    print(f"🔄 Detected updated assignment: {file_path.name}")
                    shutil.copy2(file_path, dest_file)
                    git_push_file(file_path.name)
                    synced_any = True
    return synced_any


# --- Graceful Shutdown ---
_running = True

def _signal_handler(sig, frame):
    global _running
    print("\n⏹️ Shutting down VOLP Auto-Sync...")
    _running = False

signal.signal(signal.SIGINT, _signal_handler)
signal.signal(signal.SIGTERM, _signal_handler)


def main():
    parser = argparse.ArgumentParser(description="VOLP Local Auto-Sync Daemon (Windows)")
    parser.add_argument("--once", action="store_true",
                        help="Run a single sync pass and exit (useful for Task Scheduler)")
    args = parser.parse_args()

    if args.once:
        print("🔄 VOLP Auto-Sync: Running single pass...")
        synced = sync_once()
        print("✅ Sync pass complete." + (" Files synced!" if synced else " No new changes."))
        return

    print("🚀 VOLP Local Auto-Sync Daemon active (Windows)...")
    active = [f.name for f in WATCH_FOLDERS if f.exists()]
    print(f"👀 Watching {len(active)} local folder(s): {active}")
    if not active:
        print("⚠️ None of the watched folders exist yet. Create them in Documents and they'll be picked up automatically.")

    while _running:
        try:
            sync_once()
        except Exception as e:
            print(f"Error in sync loop: {e}")
        time.sleep(10)  # Checks every 10 seconds silently

    print("👋 VOLP Auto-Sync stopped.")


if __name__ == "__main__":
    main()
