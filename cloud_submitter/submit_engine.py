#!/usr/bin/env python3
"""
VOLP Cloud Auto-Submitter with Mobile Alerts
============================================
Pure HTTP API client for classroom.volp.in (VOLP).
Runs 24/7 on GitHub Actions cloud (even when your PC is completely off).

- Matches unsubmitted assignments against VOLP deadlines in Indian Standard Time (IST).
- Automatically submits completed assignments 30 minutes before cutoff.
- If a deadline is within 30 minutes but NO completed file is found in repository,
  instantly sends an URGENT mobile push notification to your phone!
"""

import os
import sys
import json
import re
from pathlib import Path
from datetime import datetime, timezone, timedelta
import requests

PORTAL_URL = os.getenv("PORTAL_URL", "https://classroom.volp.in/")
USERNAME = os.getenv("PORTAL_USERNAME")
PASSWORD = os.getenv("PORTAL_PASSWORD")

SUBMIT_BUFFER_MINUTES = int(os.getenv("SUBMIT_BUFFER_MINUTES", "30"))
ALERT_BUFFER_MINUTES = int(os.getenv("ALERT_BUFFER_MINUTES", "60"))
NTFY_TOPIC = os.getenv("NTFY_TOPIC", "atharva_volp_alerts")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

# Indian Standard Time (UTC + 5:30)
IST = timezone(timedelta(hours=5, minutes=30))

def send_mobile_alert(title, message):
    """Sends immediate push notifications to phone via ntfy and/or Telegram."""
    print(f"📱 [MOBILE ALERT] {title}: {message}")
    
    # 1. Free instant push notification via ntfy.sh (No account required)
    if NTFY_TOPIC:
        try:
            requests.post(
                f"https://ntfy.sh/{NTFY_TOPIC}",
                data=message.encode("utf-8"),
                headers={
                    "Title": re.sub(r'[^\x00-\x7F]+', '', str(title)).strip() or "VOLP Notification",
                    "Priority": "urgent",
                    "Tags": "warning,alarm_clock,school"
                },
                timeout=10
            )
            print(f"   ✓ Push notification sent via ntfy topic: {NTFY_TOPIC}")
        except Exception as e:
            print(f"   ❌ ntfy error: {e}")

    # 2. Telegram Bot (if configured)
    if TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID:
        try:
            requests.post(
                f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
                json={
                    "chat_id": TELEGRAM_CHAT_ID,
                    "text": f"🚨 *{title}*\n\n{message}",
                    "parse_mode": "Markdown"
                },
                timeout=10
            )
            print(f"   ✓ Telegram message sent!")
        except Exception as e:
            print(f"   ❌ Telegram error: {e}")

class VOLPClient:
    def __init__(self, username, password):
        self.username = username
        self.password = password
        self.session = requests.Session()
        self.token = None
        self.uid = None
        self.user_name = None

    def headers(self, router_path="/"):
        return {
            "Content-Type": "application/json;charset=UTF-8",
            "Accept": "application/json, text/plain, */*",
            "token": self.token or "",
            "uid": self.uid or "",
            "ut": "Learner",
            "device": "Web",
            "organization-code": "null",
            "router-path": router_path,
        }

    def login(self):
        url = "https://admin.volp.in/login/process"
        payload = {"username": self.username, "pwd": self.password}
        res = self.session.post(url, json=payload, headers={"Content-Type": "application/json", "device": "Web"}, timeout=20)
        res.raise_for_status()
        data = res.json()
        if data.get("flag") != "YES":
            raise Exception(f"VOLP Login Failed: {data.get('snackbar') or data}")
        self.token = data.get("token")
        self.uid = data.get("uid")
        self.user_name = data.get("name")
        print(f"✓ Successfully authenticated as: {self.user_name} ({self.uid})")
        return data

    def get_courses(self):
        url = "https://learner.volp.in/learnerCourseDashboard/learnerCourseList"
        res = self.session.post(url, headers=self.headers("/learner/my-courses"), timeout=20)
        res.raise_for_status()
        return res.json().get("col_list", [])

    def get_course_assignment_details(self, colid):
        url = "https://learner.volp.in/LearnerCourse/getassignmentdetails"
        res = self.session.post(url, json={"course_offering_learner_id": colid}, headers=self.headers("/learner-subjective-assignment"), timeout=20)
        res.raise_for_status()
        return res.json()

    def get_subjective_assignment(self, colid, topic_id):
        url = "https://learner.volp.in/SubjectiveAssignment/getSubjectiveAssignment_new"
        payload = {
            "course_offering_learner_id": colid,
            "topic_new": topic_id
        }
        res = self.session.post(url, json=payload, headers=self.headers("/learner-subjective-assignment"), timeout=20)
        res.raise_for_status()
        return res.json()

    def submit_assignment(self, colid, ass_id, file_path, text_answer=""):
        url = "https://learner.volp.in/SubjectiveAssignment/saveAnswer"
        file_path = Path(file_path).resolve()
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        ext = file_path.suffix.lower().lstrip(".")
        with open(file_path, "rb") as f:
            files = {
                "file": (file_path.name, f, "application/vnd.openxmlformats-officedocument.wordprocessingml.document" if ext == "docx" else "application/octet-stream")
            }
            data = {
                "ass_id": str(ass_id),
                "answer": text_answer or "",
                "course_offering_learner_id": str(colid)
            }
            headers = self.headers("/learner-subjective-assignment")
            del headers["Content-Type"]

            res = self.session.post(url, data=data, files=files, headers=headers, timeout=60)
            res.raise_for_status()
            return res.json()

