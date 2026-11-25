# Source screening and next development batch — October 14, 2026

The research pipeline now flags event and identity problems before relevance review. Eight companies have new company-sourced descriptions. This is post-test development work, not a measured ranking improvement. No model was retrained and the live website was not changed.

## What changed

- Added `src/venture_sourcing/source_screening.py`, a non-destructive screening module. Contract/order, debt/project-finance, public-market/acquisition, cancellation and token-sale headlines receive review flags. Mixed financing/contract headlines remain ambiguous. Potential fund, SPV and asset names receive review flags rather than being silently discarded.
- Added an evidence gate for company descriptions. A researched match must have a legal-name anchor on the company domain, a company LinkedIn identity/link, an exact domain-name match, or a matching company-published announcement. Similar names alone are insufficient. These checks validate a recorded analyst decision; they do not independently establish truth or automate web research.
- Added `scripts/prepare_screening_development.py`. It excludes prior development/review identities and both completed tests, applies an evidence-backed alias merge, checks for newly discovered prior identity/domain overlap, and builds a label-free development packet.
- Kept funding eligibility separate from public-fit relevance. SEC amounts sold never become round sizes. SEC stages remain unknown. A relevant company may enter a discovery review even while its financing needs verification.

## Archived-frame audit

| Measure | Count |
|---|---:|
| Companies in archived reconciled frame | 616 |
| Additional prior-review exclusions | 100 |
| Remaining before alias reconciliation | 516 |
| Supported alias merges | 1 |
| Remaining development identities | 515 |
| SEC-containing identities | 372 |
| News-only identities | 143 |
| Companies with event-type review flags | 13 |
| Companies with possible vehicle/asset name flags | 5 |
| Companies enriched for this first review | 8 |
| SEC-containing companies in the review | 5 |
| News-only companies in the review | 3 |
| Company-supported recent early-stage rounds | 2 |
| Automatic record deletions | 0 |

Flag counts overlap. The remaining 507 companies were **not enriched in this pass**; this is not evidence that they lack websites. The original archived frame had already excluded older reviewed identities; this pass additionally excludes F1 and U5 identities. Unknown aliases may still exist in unresearched rows. The eight enriched rows received a second check after adding website identities.

The frame is the October 9 collector snapshot, with its original July 12–October 9 selection window. This script evaluates recency as of October 14 using a 90-day window. It does not assert that the feed was refreshed today or that these companies were newly founded.

## Identity and source findings

- **RiskScout / VeriLeaf, Inc.:** the company's [LinkedIn profile](https://www.linkedin.com/company/verileaf) explicitly states the rebrand and links to RiskScout. One SEC identity and one news identity are grouped for development; their distinct events and original IDs remain preserved. No financing events were declared duplicates solely because the company matched.
- **Oliver Software, Inc.:** the legal name appears on [getoliver.com](https://getoliver.com/) and its terms. This website describes veterinary practice software. Similarly named insurance software was not substituted. The veterinary example is retained as a cross-sector comparison without a suggested relevance label.
- **Tundr:** its [company announcement](https://tundr.tech/notizie-e-approfondimenti/tundr-chiude-un-series-a-da-11-6-milioni) supports Series A, dated September 21, 2026. The syndicated collector date is September 29. The description is an English paraphrase of Italian product and announcement pages. AI capability is not asserted without evidence.
- **Baselayer:** its [company announcement](https://baselayer.com/resources/baselayer-series-a-agentic-identity-suite/) supports Series A. The body dateline is September 22, 2026, while the page header says September 28. Both dates are retained; the event date uses the dateline. Neither a closed announcement nor SEC notice establishes an open raise.

Company pages were checked October 14, 2026. Descriptions are analyst paraphrases of public marketing/product evidence, not independently tested product capabilities. Company descriptions and human interpretations must remain distinguishable. SEC primary XML pages for four researched issuers were inaccessible to the web tool. Their archived filing metadata remains available, but current filing retrieval and independent CIK-to-domain verification are not claimed.

## What David does next

Open `review.html` and return eight public-fit ratings in the conversation, using the D6 IDs. High / Medium / Low / Unknown are all valid. Add the specific workflow for a Medium rating. These are capability ratings, not confidence in funding and not confidential vendor-selection priorities. There are no suggested labels or model predictions in the review.

The packet has no labels. `labels-template.json` is a separate blank return format and records the exact packet hash. Freeze the returned labels in a new versioned file. Never substitute assistant judgments or optional private priority for the human public-fit label.

## Next model-development experiment

1. Use these eight examples to clarify the new public-fit labeling scope, especially transferable general enterprise automation versus unsupported generic AI claims. They are development examples and are not reusable as a fresh holdout.
2. Expand the sourced development set with additional insurance/benefits, enterprise-automation and cross-sector examples, retaining both SEC and news and the enrichment failures. Aim for at least 50 newly scoped, labeled development identities with enough examples in each represented class; eight alone are not enough for a useful trained comparison. Deliberately selected examples do not estimate population relevance prevalence.
3. Train a small supervised model using company descriptions as inputs and these separately versioned public-fit labels as targets. Compare TF-IDF plus logistic regression against a local MiniLM embedding classifier under grouped cross-validation, with keyword rules as a baseline. Keep model selection within development data. Existing R1/R2 labels reflect the older scope and cannot silently be treated as new-scope labels. The 15 strategic calibration ratings also cannot silently replace public-fit labels.
4. Select features, hyperparameters, thresholds and the missing-description policy using development results, then freeze them. Evaluate on a new untouched, independently labeled company sample. Report precision, recall, F1, precision@10, recall@10, NDCG@10, source coverage and abstentions. Preserve F1 and U5 as the historical results already obtained. If reporting end-to-end collection performance, include screened-out and unenriched records in the accounting rather than measuring only easy enriched survivors.

This task has completed the screening implementation and initial sourced development packet. Training and any performance-improvement claim still require new-scope human labels and a larger development sample. The failed U5 improvement claim is not erased by changing the data pipeline.

## Reproduce and verify

From the repository root, using the existing Python research environment:

```bash
python -m unittest discover -s research/tests -p test_source_screening.py -v
python research/scripts/prepare_screening_development.py --output research/outputs/screening_development_reproduction
```

The output directory must be new. No network calls, downloads, paid APIs or training occur. The script uses existing research dependencies through the shared identity utility. `manifest.json` hashes the inputs, implementation and generated files. `validation.json` records regression checks and preservation of all 161 pre-existing local research files. HTML structure was checked; a browser-rendering engine was not available for visual rendering.

## Collector code inspected

Read-only inspection of GitHub main on October 14, 2026:

- `lib/funding-collector.ts`, blob `e8a06809a587766f0697c55aa8a7404069ee2629`
- `lib/funding-parser.ts`, blob `2cc8b6d5ee2322f0679eb667169aff835a8eeffa`

The live parser already excludes explicit pooled funds and debt-only SEC offerings. Its headline checks can still admit contracts or other money events. This new research layer preserves those signals with flags. Porting the reviewed behavior into the hosted collector is a separate integration step; this package does not deploy or alter live collection or access.
