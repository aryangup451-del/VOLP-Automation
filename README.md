# 📁 VOLP Automation Package

This package contains the complete automation pipeline, scripts, and engineering architecture for the **VOLP College Assignment Auto-Submitter and Sync System**.

---

## 📂 Directory Structure

```
VOLP_Automation/
├── README.md                      # Quick overview & index (this file)
├── PROCESS_AND_ARCHITECTURE.md   # Complete step-by-step process & architectural runbook
│
├── cloud_submitter/               # ☁️ 24/7 Cloud Auto-Submitter (GitHub Actions)
│   ├── submit_engine.py          # Core Python client for classroom.volp.in API
│   ├── .github/workflows/
│   │   └── volp_submit.yml       # GitHub Actions 5-minute cron runner
│   ├── assignments/              # Synced assignment repository destination (.gitkeep)
│   ├── requirements.txt          # Python dependencies (requests)
│   └── .env.example              # Environment variables template
│
├── local_daemon/                  # 💻 Local File Watcher & Auto-Push Daemon
│   ├── auto_sync.py              # Inotify/periodic scanner for ~/Documents/
│   ├── volp-sync.service         # systemd user unit configuration file
│   └── install_service.sh        # One-line installer script for systemd service
│
└── course_tools/                  # 🛠️ Diagnostic & Manual Bulk Tools
    ├── download_all_courses.py   # Bulk downloader for assignments from VOLP
    ├── inspect_assignment.py     # Metadata and deadline inspector
    └── requirements.txt          # Tool dependencies (requests, python-dotenv)
```

---

## ⚡ Quick Start

1. **Read the Full Guide**: Open `PROCESS_AND_ARCHITECTURE.md` for complete technical details.
2. **Cloud Submitter**: Host `cloud_submitter/` in a private GitHub repository with `PORTAL_USERNAME` and `PORTAL_PASSWORD` secrets.
3. **Local Sync**: Run `local_daemon/install_service.sh` to keep your assignments automatically backed up and synced to the cloud.
