"""End-to-end baseline pipeline."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

from .baseline import load_thesis, rank_records
from .dedupe import mark_duplicates
from .evaluate import classification_metrics, ndcg_at_k, precision_at_k, recall_at_k
from .ingest import read_announcements
from .normalize import normalize_record


def run_pipeline(input_path: str | Path, thesis_path: str | Path, processed_path: str | Path, ranked_path: str | Path, summary_path: str | Path) -> dict[str, Any]:
    announcements = read_announcements(input_path)
    normalized = [normalize_record(item.to_dict()) for item in announcements]
    canonical = mark_duplicates(normalized)
    unique_rounds = [row for row in canonical if not row["is_duplicate_article"]]
    ranked = rank_records(unique_rounds, load_thesis(thesis_path))

    _write_csv(canonical, processed_path)
    _write_csv(ranked, ranked_path)

    labeled = [row for row in ranked if row.get("relevance_label") in {"low", "medium", "high"}]
    summary: dict[str, Any] = {
        "input_announcements": len(announcements),
        "canonical_records": len(canonical),
        "unique_rounds": len(unique_rounds),
        "duplicate_articles": len(canonical) - len(unique_rounds),
        "labeled_records": len(labeled),
        "thesis_version": load_thesis(thesis_path).get("version"),
        "evaluation_context": "Synthetic smoke-test data; metrics are implementation checks, not research findings.",
    }
    if labeled:
        truth = [row["relevance_label"] for row in labeled]
        predictions = [row["baseline_label"] for row in labeled]
        summary["classification"] = classification_metrics(truth, predictions)
        summary["ranking"] = {
            "precision_at_10": precision_at_k(truth, 10),
            "recall_at_10": recall_at_k(truth, 10),
            "ndcg_at_10": ndcg_at_k(truth, 10),
        }

    destination = Path(summary_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def _write_csv(records: list[dict[str, Any]], path: str | Path) -> None:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(records).to_csv(destination, index=False)
