"""Offline acceptance test for collect_hue001.py (no network).

Checks: two runs keep one record and an unchanged collection file; a changed source triggers
re-review without losing the earlier snapshot; existing output files are never overwritten;
a failed run still writes a log.   Run:  python -m unittest test_collect_hue001.py
"""
import hashlib, json, shutil, sys, tempfile, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import collect_hue001 as c  # noqa: E402

FIX = HERE / "fixture_synthetic_page.html"


def h(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


class Acceptance(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        self.coll = self.d / "collection.json"

    def tearDown(self):
        shutil.rmtree(self.d)

    def run_c(self, n, fixture=FIX):
        return c.main(["--from-file", str(fixture), "--output", str(self.d / f"metadata_{n}.json"),
                       "--collection", str(self.coll), "--run-log", str(self.d / f"run_{n}.json")])

    def log(self, n): return json.loads((self.d / f"run_{n}.json").read_text(encoding="utf-8"))

    def test_parse_fields(self):
        self.assertEqual(self.run_c(1), 0)
        m = json.loads((self.d / "metadata_1.json").read_text(encoding="utf-8"))
        self.assertIn("Luong Dinh", m["caption"])
        self.assertEqual(m["byline"], "By Vo Thanh")
        self.assertEqual(m["published_meta"], "2025-10-27T11:18:00+07:00")
        self.assertTrue(m["published_display"].startswith("October 26, 2025"))
        self.assertIn("All rights reserved", m["copyright_text"])
        self.assertEqual(m["source_item_id"], "4956219")
        self.assertEqual(m["media_filename_unix_times_utc"][0], "2025-10-27T01:55:56+00:00")
        self.assertEqual(m["fixed_by_collector"]["camera_point"], "")
        self.assertEqual(m["parser_warnings"], [])

    def test_repeat_is_duplicate_and_collection_unchanged(self):
        self.run_c(1); first = h(self.coll)
        self.run_c(2); second = h(self.coll)
        self.assertEqual(self.log(1)["status"], "new_record")
        self.assertEqual(self.log(2)["status"], "duplicate")
        self.assertEqual(self.log(2)["collection_record_count"], 1)
        self.assertFalse(self.log(2)["record_appended"])
        self.assertEqual(first, second)

    def test_changed_source_triggers_rereview_and_keeps_history(self):
        self.run_c(1)
        changed = self.d / "changed.html"
        changed.write_text(FIX.read_text(encoding="utf-8").replace("0.5 meter", "0.6 meter"), encoding="utf-8")
        self.run_c(2, changed)
        self.assertEqual(self.log(2)["status"], "source_changed")
        rec = json.loads(self.coll.read_text(encoding="utf-8"))["records"]
        self.assertEqual(len(rec), 1)
        self.assertTrue(rec[0]["needs_rereview"])
        self.assertEqual(len(rec[0]["snapshots"]), 2)
        self.assertIn("0.5 meter", rec[0]["snapshots"][0]["tracked"]["caption"])
        self.assertEqual(rec[0]["snapshots"][1]["changed_fields"], ["caption"])
        self.assertEqual(len(list((self.d / "snapshots").glob("*.html"))), 2)

    def test_never_overwrites_outputs(self):
        self.run_c(1)
        self.assertEqual(self.run_c(1), 3)

    def test_failed_run_still_logged(self):
        rc = self.run_c(1, self.d / "missing.html")
        self.assertEqual(rc, 2)
        self.assertEqual(self.log(1)["status"], "failed")
        self.assertFalse(self.coll.exists())


if __name__ == "__main__":
    unittest.main()
