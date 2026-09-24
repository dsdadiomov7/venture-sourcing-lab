# Data Dictionary

## Provenance fields

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `source_url` | string | Yes | Direct URL for the public announcement |
| `title` | string | Yes | Announcement headline |
| `raw_text` | string | Yes | Preserved source text or permitted extract |
| `published_date` | date | Yes | Source publication date |
| `collection_timestamp` | datetime | Yes | UTC time the record was collected |

## Extracted fields

| Field | Type | Description |
| --- | --- | --- |
| `company_name` | string | Company name as stated by the source |
| `website` | string | Company website when explicitly supported |
| `headquarters` | string | Headquarters location stated by a source |
| `funding_date` | date | Financing date, when distinct from publication date |
| `funding_amount` | string | Funding amount as reported |
| `stage` | string | Financing stage as reported |
| `investors` | string | Participating or leading investors |
| `industry` | string | Source-supported market classification |
| `product_description` | string | Concise company/product description |
| `target_customer` | string | Intended buyer or user |
| `technology_category` | string | Generalized technology category |

## Derived fields

| Field | Type | Description |
| --- | --- | --- |
| `company_key` | string | Normalized company name used for matching |
| `stage_normalized` | category | Canonical funding stage |
| `funding_amount_usd` | numeric | Parsed nominal USD amount; no FX inference yet |
| `normalization_warnings` | string | Semicolon-separated quality flags |
| `duplicate_group_id` | string | Deterministic candidate financing-round group |
| `is_duplicate_article` | boolean | Whether an earlier record represents the same candidate round |
| `relevance_label` | category | Human label: high, medium, or low |
| `baseline_score` | numeric | Keyword baseline score |
| `baseline_label` | category | Baseline-predicted relevance |
| `baseline_evidence` | string | Matched terms and weights |
| `baseline_rank` | integer | Rank among unique financing rounds |

Missing or conflicting values must be flagged and left unresolved unless supported by evidence. The source URL and raw record remain the audit trail.
