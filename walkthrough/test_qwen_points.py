"""Offline tests for the 100-point rubric and the two weekly ranking orders."""

import csv
import json
import math
import sys
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import test_companies as cli
import run_local_llm
from qwen_points import PROMPT, assess, points_for, rank_views, yes_support


def answer(word):
    return {
        "model": run_local_llm.MODEL,
        "done": True,
        "done_reason": "length",
        "message": {"role": "assistant", "content": word},
        "logprobs": [{"token": word, "top_logprobs": [{"token": word, "logprob": 0}]}],
    }


class RubricTests(unittest.TestCase):
    def test_awards(self):
        all_yes = {key: 1 for key in PROMPT["questions"]}
        self.assertEqual(points_for(all_yes, True), PROMPT["weights"])
        self.assertEqual(sum(points_for(all_yes).values()), 95)
        self.assertEqual(sum(points_for(dict.fromkeys(all_yes, 0.5)).values()), 47.5)
        no_parent = dict.fromkeys(all_yes, 1)
        no_parent.update(insurance=0, benefits=0, automation=0, evidence=0)
        self.assertEqual(sum(points_for(no_parent).values()), 0)

    def test_missing_and_invalid_support(self):
        item = answer("Yes")
        item["logprobs"][0]["top_logprobs"] = [
            {"token": w, "logprob": math.log(0.5)} for w in ("Yes", "No")
        ]
        self.assertAlmostEqual(yes_support(item), 0.5)
        del item["logprobs"]
        with self.assertRaises(RuntimeError):
            yes_support(item)
        replies = {key: answer("No") for key in PROMPT["questions"]}
        replies["fit"] = answer("Maybe")
        self.assertIsNone(assess(replies))

    def test_both_orders_and_missing_values(self):
        rows = [
            {"qwen_raw": raw, "qwen_points": points}
            for raw, points in [(1, 5), (1, 20), (0.3, 60), (1, 20), (0.3, 20),
                                (None, 20), (1, None), (1, 0), (None, None)]
        ]
        rank_views(rows)
        self.assertEqual([r["qwen_default_rank"] for r in rows], [3, 1, 6, 2, 7, None, 5, 4, None])
        self.assertEqual([r["qwen_points_first_rank"] for r in rows], [6, 2, 1, 3, 4, 5, None, 7, None])

    def test_story_requires_name_and_url(self):
        with TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "test.csv"
            header = "name,stage,customer,product,workflow,customer_name,customer_story_url\n"
            for pair in (",https://example.org/story", "Buyer,", "Buyer,invalid"):
                csv_path.write_text(header + "Example,Seed,Buyer,Software,Claims," + pair)
                with self.assertRaises(ValueError):
                    cli.read_input(csv_path, include_stories=True)

    def test_full_csv_with_local_responses(self):
        class MockOllama:
            def inspect(self):
                return {"digest": "example", "ollama_version": "test"}

            def fingerprint(self):
                return {"digest": "example"}

            def call(self, path, payload):
                if payload.get("logprobs"):
                    return answer("Yes")
                source = json.loads(payload["messages"][1]["content"])["source_text"]
                content = {"label": "medium", "score": 0.7, "evidence": source.splitlines()[0]}
                return {"model": run_local_llm.MODEL, "done": True, "done_reason": "stop",
                        "message": {"role": "assistant", "content": json.dumps(content)}}

        with TemporaryDirectory() as tmp:
            source = Path(tmp) / "companies.csv"
            output = Path(tmp) / "ranked.csv"
            source.write_text("name,stage,customer,product,workflow,customer_name,customer_story_url\n"
                              "A,Seed,Carrier,Software,Claims,,\n"
                              "B,Seed,Carrier,Software,Claims,Buyer,https://example.org/case\n")
            args = ["test_companies.py", str(source), "--qwen-points", "--out", str(output)]
            with patch.object(run_local_llm, "LocalOllama", MockOllama), patch.object(sys, "argv", args):
                with redirect_stdout(StringIO()):
                    cli.main()
            with output.open() as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual([float(r["qwen_points"]) for r in rows], [95, 100])
            for key in ("qwen_default_rank", "qwen_points_first_rank"):
                self.assertEqual([r[key] for r in rows], ["2", "1"])


if __name__ == "__main__":
    unittest.main()
