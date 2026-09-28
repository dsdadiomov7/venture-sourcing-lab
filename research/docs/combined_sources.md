# SEC and news discovery

The research dataset now has two independent source components: news announcements
and recent SEC Form D / D/A search records with bounded original-filing retrieval.
SEC candidates do not require a matching press release. Use
`data/life_health/combined_2026-09-27.json` as the active combined discovery manifest.
It references immutable source snapshots by content hash; the loader returns one
pool with distinct source record IDs and explicit `source_kind` values.

## What the integration means

- `sec_2026-09-27.json` is collected directly from official SEC search and document
  endpoints, independently of Google News. Its as-of date matches the news snapshot;
  the filing window is June 30–September 27, 2026. Collection took place September 28.
- The collector requests the Form D family (`forms=D`), which includes D/A.
  Combining `D,D/A` in SEC search adds an amendment-only filter, so the collector
  deliberately avoids that combination and retains each returned actual form type.
- Each SEC record keeps its accession, indexed issuer identities, CIK, filing date,
  amendment status, original filing link and discovery queries. Successfully retrieved
  documents additionally retain selected issuer-reported structured fields, industry,
  first-sale date, offered amount, cumulative sold amount, remaining amount and a
  document hash. These are not treated as verified funding rounds.
- Offered, sold and remaining amounts remain distinct. Amendments are not added to
  previous sales; the explicit predecessor accession is retained when provided.
  Filing date is not a funding close or announcement date. A filing is not proof
  that a company is still fundraising.
- Pooled investment funds, debt without confirmed equity and business combinations
  are kept in the audit with exclusion reasons. Amendments, old first-sale dates,
  sales yet to occur and missing documents stay separate from the new-notice review
  queue. A name suggesting a fund is only a retrieval-priority flag, not a confirmed
  fund classification.
- Exact names after legal-suffix normalization, within a 90-day date distance, create
  provisional news links. The pipeline never silently merges identities/rounds or
  copies a news stage or amount into SEC fields. Aliases and legal entity/brand
  differences can produce missed links. No match means no match in this news
  snapshot, not no press coverage anywhere.
- SEC full-text query membership does not establish an insurance use case. Health
  searches include clinical, biotech and medical-device businesses. Human review must
  establish a life/health insurer, payer or relevant benefits workflow and an eligible
  stage. Form D itself has no standardized venture Series A/B field.

## Reproduce from the repository root

```bash
PYTHONPATH=research/src python research/scripts/collect_recent_sec.py \
  --as-of 2026-09-27 \
  --news research/data/life_health/expanded_2026-09-27.json \
  --checkpoint /tmp/venture-sec-checkpoints \
  --max-filings 80 --skip-fundlike-documents \
  --output research/data/life_health/my_sec_snapshot.json

PYTHONPATH=research/src python research/scripts/build_combined_discovery.py \
  --news research/data/life_health/expanded_2026-09-27.json \
  --sec research/data/life_health/my_sec_snapshot.json \
  --manifest research/data/life_health/my_combined_manifest.json \
  --review-output research/outputs/my_sec_review --target 50
```

Use a descriptive project/contact User-Agent via `--user-agent`. The checked run
identified this project's GitHub contact URL. Search requests are sequential. Original documents use batches of at most two
concurrent requests, with a pause after each uncached response, bounded response
sizes and timeouts. A denial stops new batches; an already in-flight request may finish. HTTP 403/429 stops
that run without access-bypass retries. Failed and successful requests are cached
with timestamps, URLs and hashes; cached failures stay visible. The script retries a server error/timeout at most once, preserves both attempts,
and never retries an access denial or rate limit. Max pages and documents are explicit
limits; unsuccessful/incomplete queries prevent a complete-coverage claim.
The original XML cache is local; committed outputs retain selected business fields,
not personal addresses or signatures. Exact snapshot reproduction uses the committed
metadata and hashes, since the live search index can change.

To load the combined pool in Python:

```python
from venture_sourcing.combined_sources import load_discovery
pool = load_discovery('research/data/life_health/combined_2026-09-27.json')
# pool['records'] includes both news and SEC records, preserving their source IDs.
```

Both component JSON files must be alongside the manifest. Changed component hashes,
date scopes or duplicate record IDs are rejected. `compare_models.py` accepts this
manifest as `--dataset`; actual model evaluation still requires a curated, verified,
human-labeled corpus and a frozen company-group split. The discovery manifest alone
is not training data.

## Review and subsequent model eligibility

`outputs/life_health_sec_2026-09-27/` holds additional SEC-specific R1/R2 packets.
The queue uses retrieved new notices, one primary CIK per queue, and omits known
calibration-pilot company names. It prefers records with no provisional news match.
The two reviewers receive identical records in different orders, original filing
links and as-filed facts. Relevance scores and stage remain blank. Existing news
review packets and any user exports are untouched. Download progress before closing;
use `compare_focused_reviewers.py` with the relevant batch directory to validate
paired exports. Unknown stage is insufficient evidence, not an automatic low label.

A SEC-linked record can enter a later curated model corpus only after an independently
verified new funding event and eligible stage are documented. In addition to the
existing source-text and human-label requirements, add `funding_verification`:

```json
{
  "verified": true,
  "reviewer_id": "actual-human-reviewer",
  "source_url": "https://issuer.example/dated-funding-announcement",
  "source_published_date": "2026-09-01",
  "funding_date": "2026-09-01",
  "stage": "series a",
  "evidence": "Exact supporting source passage goes here"
}
```

This is a schema illustration, not a completed verification. Evidence may come from
another dated primary source establishing the round; a press release is not mandatory.
The evidence stage must match the curated stage, source publication cannot be after
the snapshot, and funding must fall inside the recency window. Amendments alone cannot
qualify as new independent rounds. Source text must be approved original text with a
matching hash, not the generated metadata title or an assistant summary. All records
from the same verified company, round and CIK must stay together across source types.
The validator now rejects shared CIKs across train/validation/test even when company
names differ. All discovered stage fields remain unknown until that human work occurs.

The original SEC bulk ingestion for 2025 remains available for historical studies.
Current discovery is a convenience sample, not a global census; SEC filing coverage
also differs from press coverage. Report source composition and reviewed class counts
before drawing model-performance conclusions.

Official references:
- https://www.sec.gov/edgar/search/
- https://www.sec.gov/files/Form_D.pdf
- https://www.sec.gov/about/developer-resources
