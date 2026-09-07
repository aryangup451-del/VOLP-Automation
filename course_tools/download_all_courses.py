import json, requests, os, re
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
USERNAME = os.getenv("PORTAL_USERNAME")
PASSWORD = os.getenv("PORTAL_PASSWORD")
DOCUMENTS_BASE = Path.home() / "Documents"

session = requests.Session()
login = session.post("https://admin.volp.in/login/process", json={"username": USERNAME, "pwd": PASSWORD}, headers={"device": "Web"}).json()
headers = {
    "token": login['token'],
    "uid": USERNAME,
    "ut": "Learner",
    "device": "Web",
    "organization-code": "null",
    "router-path": "/learner/my-courses",
    "Content-Type": "application/json"
}
session.headers.update(headers)
s3_base = "https://s3.ap-south-1.amazonaws.com/volpmaterial-common/"

courses = session.post("https://learner.volp.in/learnerCourseDashboard/learnerCourseList").json().get('col_list', [])

print(f"Found {len(courses)} enrolled courses.")

for c in courses:
    cname = c.get('course', {}).get('course_name', 'Unknown')
    colid = c.get('learnercoffid')
    
    low = cname.lower()
    if "data" in low and "structure" in low:
        folder_name = "DATA STRUCTURES-I Assignments"
    elif "database" in low or "dbms" in low:
        folder_name = "DATABASE MANAGEMENT SYSTEMS Assignments"
    elif "ldm" in low or "logic" in low or "microprocessor" in low:
        folder_name = "LOGID DESIGN & MICROPROCESSORS Assignments"
    else:
        folder_name = cname
    target_dir = DOCUMENTS_BASE / folder_name
    target_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"\n==========================================")
    print(f"Scanning Course: {cname} (ID: {colid}) -> Folder: {target_dir}")
    print(f"==========================================")
    
    details = session.post("https://learner.volp.in/LearnerCourse/getassignmentdetails", json={"course_offering_learner_id": colid}).json()
    
    for outline in details.get("topic_list", []):
        unit_name = outline.get("courseoutline", "")
        for st in outline.get("topic_list", []):
            topic_id = st.get("id") or st.get("topicId")
            topic_title = st.get("topic")
            
            asn_res = session.post("https://learner.volp.in/SubjectiveAssignment/getSubjectiveAssignment_new", json={
                "course_offering_learner_id": colid,
                "topic_new": topic_id
            })
            if asn_res.status_code != 200: continue
            
            for q in asn_res.json().get("question_list", []):
                fn = q.get("filename")
                fp = q.get("filepath", "")
                if fn and fp:
                    clean_fn = re.sub(r'[<>:"/\\|?*]', '_', fn).strip()
                    out_path = target_dir / clean_fn
                    dl_url = f"{s3_base}{fp}{fn}"
                    
                    print(f"📥 Found: [{unit_name} / {topic_title}] {clean_fn}")
                    r = requests.get(dl_url, stream=True)
                    if r.status_code == 200:
                        with open(out_path, "wb") as f:
                            for chunk in r.iter_content(16384): f.write(chunk)
                        print(f"   ✅ Downloaded: {out_path.name} ({out_path.stat().st_size // 1024} KB)")
                    else:
                        print(f"   ❌ S3 Error: {r.status_code}")

print("\n🎉 All course assignments have been scanned and downloaded directly to ~/Documents/")
