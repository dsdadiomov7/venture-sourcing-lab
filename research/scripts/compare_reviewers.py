"""Validate separate JSON review exports and write pre-adjudication agreement."""
import argparse
import json
from pathlib import Path

from venture_sourcing.annotation import agreement_report, validate_packet_origin
from venture_sourcing.pilot import load_pilot

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reviewer_1", type=Path)
    parser.add_argument("reviewer_2", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    first = json.loads(args.reviewer_1.read_text())
    second = json.loads(args.reviewer_2.read_text())
    dataset = load_pilot(Path(__file__).resolve().parents[1] / "data/pilot/announcements.json")
    validate_packet_origin(first, dataset)
    validate_packet_origin(second, dataset)
    report = agreement_report(first, second)
    # Exclusive creation preserves earlier agreement/adjudication audit artifacts.
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2)
    print(f"Complete independent pairs: {report['paired_complete']} / {report['expected_records']}")
    print(report["note"])
