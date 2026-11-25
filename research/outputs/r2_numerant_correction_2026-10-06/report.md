# Numerant relevance correction

October 6, 2026. The reviewer explicitly corrected Numerant, Inc. (R2-012) from High to Medium in chat. The prior uploaded workbook and original test results remain unchanged. Current normalized labels are revision 3.

Current counts: 32 Low, 9 Medium, 7 High, and 2 Insufficient information. Funding stage, financing evidence and recency labels are unchanged. The correction supplies a relevance judgment; it does not independently verify company identity or financing details.

Metrics were recomputed from the original saved predictions. No training, inference rerun, feature updates or threshold changes occurred. Because the correction followed disclosure of results, these are sensitivity results, not a new independent test.

| Measure | Classifier original | Classifier corrected | Keywords original | Keywords corrected |
|---|---:|---:|---:|---:|
| Broad precision | 48.3% | 48.3% | 100.0% | 100.0% |
| Broad recall | 87.5% | 87.5% | 25.0% | 25.0% |
| Broad F1 | 62.2% | 62.2% | 40.0% | 40.0% |
| Three-class macro F1 | 32.9% | 33.3% | 33.6% | 33.2% |
| Accuracy | 43.8% | 43.8% | 68.8% | 68.8% |

Medium and High both count as relevant, so binary precision, recall and F1 are unchanged. Both models predict Low for Numerant, so exact accuracy is also unchanged. Class-specific denominators and graded ranking gains change.

| Model | K | Precision@K | Recall@K | Original NDCG@K | Corrected NDCG@K |
|---|---:|---:|---:|---:|---:|
| Trained classifier | 10 | 90.0% | 56.2% | 0.545 | 0.574 |
| Trained classifier | 20 | 65.0% | 81.2% | 0.672 | 0.703 |
| Keyword baseline | 10 | 56.4% | 35.2% | 0.606 | 0.631 |
| Keyword baseline | 20 | 41.8% | 52.3% | 0.628 | 0.642 |

The top-10 classifier shortlist still contains 9 Medium/High companies. Neither model has changed or improved from this label correction. Graded metric changes are caused solely by the revised human judgment. One reviewer, limited rationale, unresolved source checks and a small enriched sample continue to limit generalization.

Reproduce with `python research/scripts/record_numerant_correction.py`. This asserts one changed relevance row, unchanged financing labels, and unchanged broad-relevance metrics. Full per-class metrics, confusion matrices, confidence intervals, subgroup metrics and provenance are in metrics.json.
