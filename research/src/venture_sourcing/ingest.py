"""Read local announcement exports while preserving their source fields."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from .schema import Announcement


def read_announcements(path: str | Path) -> list[Announcement]:
    source = Path(path)
    if not source.exists():
        raise FileNotFoundError(source)

    if source.suffix.lower() == ".jsonl":
        rows = []
        with source.open(encoding="utf-8") as handle:
            for line_number, line in enumerate(handle, start=1):
                if not line.strip():
                    continue
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError as exc:
                    raise ValueError(f"Invalid JSON on line {line_number}: {exc}") from exc
    elif source.suffix.lower() == ".csv":
        with source.open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
    else:
        raise ValueError("Input must be a .jsonl or .csv file")

    return [Announcement.from_mapping(row) for row in rows]
