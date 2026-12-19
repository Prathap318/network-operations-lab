import csv
import json
import subprocess
import sys
import unittest
from pathlib import Path

from report import summarize

ROOT = Path(__file__).resolve().parent


class ReportTests(unittest.TestCase):
    def setUp(self):
        with (ROOT / "samples.csv").open(newline="") as handle:
            self.rows = list(csv.DictReader(handle))

    def test_rates_and_reset(self):
        first, second = list(summarize(reversed(self.rows)))
        self.assertEqual((first["rx_pct"], first["tx_pct"], first["rx_errors"]), (10, 20, 2))
        self.assertEqual(second["status"], "counter_reset_or_wrap")
        self.assertNotIn("rx_pct", second)

    def test_duplicate_instant(self):
        row = dict(self.rows[0], timestamp="2026-12-01T13:30:00+05:30")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            list(summarize(self.rows + [row]))

    def test_speed_change(self):
        self.rows[1]["speed_mbps"] = "1000"
        self.assertEqual(next(summarize(self.rows))["status"], "speed_changed")

    def test_missing_timezone(self):
        self.rows[0]["timestamp"] = "2026-12-01T08:00:00"
        with self.assertRaisesRegex(ValueError, "Line 2"):
            list(summarize(self.rows))

    def test_cli(self):
        run = subprocess.run([sys.executable, "report.py", "samples.csv"], cwd=ROOT, capture_output=True, text=True, timeout=10)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(json.loads(run.stdout)[0]["tx_pct"], 20)