def parse_deadline(date_str):
    if not date_str:
        return None
    normalized = re.sub(r"\s+", " ", str(date_str).strip())
    normalized = re.sub(r"(?<=\d)(AM|PM)$", r" \1", normalized, flags=re.IGNORECASE)

    date_patterns = ["%d/%m/%Y", "%d-%m-%Y", "%d-%b-%Y", "%Y-%m-%d"]

    # 1. Parse genuine 12-hour AM/PM timestamps first so 11:59 PM -> 23:59 and 12:30 AM -> 00:30.
    if re.search(r"\b(AM|PM)$", normalized, flags=re.IGNORECASE):
        for d_fmt in date_patterns:
            for t_fmt in ("%I:%M:%S %p", "%I:%M %p"):
                try:
                    return datetime.strptime(normalized.upper(), f"{d_fmt} {t_fmt}")
                except ValueError:
                    pass

    # 2. Fallback for 24-hour timestamps (including malformed portal strings like "23:59 PM") and date-only strings.
    date_clean = re.sub(r"\s*(AM|PM)$", "", normalized, flags=re.IGNORECASE).strip()
    for d_fmt in date_patterns:
        for suffix in (" %H:%M:%S", " %H:%M", ""):
            try:
                return datetime.strptime(date_clean, f"{d_fmt}{suffix}")
            except ValueError:
                pass
    return None

def is_ldm_course(cname):
    """Detect LDM / Logic Design / Microprocessor lab courses."""
    low = str(cname).lower()
    return any(k in low for k in ["ldm", "ldam", "logic", "microprocessor", "micro processor", "ld "])

def _extract_assignment_number(text, require_keyword=False):
    """Extract normalized assignment number without matching roll numbers (e.g. B_08) or hash prefixes."""
    s = str(text)
    kw_match = re.search(
        r"(?:assignment|assgn|asgn|experiment|exp|lab)(?:[\s._-]*no\.?)?[\s._-]*0*(\d+)(?!\d)",
        s,
        flags=re.IGNORECASE,
    )
    if kw_match:
        return kw_match.group(1)
    if require_keyword:
        return None
    standalone = re.search(r"(?<![a-zA-Z0-9])0*(\d+)(?![a-zA-Z0-9])", s)
    return standalone.group(1) if standalone else None

def match_file(topic_name, cname, local_files):
    """Enhanced matcher that handles LDM generic filenames without roll-number digit collisions."""
    topic_clean = re.sub(r"[^a-zA-Z0-9]", "", str(topic_name)).lower()
    topic_num = _extract_assignment_number(topic_name, require_keyword=False)
    ldm_course = is_ldm_course(cname)
    ldm_keywords = ("ldam", "logic", "micro", "comparator", "ldm")

    preferred_candidates = []
    fallback_candidates = []

    for lf in local_files:
        lf_clean = re.sub(r"[^a-zA-Z0-9]", "", lf.stem).lower()
        file_is_ldm = any(k in lf_clean for k in ldm_keywords)
        file_num = _extract_assignment_number(lf.stem, require_keyword=True)

        if topic_num is not None and file_num is not None and file_num != topic_num:
            continue

        # 1. Direct textual match (guarded against cross-course LDM and prefix-digit collisions like 1 vs 10)
        if topic_clean and (
            not re.search(rf"{re.escape(topic_clean)}\d", lf_clean)
            and (topic_clean in lf_clean or lf_clean in topic_clean)
        ):
            if ldm_course == file_is_ldm:
                preferred_candidates.append(lf)
            elif ldm_course and not file_is_ldm:
                fallback_candidates.append(lf)
            continue

        # 2. Exact assignment number match (ignores roll numbers like B_08 and hash prefixes)
        if topic_num is not None and file_num == topic_num:
            if ldm_course:
                if file_is_ldm:
                    preferred_candidates.append(lf)
                else:
                    fallback_candidates.append(lf)
            else:
                if not file_is_ldm:
                    preferred_candidates.append(lf)

        # 3. LDM special: topic contains logic gate / comparator etc and file contains same keywords
        if ldm_course and topic_num is None and any(k in topic_clean for k in ("logic", "comparator", "micro", "ldm")):
            if file_is_ldm:
                return lf

    pool = preferred_candidates or fallback_candidates
    if pool:
        return max(pool, key=lambda p: p.stat().st_mtime)
    return None

