#!/usr/bin/env python3
"""Run the initial project pipeline against a JSONL or CSV source file."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from venture_sourcing.pipeline import run_pipeline


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=PROJECT_ROOT / "data/raw/sample_announcements.jsonl")
    parser.add_argument("--thesis", type=Path, default=PROJECT_ROOT / "config/investment_thesis.json")
    parser.add_argument("--processed", type=Path, default=PROJECT_ROOT / "data/processed/canonical_announcements.csv")
    parser.add_argument("--ranked", type=Path, default=PROJECT_ROOT / "outputs/ranked_opportunities.csv")
    parser.add_argument("--summary", type=Path, default=PROJECT_ROOT / "outputs/run_summary.json")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    result = run_pipeline(args.input, args.thesis, args.processed, args.ranked, args.summary)
    print(json.dumps(result, indent=2))
