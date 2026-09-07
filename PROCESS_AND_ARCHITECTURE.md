# 🚀 VOLP Cloud Auto-Submission & Local Sync System
### Complete Process, Architecture & Operational Runbook

---

## 1. System Overview & Objectives

The **VOLP Automation System** is an autonomous pipeline designed to ensure college lab assignments on **`classroom.volp.in`** are submitted safely, accurately, and punctually without requiring the user's laptop to remain on.

### Key Goals:
1. **Zero Laptop Dependency**: Once an assignment `.docx` is saved locally, the submission pipeline executes entirely in the cloud via GitHub Actions.
2. **Safety Net Window**: Automatically submits assignments **30 minutes before the deadline** only if the user hasn't already submitted them manually.
3. **Early Warning Alerts**: Sends push notifications to the user's phone **60 minutes before the deadline** (and repeats every 5 minutes) if an assignment is due soon but no completed file is found in the repository.
4. **Transparent Auto-Sync**: Background daemon watches local directories (`~/Documents/`) and pushes completed work to GitHub instantly without manual git commands.

---

## 2. End-to-End Architecture

```
+-------------------------------------------------------------------------------+
| LOCAL MACHINE (Linux / CachyOS)                                               |
|                                                                               |
|  1. User edits/saves completed assignment `.docx`                             |
|     Location: ~/Documents/[Subject] Assignments/                             |
|                           |                                                   |
|                           v                                                   |
|  2. `auto_sync.py` (systemd user daemon: `volp-sync.service`)                |
|     - Scans every 10s for new/modified .docx files                           |
|     - Copies file to `assignments/` folder                                    |
|     - Executes `git commit` and `git push origin main`                        |
|     - Triggers desktop notification via `notify-send`                         |
+-------------------------------------------------------------------------------+
                                    |
                                    | (git push over SSH / HTTPS)
                                    v
+-------------------------------------------------------------------------------+
| GITHUB CLOUD REPOSITORY & GITHUB ACTIONS RUNNER                               |
| Repo: `atharvakhare020-sys/volp-cloud-submitter`                               |
|                                                                               |
|  3. `.github/workflows/volp_submit.yml`                                       |
|     - Schedule: `*/5 * * * *` (Runs every 5 minutes, 24/7)                     |
|     - Executes `submit_engine.py` on `ubuntu-latest`                           |
+-------------------------------------------------------------------------------+
                                    |
            +-----------------------+-----------------------+
            |                                               |
            v                                               v
+-----------------------------+               +---------------------------------+
| 4. VOLP PORTAL API          |               | 5. MOBILE ALERTS                |
| `https://classroom.volp.in` |               | Push to phone via `ntfy.sh`     |
|                             |               | & Telegram Bot API              |
| - Authenticates with JWT    |               |                                 |
| - Inspects enrolled courses |               | - 60 min warning if missing doc |
| - Pulls unsubmitted tasks   |               | - Urgent alert if deadline near |
| - Checks cutoff in IST      |               | - Confirmation when submitted   |
| - Uploads multipart file    |               +---------------------------------+
|   30 min before deadline    |
+-----------------------------+
```

---

## 3. Detailed Component Breakdown

### Component A: Local Auto-Sync Daemon (`local_daemon/`)

- **Script**: `auto_sync.py`
- **Service**: `volp-sync.service` (managed via `systemctl --user`)
- **Watched Paths**:
  - `~/Documents/DATA STRUCTURES-I Assignments/`
  - `~/Documents/DATABASE MANAGEMENT SYSTEMS Assignments/`
  - `~/Documents/LOGID DESIGN & MICROPROCESSORS Assignments/`
  - `~/Documents/LDM Lab Assignments/`
- **Functionality**:
  - Automatically filters out Word temporary lock files (e.g. `~$*.docx`) and templates.
  - Compares timestamps (`st_mtime`) against already-synced files.
  - Automatically commits with message `Auto-synced <filename>` and pushes to `origin main`.
  - Sends a desktop notification confirming cloud synchronization.

---

### Component B: Cloud Submitter Engine (`cloud_submitter/`)

- **Script**: `submit_engine.py`
- **Workflow**: `.github/workflows/volp_submit.yml`
- **Trigger**: Runs every 5 minutes (`*/5 * * * *`) via GitHub Actions cron, plus manual `workflow_dispatch`.

#### Operational Flow:
1. **Authentication**:
   - Sends a `POST` request to `https://admin.volp.in/login/process` with credentials stored in GitHub Secrets.
   - Retrieves bearer `token` and user session context.
