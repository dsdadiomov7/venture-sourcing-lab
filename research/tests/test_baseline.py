import json
import unittest
from pathlib import Path

from venture_sourcing.baseline import score_record


ROOT = Path(__file__).resolve().parents[1]


class BaselineTests(unittest.TestCase):
    def test_relevant_company_scores_above_unrelated_company(self):
        thesis = json.loads((ROOT / "config/investment_thesis.json").read_text())
        relevant = score_record(
            {"title": "Benefits platform", "raw_text": "Benefits navigation and leave management", "stage_normalized": "series a"},
            thesis,
        )
        unrelated = score_record(
            {"title": "Gaming studio", "raw_text": "Consumer gaming company", "stage_normalized": "series a"},
            thesis,
        )
        self.assertGreater(relevant["baseline_score"], unrelated["baseline_score"])
        self.assertEqual(relevant["baseline_label"], "high")
        self.assertEqual(unrelated["baseline_label"], "low")


if __name__ == "__main__":
    unittest.main()
