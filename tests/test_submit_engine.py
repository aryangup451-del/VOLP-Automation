import os
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest import mock

try:
    import requests  # noqa: F401
except ModuleNotFoundError:
    sys.modules["requests"] = mock.MagicMock()

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "cloud_submitter"))

from submit_engine import match_file, parse_deadline  # noqa: E402


class SubmitEngineTests(unittest.TestCase):
    def test_parse_deadline_converts_12h_am_pm_accurately(self):
        self.assertEqual(parse_deadline("23/12/2026 11:59 PM"), datetime(2026, 12, 23, 23, 59))
        self.assertEqual(parse_deadline("23/12/2026 12:30 AM"), datetime(2026, 12, 23, 0, 30))
        self.assertEqual(parse_deadline("23-Dec-2026 12:15 PM"), datetime(2026, 12, 23, 12, 15))
        self.assertEqual(parse_deadline("23-12-2026 05:45:30 pm"), datetime(2026, 12, 23, 17, 45, 30))

    def test_parse_deadline_supports_24h_hybrid_and_date_only_formats(self):
        self.assertEqual(parse_deadline("23/12/2026 23:59"), datetime(2026, 12, 23, 23, 59))
        self.assertEqual(parse_deadline("23/12/2026 23:59 PM"), datetime(2026, 12, 23, 23, 59))
        self.assertEqual(parse_deadline("2026-12-23 18:00:00"), datetime(2026, 12, 23, 18, 0))
        self.assertEqual(parse_deadline("23/12/2026"), datetime(2026, 12, 23, 0, 0))
        self.assertIsNone(parse_deadline(""))

    def test_match_file_ignores_roll_number_and_multi_digit_collisions(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            f1 = base / "B_08-Assignment_1.docx"
            f4_ds = base / "B_08-Assignment_4.docx"
            f4_ldm = base / "CS_B_08 LDAM Assignment-4.docx"
            f10 = base / "B_08-Assignment_10.docx"
            hashed = base / "oa8z4p9yj9Aryan_B_08-Assignment_3.docx"

            for idx, p in enumerate((f1, f4_ds, f4_ldm, f10, hashed), start=1):
                p.write_bytes(b"test")
                ts = 1_700_000_000 + idx * 60
                os.utime(p, (ts, ts))

            files = [f1, f4_ds, f4_ldm, f10, hashed]

            # Roll number B_08 and hash prefix oa8z... must NOT match Assignment 8
            self.assertIsNone(match_file("Assignment 8", "DATA STRUCTURES-I", files))

            # Assignment 1 must match _1 and NOT _10 when only _10 exists
            self.assertEqual(match_file("Assignment 1", "DATA STRUCTURES-I", [f10]), None)
            self.assertEqual(match_file("Assignment 1", "DATA STRUCTURES-I", files), f1)
            self.assertEqual(match_file("Assignment 10", "DATA STRUCTURES-I", files), f10)

            # Course-specific separation: DS gets non-LDM file even if LDM file has newer mtime
            self.assertEqual(match_file("Assignment 4", "DATA STRUCTURES-I", files), f4_ds)
            self.assertEqual(match_file("Assignment 4", "LOGIC DESIGN & MICROPROCESSORS", files), f4_ldm)


if __name__ == "__main__":
    unittest.main()