2. **Course Discovery**:
   - Queries `https://learner.volp.in/learnerCourseDashboard/learnerCourseList`.
   - Iterates through enrolled active courses (Data Structures, DBMS, LDM, etc.).
3. **Assignment Status Inspection**:
   - Queries `https://learner.volp.in/LearnerCourse/getassignmentdetails` for each course.
   - For each topic, checks assignment submission state.
   - **Crucial Guardrail**: If an assignment is already marked `submitted` or has a submission date on the portal, it is **skipped immediately** to prevent accidental overwrites.
4. **Deadline Comparison (IST Timezone Aware)**:
   - Parses assignment due dates in Indian Standard Time (`UTC + 5:30`).
   - Computes remaining minutes: `delta_minutes = (deadline - now).total_seconds() / 60`.
5. **Decision Matrix**:
   - **`delta_minutes > 60`**: Safe. Does nothing.
   - **`30 < delta_minutes <= 60`**: Warning Window.
     - Checks if a corresponding `.docx` exists in `assignments/`.
     - If missing: Sends an urgent push notification via `ntfy.sh` alerting the user that the deadline is in less than an hour.
   - **`0 < delta_minutes <= 30`**: Auto-Submission Window.
     - If matching `.docx` is found: Posts file to `https://learner.volp.in/SubjectiveAssignment/insert_subjective_assignment`.
     - Marks submission complete and sends a success push alert to the user's phone.
     - If NO matching file is found: Sends an URGENT alarm push notification.

---

### Component C: Mobile Push Notification Integration

- **Channel 1: `ntfy.sh` (Free, zero-account instant push)**
  - Topic: `https://ntfy.sh/atharva_volp_alerts`
  - Headers: `Priority: urgent`, `Tags: warning,alarm_clock,school`
  - Any device subscribed to this topic receives a heads-up banner notification immediately.
- **Channel 2: Telegram Bot (Optional)**
  - Uses `api.telegram.org/bot<TOKEN>/sendMessage` if `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` are provided.

---

## 4. Setup & Deployment Guide

### Step 1: GitHub Repository Setup
1. Create a private GitHub repository: `volp-cloud-submitter`.
2. Push the contents of the `cloud_submitter/` directory:
   ```bash
   cd ~/Downloads/VOLP_Automation/cloud_submitter
   git init
   git remote add origin git@github.com:<username>/volp-cloud-submitter.git
   git add .
   git commit -m "Initial commit: VOLP cloud submitter"
   git push -u origin main
   ```

### Step 2: Configure GitHub Secrets
In your GitHub repo, navigate to **Settings -> Secrets and variables -> Actions**, and add:
- `PORTAL_USERNAME`: Your college portal email (e.g. `atharva.khare@vit.edu`).
- `PORTAL_PASSWORD`: Your portal account password.
- *(Optional)* `NTFY_TOPIC`: `atharva_volp_alerts` (or your custom secret topic).
- *(Optional)* `TELEGRAM_BOT_TOKEN` & `TELEGRAM_CHAT_ID`.

### Step 3: Local Daemon Installation
Run the included installation script on your local Linux machine:
```bash
cd ~/Downloads/VOLP_Automation/local_daemon
./install_service.sh
```
Verify the background service is running:
```bash
systemctl --user status volp-sync.service
```

---

## 5. Course Discovery & Utility Scripts (`course_tools/`)

Included in `course_tools/` are standalone Python scripts used to inspect and dump all assignments:
- **`download_all_courses.py`**: Interacts with the VOLP REST API to download all pending assignment `.docx` files across all courses into organized folders.
- **`inspect_assignment.py`**: Dumps JSON metadata and raw API payloads for any specific course or topic ID.
