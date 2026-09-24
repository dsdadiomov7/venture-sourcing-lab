# Public discovery pilot v0.2

`announcements.json` is the versioned source manifest. It contains 50 separately
opened issuer announcements from 2025, covering 48 companies and 48 round families.
It is separate from `data/raw/sample_announcements.jsonl`, the synthetic fixture.

## Schema

| Field | Meaning |
| --- | --- |
| id | Stable announcement identifier; never use row position for joins |
| company | Issuer name as interpreted from the source |
| date | Source publication date, not necessarily financing close date |
| source_url | Individually opened issuer page or issuer-authored wire release |
| stage | Disclosed stage; extensions are retained explicitly |
| amount_millions | Disclosed amount in millions of original currency, null if unavailable |
| currency | Provisional ISO code from source/context; null if unresolved |
| amount_basis | Round, component, update, lower bound, mixed debt/equity, extension, prior-year or undisclosed |
| round_family | Explicit linkage for earlier and later announcements of a known round |
| sector | Assistant-assigned exploratory category, not a relevance label |
| summary | Short assistant paraphrase, not raw article text or a model input |
| notes | Ambiguities, source-date differences and amount interpretation |
| incremental/equity/debt/combined amounts | Optional separate facts when the source explicitly supports them |

Dataset-level fields record collection method, source access date, sampling method,
text basis, human-verification status and model-input ineligibility. The builder
computes a SHA-256 of the unchanged source manifest. The hash is not a hash of
an archived original article; no such article archive exists in this milestone.

## Interpretation and corrections

- Every record awaits human source verification. No relevance labels are supplied.
- Most sources are hosted on PR Newswire (39/50); selection is not representative.
- Summaries and exploratory sector tags are hidden from reviewer packets.
- Preserve publication/close-date distinctions and financing structure. Do not sum
  initial and updated round totals or mix unresolved currency amounts into USD.
- Do not infer headquarters from a press-release dateline. Investor lists,
  headquarters and full extraction evidence remain incomplete in this pilot.
- Correct via a documented reviewed revision while preserving this version in git.
- No source is approved for bulk scraping or full-text republication by its inclusion.
- Reserve these company groups for development, not the final held-out test.

## Rebuild

From `research/`: `PYTHONPATH=src python scripts/build_pilot.py`.

Blank reviewer templates and descriptive outputs are generated under `outputs/pilot`.
Completed reviewer exports and agreement/adjudication artifacts are excluded from
git by default. Retain those files in approved study storage with appropriate access.
