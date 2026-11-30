import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from prepare_weekly_pool import route


class HealthcareScreenTests(unittest.TestCase):
    def test_buyer_and_workflow(self):
        cases = [
            ("Hospital radiology teams", "Diagnostic imaging", "Plan imaging sessions", "defer"),
            ("Providers and health plans", "Clinical administration", "Manage referrals", "keep"),
            ("Healthcare providers", "Patient administration", "Verify benefits and submit prior authorizations", "keep"),
            ("Clinics that bill insurers", "Medical billing", "Submit claims to carriers", "verify"),
            ("Accounts-payable teams", "Invoice automation", "Handles medical invoices in one example", "keep"),
            ("Hospitals, not insurers", "Medical scheduling", "Schedule visits", "verify"),
            ("", "Clinical data analysis", "Coordinate laboratory work", "verify"),
            ("", "", "", "verify"),
        ]
        for customer, product, workflow, expected in cases:
            with self.subTest(customer=customer):
                self.assertEqual(route(dict(customer=customer, product=product, workflow=workflow))[0], expected)

    def test_file_contract(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            rows = [
                dict(name="Keep", customer="Employers", product="Medical benefits software", website="https://example.com"),
                dict(name="Check", customer="", product="Clinical testing"),
                dict(name="Defer", customer="Hospitals", product="Imaging for clinical teams"),
            ]
            src, out = root / "input.json", root / "weekly"
            src.write_text(json.dumps(rows))
            cmd = [sys.executable, str(SCRIPTS / "prepare_weekly_pool.py"), str(src), str(out)]
            subprocess.run(cmd, check=True)
            self.assertEqual(json.loads((out / "frozen-inputs.json").read_text()), rows[:1])
            audit = json.loads((out / "screening-audit.json").read_text())
            self.assertEqual(audit["verify"], rows[1:2])
            self.assertEqual(audit["defer"], rows[2:])
            self.assertEqual(len(audit["decisions"]), 3)
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)


if __name__ == "__main__":
    unittest.main()
