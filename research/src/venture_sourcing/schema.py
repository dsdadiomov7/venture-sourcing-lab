"""Canonical fields and lightweight record validation."""

from __future__ import annotations

from dataclasses import dataclass, fields
from typing import Any


@dataclass
class Announcement:
    source_url: str
    title: str
    raw_text: str
    published_date: str
    collection_timestamp: str
    company_name: str = ""
    website: str = ""
    headquarters: str = ""
    funding_date: str = ""
    funding_amount: str = ""
    stage: str = ""
    investors: str = ""
    industry: str = ""
    product_description: str = ""
    target_customer: str = ""
    technology_category: str = ""
    relevance_label: str = ""

    @classmethod
    def from_mapping(cls, value: dict[str, Any]) -> "Announcement":
        allowed = {field.name for field in fields(cls)}
        payload = {key: value.get(key, "") for key in allowed}
        missing = [key for key in ("source_url", "title", "raw_text", "published_date", "collection_timestamp") if not payload[key]]
        if missing:
            raise ValueError(f"Missing required fields: {', '.join(missing)}")
        return cls(**payload)

    def to_dict(self) -> dict[str, Any]:
        return {field.name: getattr(self, field.name) for field in fields(self)}
