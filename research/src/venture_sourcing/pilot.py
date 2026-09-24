"""Auditable metadata-only pilot, deliberately separate from the model corpus."""
from __future__ import annotations

import hashlib
import json
import math
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from statistics import median
from urllib.parse import urlparse

from .normalize import normalize_company_name


def load_pilot(path: str | Path) -> dict:
    payload = Path(path).read_bytes()
    dataset = json.loads(payload)
    if dataset.get("model_input_eligible") is not False or dataset.get("full_text_retained") is not False:
        raise ValueError("This loader accepts only explicitly non-model, metadata-only pilots")
    ids, urls = set(), set()
    allowed_bases = {"round", "round_component", "round_total_update", "lower_bound", "lower_bound_round_update", "mixed_debt_equity", "incremental_extension", "prior_year_round", "undisclosed"}
    for row in dataset["records"]:
        for field in ("id", "company", "date", "stage", "sector", "source_url", "summary", "amount_basis"):
            if not isinstance(row.get(field), str) or not row[field].strip():
                raise ValueError(f"Missing field {field}")
        date.fromisoformat(row["date"])
        if row["id"] in ids or row["source_url"] in urls:
            raise ValueError("Duplicate record ID or URL")
        if urlparse(row["source_url"]).scheme != "https" or not urlparse(row["source_url"]).hostname:
            raise ValueError("Source must be an HTTPS URL")
        if row["amount_basis"] not in allowed_bases:
            raise ValueError("Unknown amount basis")
        if row.get("currency") not in (None, "USD", "EUR", "GBP", "AUD", "CAD"):
            raise ValueError("Unrecognized currency")
        amount = row.get("amount_millions")
        if amount is not None and (isinstance(amount, bool) or not isinstance(amount, (int, float)) or not math.isfinite(amount) or amount <= 0):
            raise ValueError("Amount must be a positive finite number or null")
        if row.get("relevance_label"):
            raise ValueError("Pilot records must not contain invented relevance labels")
        ids.add(row["id"])
        urls.add(row["source_url"])
    dataset["sha256"] = hashlib.sha256(payload).hexdigest()
    return dataset


def group_key(row: dict) -> str:
    return row.get("round_family") or row["id"]


def latest_round_records(records: list[dict]) -> list[dict]:
    """Keep history intact; choose only the latest announcement for descriptive round amounts."""
    groups = defaultdict(list)
    for row in records:
        groups[group_key(row)].append(row)
    return [max(group, key=lambda x: (x["date"], x["id"])) for _, group in sorted(groups.items())]


def summarize_pilot(dataset: dict) -> dict:
    rows = dataset["records"]
    representatives = latest_round_records(rows)
    comparable = [r for r in representatives if r.get("currency") == "USD"
                  and r.get("amount_millions") is not None
                  and r["amount_basis"] in {"round", "round_component", "round_total_update"}]
    amounts = [r["amount_millions"] for r in comparable]
    sources = Counter(urlparse(r["source_url"]).hostname for r in rows)
    months = {f"2025-{month:02d}": 0 for month in range(1, 13)}
    months.update(Counter(r["date"][:7] for r in rows))
    families = defaultdict(list)
    for row in rows:
        families[group_key(row)].append(row["id"])
    counts = lambda field: dict(sorted(Counter(r[field] for r in rows).items()))
    return {
        "dataset_id": dataset["dataset_id"], "source_sha256": dataset["sha256"],
        "announcements": len(rows), "companies": len({normalize_company_name(r["company"]) for r in rows}),
        "round_families": len(representatives), "full_text_records": 0, "human_labeled_records": 0,
        "model_evaluation_eligible_records": 0,
        "sector_counts": counts("sector"), "stage_counts": counts("stage"),
        "publication_month_counts": dict(sorted(months.items())), "source_host_counts": dict(sorted(sources.items())),
        "amount_basis_counts": counts("amount_basis"),
        "missing_amount": sum(r.get("amount_millions") is None for r in rows),
        "unknown_currency_with_amount": sum(r.get("amount_millions") is not None and r.get("currency") is None for r in rows),
        "records_with_quality_notes": sum(bool(r.get("notes")) for r in rows),
        "repeat_round_families": {k: v for k, v in families.items() if len(v) > 1},
        "comparable_usd_rounds": len(amounts), "comparable_usd_ids": [r["id"] for r in comparable],
        "excluded_from_amount_statistics": [r["id"] for r in representatives if r not in comparable],
        "median_comparable_usd_millions": median(amounts) if amounts else None,
        "amount_histogram": {
            "Under $10M": sum(a < 10 for a in amounts),
            "$10M to under $25M": sum(10 <= a < 25 for a in amounts),
            "$25M to under $50M": sum(25 <= a < 50 for a in amounts),
            "$50M and above": sum(a >= 50 for a in amounts),
        },
        "interpretation": "Provisional descriptive metadata, pending human checks. Search-selected convenience sample, not market estimates or model results.",
        "model_metrics": None,
    }


def assert_model_ready(dataset: dict) -> None:
    if dataset.get("model_input_eligible") is not True or dataset.get("text_basis") != "original_source_text":
        raise ValueError("Original permitted source text is required; pilot paraphrases cannot be used for model evaluation")
    if dataset.get("human_verification_status") != "verified":
        raise ValueError("Human verification is required")
