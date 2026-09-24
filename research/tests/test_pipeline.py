import json
import tempfile
import unittest
from pathlib import Path

from venture_sourcing.pipeline import run_pipeline


ROOT = Path(__file__).resolve().parents[1]


class PipelineTests(unittest.TestCase):
    def test_sample_pipeline_runs_end_to_end(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            summary = run_pipeline(
                ROOT / "data/raw/sample_announcements.jsonl",
                ROOT / "config/investment_thesis.json",
                temp / "canonical.csv",
                temp / "ranked.csv",
                temp / "summary.json",
            )
            self.assertEqual(summary["input_announcements"], 10)
            self.assertEqual(summary["duplicate_articles"], 1)
            self.assertTrue((temp / "canonical.csv").exists())
            self.assertTrue((temp / "ranked.csv").exists())
            saved = json.loads((temp / "summary.json").read_text())
            self.assertIn("Synthetic smoke-test", saved["evaluation_context"])


if __name__ == "__main__":
    unittest.main()
