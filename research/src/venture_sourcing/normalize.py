"""Auditable normalization functions for funding announcements."""

from __future__ import annotations

import re
from datetime import datetime
from typing import Any


CORPORATE_SUFFIXES = re.compile(r"\b(incorporated|inc|llc|ltd|limited|corp|corporation|company|co)\b\.?", re.I)

STAGE_ALIASES = {
    "pre seed": "pre-seed",
    "pre-seed": "pre-seed",
    "seed": "seed",
    "series a": "series a",
    "series b": "series b",
    "series c": "series c",
    "series d": "series d",
    "growth": "growth",
    "venture": "venture - unspecified",
}


def normalize_whitespace(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def normalize_company_name(value: Any) -> str:
    name = normalize_whitespace(value)
    name = CORPORATE_SUFFIXES.sub("", name)
    name = re.sub(r"[^a-zA-Z0-9& -]", "", name)
    return normalize_whitespace(name).lower()


def normalize_stage(value: Any) -> str:
    stage = normalize_whitespace(value).lower().replace("_", "-")
    stage = re.sub(r"\s+round$", "", stage)
    return STAGE_ALIASES.get(stage, stage or "unknown")


def parse_amount_usd(value: Any) -> float | None:
    if value in (None, ""):
        return None
    if isinstance(value, (int, float)):
        return float(value)

    text = normalize_whitespace(value).lower().replace(",", "")
    match = re.search(r"(-?\d+(?:\.\d+)?)\s*(billion|million|thousand|bn|b|mm|m|k)?", text)
    if not match:
        return None
    amount = float(match.group(1))
    multiplier = {
        "billion": 1_000_000_000,
        "bn": 1_000_000_000,
        "b": 1_000_000_000,
        "million": 1_000_000,
        "mm": 1_000_000,
        "m": 1_000_000,
        "thousand": 1_000,
        "k": 1_000,
        None: 1,
    }[match.group(2)]
    return amount * multiplier


def normalize_date(value: Any) -> str:
    text = normalize_whitespace(value)
    if not text:
        return ""
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%B %d, %Y", "%b %d, %Y"):
        try:
            return datetime.strptime(text, fmt).date().isoformat()
        except ValueError:
            pass
    return text


def normalize_record(record: dict[str, Any]) -> dict[str, Any]:
    normalized = dict(record)
    normalized["company_key"] = normalize_company_name(record.get("company_name"))
    normalized["stage_normalized"] = normalize_stage(record.get("stage"))
    normalized["funding_amount_usd"] = parse_amount_usd(record.get("funding_amount"))
    normalized["published_date"] = normalize_date(record.get("published_date"))
    normalized["funding_date"] = normalize_date(record.get("funding_date"))
    normalized["normalization_warnings"] = _warnings(normalized)
    return normalized


def _warnings(record: dict[str, Any]) -> str:
    warnings = []
    if not record.get("company_key"):
        warnings.append("missing_company")
    if record.get("stage_normalized") == "unknown":
        warnings.append("missing_stage")
    if record.get("funding_amount_usd") is None:
        warnings.append("missing_or_unparsed_amount")
    return ";".join(warnings)
