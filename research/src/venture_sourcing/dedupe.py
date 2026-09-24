"""Conservative duplicate grouping for announcements about the same round."""

from __future__ import annotations

import hashlib
from typing import Any


def duplicate_group_id(record: dict[str, Any]) -> str:
    company = record.get("company_key", "")
    stage = record.get("stage_normalized", "unknown")
    amount = record.get("funding_amount_usd")
    date_value = record.get("funding_date") or record.get("published_date") or ""
    month = str(date_value)[:7]
    amount_bucket = "unknown" if amount is None else str(round(float(amount), -3))
    signature = "|".join((company, stage, amount_bucket, month))
    return hashlib.sha1(signature.encode("utf-8")).hexdigest()[:12]


def mark_duplicates(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: dict[str, int] = {}
    output = []
    for record in records:
        row = dict(record)
        group_id = duplicate_group_id(row)
        occurrence = seen.get(group_id, 0)
        seen[group_id] = occurrence + 1
        row["duplicate_group_id"] = group_id
        row["is_duplicate_article"] = occurrence > 0
        output.append(row)
    return output
