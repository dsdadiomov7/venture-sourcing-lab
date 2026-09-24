"""Rebuild metadata EDA and blank independent reviewer packets, without network access."""
import argparse
import json
from pathlib import Path

from venture_sourcing.pilot_report import build_pilot

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "outputs/pilot")
    args = parser.parse_args()
    print(json.dumps(build_pilot(ROOT, args.output), indent=2))
