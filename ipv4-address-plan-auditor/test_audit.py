import io
import subprocess
import sys
import unittest
from pathlib import Path

from audit import audit


class AuditTests(unittest.TestCase):
    def check(self, *rows):
        return audit(io.StringIO("site,vlan,cidr,gateway\n" + "\n".join(rows)))

    def test_adjacent_allocations(self):
        self.assertEqual(self.check("lab-a,10,192.0.2.0/25,192.0.2.1", "lab-b,20,192.0.2.128/25,192.0.2.129"), [])

    def test_invalid_gateway_and_overlap(self):
        issues = self.check("lab-a,10,192.0.2.0/25,192.0.2.1", "lab-b,20,192.0.2.64/26,192.0.2.64")
        self.assertEqual(len(issues), 2)
        self.assertIn("not usable", issues[0])
        self.assertIn("overlap", issues[1])

    def test_vlan_and_host_bits(self):
        issues = self.check("lab-a,0,192.0.2.3/25,192.0.2.4")
        self.assertIn("VLAN", issues[0])
        self.assertIn("IPv4 network", issues[1])

    def test_point_to_point(self):
        self.assertEqual(self.check("lab-a,10,192.0.2.0/31,192.0.2.0"), [])

    def test_demo_cli(self):
        root = Path(__file__).resolve().parent
        run = subprocess.run([sys.executable, "audit.py", "sample.csv"], cwd=root, capture_output=True, text=True, timeout=10)
        self.assertEqual(run.returncode, 1)
        self.assertIn("2 issue(s)", run.stdout)
