"""Transparent keyword-and-rule baseline for relevance ranking."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


TEXT_FIELDS = ("title", "raw_text", "industry", "product_description", "target_customer", "technology_category")


def load_thesis(path: str | Path) -> dict[str, Any]:
    with Path(path).open(encoding="utf-8") as handle:
        return json.load(handle)


def score_record(record: dict[str, Any], thesis: dict[str, Any]) -> dict[str, Any]:
    text = " ".join(str(record.get(field, "")) for field in TEXT_FIELDS).lower()
    contributions: list[tuple[str, float]] = []

    for keyword, weight in thesis["positive_keywords"].items():
        if keyword.lower() in text:
            contributions.append((keyword, float(weight)))
    for keyword, weight in thesis["negative_keywords"].items():
        if keyword.lower() in text:
            contributions.append((keyword, float(weight)))

    stage = str(record.get("stage_normalized", "unknown"))
    if stage in thesis.get("preferred_stages", []):
        contributions.append((f"stage:{stage}", float(thesis.get("stage_fit_weight", 0))))

    score = sum(weight for _, weight in contributions)
    if score >= float(thesis["high_threshold"]):
        label = "high"
    elif score >= float(thesis["medium_threshold"]):
        label = "medium"
    else:
        label = "low"

    output = dict(record)
    output["baseline_score"] = round(score, 3)
    output["baseline_label"] = label
    output["baseline_evidence"] = "; ".join(f"{term} ({weight:+g})" for term, weight in contributions)
    return output


def rank_records(records: list[dict[str, Any]], thesis: dict[str, Any]) -> list[dict[str, Any]]:
    scored = [score_record(record, thesis) for record in records]
    scored.sort(key=lambda row: (row["baseline_score"], row.get("published_date", "")), reverse=True)
    for rank, row in enumerate(scored, start=1):
        row["baseline_rank"] = rank
    return scored

