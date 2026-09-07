"""
VOLP Assignment Inspector
=========================
Dumps metadata and raw API payloads for assignments in a specific course.

Usage:
    python inspect_assignment.py <json_file> [--colid <course_offering_learner_id>]

    <json_file>  Path to assignment_details.json (saved from API response)
    --colid      Course offering learner ID (default: auto-detect or 712582)
"""

import json, requests, os, sys, argparse
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
USERNAME = os.getenv("PORTAL_USERNAME")
PASSWORD = os.getenv("PORTAL_PASSWORD")

def main():
    parser = argparse.ArgumentParser(description="VOLP Assignment Inspector")
    parser.add_argument("json_file", nargs="?",
                        default=os.path.join(os.environ.get("TEMP", "."), "assignment_details.json"),
                        help="Path to assignment_details.json")
    parser.add_argument("--colid", type=int, default=712582,
                        help="Course offering learner ID")
    args = parser.parse_args()

    json_path = Path(args.json_file)
    if not json_path.exists():
        print(f"❌ File not found: {json_path}")
        print(f"   Provide a path to assignment_details.json as the first argument.")
        sys.exit(1)

    with open(json_path) as f:
        data = json.load(f)

    session = requests.Session()
    login = session.post("https://admin.volp.in/login/process",
                         json={"username": USERNAME, "pwd": PASSWORD},
                         headers={"device": "Web"}).json()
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

    print("--- TOPICS IN ASSIGNMENT DETAILS ---")
    for t in data.get("topic_list", []):
        name = t.get("topic")
        topic_id = t.get("id")
        print(f"Topic: {name} (ID: {topic_id})")

        asn_res = session.post(
            "https://learner.volp.in/SubjectiveAssignment/getSubjectiveAssignment_new",
            json={
                "course_offering_learner_id": args.colid,
                "topic_new": topic_id
            }
        )

        if asn_res.status_code == 200:
            asn_data = asn_res.json()
            for q in asn_data.get("question_list", []):
                print(f"   -> FOUND ASSIGNMENT FILE: {q.get('filename')} | S3 Path: {q.get('filepath')} | Status: {q.get('status')}")

                if "8" in str(name).lower() or "8" in str(q.get('filename')).lower():
                    s3_base = "https://s3.ap-south-1.amazonaws.com/volplivebucket-common/"
                    dl_url = f"{s3_base}{q.get('filepath')}{q.get('filename')}"
                    print(f"   🔥 DOWNLOADING ASSIGNMENT 8 FROM: {dl_url}")

                    target_dir = Path.home() / "Documents" / "Data Structures"
                    target_dir.mkdir(parents=True, exist_ok=True)
                    target_file = target_dir / q.get('filename')

                    r = requests.get(dl_url, stream=True)
                    with open(target_file, "wb") as out_f:
                        for chunk in r.iter_content(16384):
                            out_f.write(chunk)
                    print(f"   ✅ Saved real Assignment 8 to: {target_file}")

if __name__ == "__main__":
    main()