def main():
    print("=========================================================")
    print("🚀 VOLP CLOUD AUTO-SUBMITTER & MOBILE NOTIFIER")
    print("=========================================================")

    if not USERNAME or not PASSWORD:
        print("❌ ERROR: Missing PORTAL_USERNAME or PORTAL_PASSWORD.")
        sys.exit(1)

    now_ist = datetime.now(IST).replace(tzinfo=None)
    print(f"🕒 Current Indian Standard Time (IST): {now_ist.strftime('%d-%b-%Y %H:%M:%S')}")

    client = VOLPClient(USERNAME, PASSWORD)
    try:
        client.login()
    except Exception as e:
        print(f"❌ Login error: {e}")
        sys.exit(1)

    courses = client.get_courses()
    base_dir = Path(__file__).parent / "assignments"
    local_files = list(base_dir.rglob("*.docx")) + list(base_dir.rglob("*.pdf"))
    print(f"📁 Found {len(local_files)} assignment file(s) in repository assignments folder:")
    for lf in local_files:
        print(f"   • {lf.name}")

    for c in courses:
        colid = c["learnercoffid"]
        cname = c["course"]["course_name"]
        print(f"\n📚 Scanning Course: {cname} (ID: {colid})")

        try:
            details = client.get_course_assignment_details(colid)
        except Exception as e:
            print(f"   ⚠️ Could not fetch details: {e}")
            continue

        for outline in details.get("topic_list", []):
            for st in outline.get("topic_list", []):
                topic_id = st.get("id") or st.get("topicId")
                topic_name = st.get("topic")

                try:
                    asn_data = client.get_subjective_assignment(colid, topic_id)
                except Exception:
                    continue

                for q in asn_data.get("question_list", []):
                    ass_id = q.get("ass_id") or q.get("id")
                    title = q.get("filename") or topic_name
                    is_submitted = q.get("issubmitted") == True or q.get("isalreadysubmitted") == "true"
                    due_date_str = q.get("due_date") or q.get("end_date") or q.get("lastdate") or ""

                    deadline = parse_deadline(due_date_str)
                    status_emoji = "✅" if is_submitted else "⏳"
                    print(f"  {status_emoji} Topic: {topic_name} (AssID: {ass_id}) | Submitted: {is_submitted} | Deadline: {due_date_str or 'None'}")

                    if is_submitted:
                        continue

                    # Match file in repository assignments (LDM-aware)
                    matched_file = match_file(topic_name, cname, local_files)

                    time_left = (deadline - now_ist).total_seconds() / 60 if deadline else None

                    # CASE 1: File is MISSING — 60m warning + 5-min repeats inside 30m
                    if not matched_file:
                        print(f"     ⚠️ No local file in assignments/ matching '{topic_name}'")
                        if time_left is not None:
                            # 60-min early warning (single shot at 60m mark, before submit window)
                            if ALERT_BUFFER_MINUTES >= time_left > SUBMIT_BUFFER_MINUTES and 58 <= time_left <= ALERT_BUFFER_MINUTES:
                                alert_title = f"⚠️ VOLP 60m Warning: {topic_name} Due in {int(time_left)} mins!"
                                alert_body = f"Assignment '{topic_name}' for {cname} is due at {due_date_str} (in {int(time_left)} mins). No file found yet — autosubmit will trigger at {SUBMIT_BUFFER_MINUTES}m if you upload before then."
                                send_mobile_alert(alert_title, alert_body)
                            # Inside 30m window: alert EVERY run (cron every 5m = every 5m pending spam)
                            elif 0 <= time_left <= SUBMIT_BUFFER_MINUTES:
                                alert_title = f"🚨 VOLP PENDING: {topic_name} Due in {int(time_left)} mins!"
                                alert_body = f"⏰ Assignment '{topic_name}' for {cname} due at {due_date_str} — still NO file in repo! Autosubmit window is active. This alert repeats every 5 mins until you upload."
                                send_mobile_alert(alert_title, alert_body)
                            elif time_left < 0:
                                alert_title = f"❌ VOLP OVERDUE: {topic_name} deadline passed!"
                                alert_body = f"Assignment '{topic_name}' for {cname} was due at {due_date_str} and no file was ever submitted. Upload immediately for late attempt."
                                send_mobile_alert(alert_title, alert_body)
                        continue

                    # CASE 2: File is PRESENT and deadline is approaching
                    print(f"     📂 Matched Local File: {matched_file.name}")

                    should_submit = False
                    if deadline:
                        print(f"     ⏱️ Time remaining until deadline: {time_left:.1f} minutes ({time_left/60/24:.1f} days)")
                        if 0 <= time_left <= SUBMIT_BUFFER_MINUTES:
                            print(f"     🚨 Within {SUBMIT_BUFFER_MINUTES}-minute safety window! Auto-submitting...")
                            should_submit = True
                        elif time_left < 0:
                            print(f"     ⚠️ Deadline has already passed! Attempting late submission...")
                            should_submit = True
                        else:
                            print(f"     🕒 Safe window. Auto-submit will trigger when within {SUBMIT_BUFFER_MINUTES} minutes.")
                    else:
                        print(f"     ℹ️ No explicit deadline specified.")

                    if should_submit:
                        try:
                            print(f"     🚀 Sending multipart submission for {matched_file.name}...")
                            res = client.submit_assignment(colid, ass_id, matched_file)
                            print(f"     🎉 Submission Success: {res}")
                            send_mobile_alert(
                                f"✅ VOLP Submitted: {topic_name}",
                                f"Successfully submitted {matched_file.name} for {cname} automatically!"
                            )
                        except Exception as e:
                            print(f"     ❌ Submission failed: {e}")
                            send_mobile_alert(
                                f"❌ VOLP Submission Failed: {topic_name}",
                                f"Failed to submit {matched_file.name}: {e}"
                            )

        # === LDM / LOGIC DESIGN FALLBACK: handle courses with empty topic_list (e.g., LDM Lab hands-on/lab) ===
        if not details.get("topic_list"):
            course_assigns = details.get("courseAssignments", [])
            if course_assigns:
                for ca in course_assigns:
                    # Hands-on/lab pending check - total_handson_course like "4/4" vs "2/4"
                    hand = ca.get("total_handson_course", "")
                    pending = False
                    if "/" in str(hand):
                        try:
                            done, total = map(lambda x: int(x.strip().split(".")[0]), str(hand).split("/"))
                            pending = done < total
                        except:
                            pending = False
                    # Also consider if any completed flag is False
                    if pending or not ca.get("completed_handson_course", True):
                        topic_name = f"{cname} Lab HandsOn {ca.get('id')}"
                        print(f"  ⏳ LDM Pending Lab: {topic_name} | HandsOn: {hand}")
                        matched = match_file(topic_name, cname, local_files)
                        # Extra LDM heuristic: search for LDAM / logic files if generic match fails
                        if not matched:
                            for lf in local_files:
                                low = lf.stem.lower()
                                if any(k in low for k in ["ldam", "logic", "comparator", "micro", "ldm"]):
                                    matched = lf
                                    break
                        if not matched:
                            send_mobile_alert(
                                f"⚠️ VOLP Alert: {cname} Lab Pending!",
                                f"LDM Lab '{cname}' shows pending hands-on {hand}. No matching file in assignments/ — please add B_19_Assignment docx for LDM."
                            )
                        else:
                            print(f"     📂 LDM Matched File: {matched.name} (deadline-check skipped — no explicit lab deadline in API)")
                    else:
                        print(f"  ✅ LDM Lab: {cname} HandsOn {hand} completed — no action needed")
            else:
                # No topic_list and no courseAssignments -> truly no subjective topics
                if is_ldm_course(cname):
                    print(f"  ℹ️ LDM Course '{cname}' has no subjective topics (topic_list empty). Monitoring hands-on/lab completions; currently no pending lab work detected beyond completed hands-on.")
                else:
                    print(f"   ℹ️ No subjective topics found for {cname} (topic_list empty).")

    print("\n✅ VOLP Cloud check completed successfully.")

if __name__ == "__main__":
    main()
