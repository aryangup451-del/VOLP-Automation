# 🪟 VOLP Automation — Windows Setup Guide

## Prerequisites

- **Python 3.10+** — [Download](https://www.python.org/downloads/) (check ✅ "Add Python to PATH" during install)
- **Git** — [Download](https://git-scm.com/download/win)

---

## ⚡ Quick Start

1. **Double-click `setup_windows.bat`** — installs dependencies, creates virtual environment and `.env` config

2. **Edit your credentials** in `cloud_submitter\.env`:
   ```
   PORTAL_USERNAME=your_email@vit.edu
   PORTAL_PASSWORD=your_portal_password
   NTFY_TOPIC=your_custom_ntfy_topic
   ```

3. **Start the auto-sync daemon** — pick one option:

   | Method | How | Best for |
   |--------|-----|----------|
   | **Manual** | Double-click `local_daemon\start_sync.bat` | Testing / one-time use |
   | **Auto-start on login** | Double-click `local_daemon\install_startup.bat` | Simple auto-start |
   | **Task Scheduler** | Run `powershell -File local_daemon\install_task.ps1` | Robust / survives crashes |

---

## 📂 What Changed from Linux

| Component | Linux | Windows |
|-----------|-------|---------|
| Notifications | `notify-send` | `win10toast` (falls back to PowerShell toast) |
| Background service | `systemd` user service | Task Scheduler or Startup folder shortcut |
| Service installer | `install_service.sh` | `install_task.ps1` / `install_startup.bat` |
| Manual launcher | — | `start_sync.bat` |
| Temp file paths | `/tmp/` | `%TEMP%` or CLI argument |
| Setup | Manual | `setup_windows.bat` (one-click) |

> **Unchanged**: `cloud_submitter/` and GitHub Actions workflow run entirely in the cloud — no OS changes needed.

---

## 🏗️ How It Works

### Local Auto-Sync Daemon (`local_daemon\auto_sync.py`)

- Polls every **10 seconds** for new/modified `.docx` files in your Documents folders
- Watched folders (auto-skipped if they don't exist):
  - `Documents\DATA STRUCTURES-I Assignments\`
  - `Documents\DATABASE MANAGEMENT SYSTEMS Assignments\`
  - `Documents\LOGID DESIGN & MICROPROCESSORS Assignments\`
  - `Documents\LDM Lab Assignments\`
  - `Documents\Data Structures\`
  - `Documents\DBMS\` / `Documents\LDM\`
- Copies changed files → `cloud_submitter\assignments\`
- Auto-commits and pushes to GitHub
- Sends a Windows toast notification on successful sync

### Cloud Submitter (GitHub Actions — no changes needed)

1. Push the `cloud_submitter\` folder to a **private GitHub repo**
2. Add repo secrets: `PORTAL_USERNAME`, `PORTAL_PASSWORD`
3. The GitHub Action runs every 5 minutes and:
   - Checks all VOLP courses for unsubmitted assignments
   - Sends mobile push alerts 60 min before deadline
   - Auto-submits 30 min before deadline

### Course Tools (`course_tools\`)

```bash
# Activate venv first
.venv\Scripts\activate

# Download all assignments from VOLP to Documents\
python course_tools\download_all_courses.py

# Inspect a specific assignment (pass JSON file path)
python course_tools\inspect_assignment.py path\to\assignment_details.json
```

---

## 🔧 Troubleshooting

### "Python is not recognized"
→ Reinstall Python and check **"Add Python to PATH"**, or add it manually via System Environment Variables.

### "git is not recognized"
→ Install [Git for Windows](https://git-scm.com/download/win) and restart your terminal.

### Toast notifications not appearing
→ Install `win10toast`: `pip install win10toast`. If still not working, notifications will fall back to console output.

### Task Scheduler task not running
→ Open Task Scheduler (`taskschd.msc`), find `VOLP-AutoSync`, check the History tab for errors. Common fix: ensure Python path is correct.

### Git push fails with authentication
→ Set up Git credentials:
```bash
git config --global credential.helper manager
```
Then push once manually from `cloud_submitter\` — Windows Credential Manager will save your GitHub token.

### Assignment files not being detected
→ Make sure your `.docx` files are in one of the watched folders listed above. Create the folders if they don't exist.
