import csv
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import generate_cmms_data as gen # noqa: E402

def read_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))

class TestGenerator(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        with patch.object(gen, "OUT", Path(cls.tmp.name)):
            gen.main()
        cls.assets = read_csv(Path(cls.tmp.name) / "assets.csv")
        cls.technicians = read_csv(Path(cls.tmp.name) / "technicians.csv")
        cls.work_orders = read_csv(Path(cls.tmp.name) / "work_orders.csv")
        cls.downtime = read_csv(Path(cls.tmp.name) / "downtime_events.csv")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_expected_volumes(self):
        self.assertEqual(len(self.assets), 60)
        self.assertEqual(len(self.technicians), 24)
        self.assertGreater(len(self.work_orders), 3000)
        self.assertGreater(len(self.downtime), 1000)

    def test_asset_ids_unique_and_referenced(self):
        asset_ids = [a["asset_id"] for a in self.assets]
        self.assertEqual(len(asset_ids), len(set(asset_ids)))
        known = set(asset_ids)
        self.assertTrue(all(w["asset_id"] in known for w in self.work_orders))
        self.assertTrue(all(d["asset_id"] in known for d in self.downtime))

    def test_deliberate_messiness_is_present(self):
        # The modelling layer needs duplicates and missing failure modes
        # to clean, so guard against a refactor quietly removing them.
        counts = Counter(w["work_order_id"] for w in self.work_orders)
        self.assertTrue(any(c > 1 for c in counts.values()))
        breakdowns = [w for w in self.work_orders if w["type"] == "breakdown"]
        self.assertTrue(any(not w["failure_mode"] for w in breakdowns))

    def test_downtime_events_end_after_they_start(self):
        for d in self.downtime:
            self.assertGreater(d["ended_at"], d["started_at"])

if __name__ == "__main__":
    unittest.main()
