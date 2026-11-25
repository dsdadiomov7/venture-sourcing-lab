# Venture Sourcing Lab: second-batch held-out evaluation

October 6, 2026 · 50 reviewed companies · one reviewer · 48 usable relevance labels

The frozen TF-IDF/logistic-regression classifier and keyword baseline were evaluated on the same newly returned labels. Neither method was trained, tuned or given new descriptions from this workbook. Medium and High count as relevant; two Insufficient information labels remain unknown.

This is an as-submitted test, with source-link and rationale issues still open. It measures agreement with the reviewer, not independently verified investment eligibility.

## Interpretation

The classifier finds 14 of your 16 Medium/High companies, versus 4 for keywords. Its top 10 contain 9 Medium/High companies, versus 5.64 expected for keywords after averaging score ties. However, across all model-positive decisions, 15 of 29 recommendations are Low. The classifier also confuses Medium with High: all eight Medium cases are predicted High. Its primary three-class macro F1 (32.9%) is slightly below the keyword baseline (33.6%).

The evidence therefore favors testing the classifier as a shortlist-ranking aid, not claiming an overall classification win. Top-10 graded NDCG is lower for the classifier (0.545 versus 0.606), even though binary Precision@10 is higher, because NDCG rewards putting High matches above Medium matches. These findings need replication on a larger, consistently labeled test set.

## Classification results

| Method | Precision | Recall | Binary F1 | Three-class macro F1 | Accuracy |
|---|---:|---:|---:|---:|---:|
| Trained classifier | 48.3% | 87.5% | 62.2% | 32.9% | 43.8% |
| Keyword baseline | 100.0% | 25.0% | 40.0% | 33.6% | 68.8% |
| Always Low | Undefined | 0.0% | 0.0% | 26.7% | 66.7% |

Recommending all 48 known-label companies yields 33.3% precision, 100.0% recall and 50.0% F1. This reference removes no review work.

Precision is the share of recommendations you labeled Medium/High. Recall is the share of your Medium/High companies found in this reviewed sample. Macro F1 gives Low, Medium and High equal weight.

## Counts and uncertainty

| Method | True positives | False positives | False negatives | Precision (95% Wilson interval) | Recall (95% Wilson interval) |
|---|---:|---:|---:|---|---|
| Trained classifier | 14 | 15 | 2 | 14/29 (31.4%–65.6%) | 14/16 (64.0%–96.5%) |
| Keyword baseline | 4 | 0 | 12 | 4/4 (51.0%–100.0%) | 4/16 (10.2%–49.5%) |
| Always Low | 0 | 0 | 16 | Undefined (no predicted positives) | 0/16 (0.0%–19.4%) |

Intervals describe this small sample under a binomial approximation. The sample is enriched and nonrandom; these are not market-wide performance guarantees or significance tests.

## Ranking quality

Tie-averaged metrics on the 48 companies with known relevance. Classifier score = P(Medium) + 3 × P(High). Keyword score is the frozen raw score.

| Method | K | Precision@K | Recall@K | NDCG@K |
|---|---:|---:|---:|---:|
| Trained classifier | 10 | 90.0% | 56.2% | 0.545 |
| Trained classifier | 20 | 65.0% | 81.2% | 0.672 |
| Keyword baseline | 10 | 56.4% | 35.2% | 0.606 |
| Keyword baseline | 20 | 41.8% | 52.3% | 0.628 |

The operational all-50 ranking keeps unknown rows in place. Precision bounds below treat unknowns as irrelevant versus relevant without changing ranks.

| Method | K | Lower precision | Upper precision |
|---|---:|---:|---:|
| Trained classifier | 10 | 90.0% | 90.0% |
| Trained classifier | 20 | 65.0% | 65.0% |
| Keyword baseline | 10 | 55.7% | 58.3% |
| Keyword baseline | 20 | 40.9% | 44.3% |

## Classifier confusion matrix

Rows are your submitted labels; columns are classifier predictions.

| Actual / predicted | Low | Medium | High |
|---|---:|---:|---:|
| Low | 17 | 10 | 5 |
| Medium | 0 | 0 | 8 |
| High | 2 | 2 | 4 |

## Per-class measures

| Method | Class | Support | Precision | Recall | F1 |
|---|---|---:|---:|---:|---:|
| Trained classifier | Low | 32 | 89.5% | 53.1% | 66.7% |
| Trained classifier | Medium | 8 | 0.0% | 0.0% | 0.0% |
| Trained classifier | High | 8 | 23.5% | 50.0% | 32.0% |
| Keyword baseline | Low | 32 | 72.7% | 100.0% | 84.2% |
| Keyword baseline | Medium | 8 | 25.0% | 12.5% | 16.7% |
| Keyword baseline | High | 8 | Undefined | 0.0% | 0.0% |
| Always Low | Low | 32 | 66.7% | 100.0% | 80.0% |
| Always Low | Medium | 8 | Undefined | 0.0% | 0.0% |
| Always Low | High | 8 | Undefined | 0.0% | 0.0% |

## Coverage and subgroup results

| Subgroup | Total | Known labels | High/Medium | Classifier macro F1 | Keyword macro F1 |
|---|---:|---:|---:|---:|---:|
| SEC-containing | 21 | 19 | 4 | 30.1% | 47.9% |
| News-only | 29 | 29 | 12 | 22.7% | 25.8% |
| Description sourced | 40 | 40 | 13 | 32.1% | 35.2% |
| Description missing | 10 | 8 | 3 | 30.3% | 25.6% |

## Review quality notes

All 50 unique IDs have valid choices and a nonempty reason/link cell. 42 rows provide only a URL rather than the requested written product/buyer rationale. Source URLs have not been independently verified in this evaluation. These issues do not overwrite your labels.

| Review ID | Company | Issue to check |
|---|---|---|
| R2-001 | Miter | Source text starts mid-URL (ticles/...) and is not a usable complete link. |
| R2-012 | Numerant, Inc. | Packet identifies Numerant, Inc.; submitted link names Numeral. Entity match needs confirmation. |
| R2-018 | mutex | mutex row repeats the Precision Neuroscience link from R2-017; likely copied source. |
| R2-027 | Usawa Care | Submitted funding stage is Series A; submitted URL names a seed round. Stage needs confirmation. |
| R2-033 | Yerk, Inc. | Recent financing is Yes while financing evidence is Unclear; event/date needs confirmation. |
| R2-049 | Acuitive Technologies | Acuitive Technologies row links to an automotive article naming Active Technology. Entity match needs confirmation. |

Other relevance judgments may also need rubric clarification. This list is a workbook consistency check, not a complete factual audit. Future corrections must be recorded separately and analyzed as sensitivity results; the initial as-submitted result must remain available.

## Scope and limitations

- 32 Low, 8 Medium, 8 High, and 2 unknown labels. Unknowns are excluded from primary classification, not relabeled Low.
- One reviewer completed both batches. No independent-reviewer agreement can be calculated.
- R1 trained the model; R2 is an untouched-company test of that frozen model. Do not train on R2 and then present its training scores as held-out performance.
- R2 remains a deliberately mixed, small sample. Its 16 relevant cases do not establish venture-market prevalence or recall.
- The rubric was clarified after R1, so R1-to-R2 score changes cannot be attributed solely to model improvement.
- Company descriptions and v2 model inputs were frozen before these labels. Reviewer links, funding decisions and reasons never enter model features.
- The original sampling frame was lost; the packet was recovered from the prior workbook. Exact sample selection cannot be replayed. Frozen v2 features and input hashes support reproduction of this test.
- This model scores strategic relevance only. Stage, actual financing, recency, entity identity and source accuracy are separate checks. SEC securities sold do not establish a venture round size or a currently open raise.
- No production ranking change is made by this experiment.

## Reproduce

Run `python research/scripts/evaluate_r2_holdout.py` from a checkout of the saved research branch. It uses the normalized submitted labels. To reimport the original workbook, add `--workbook /path/to/Venture-Review-R2-50-Companies(1).xlsx`. Dependencies: Python, NumPy, scikit-learn 1.8.0, openpyxl. No network or model fitting is used.

Outputs: metrics.json (full counts, intervals and provenance), predictions.csv (every company), label-audit.csv (review issues), and the original-label JSON in research/data/labels/r2_2026-10-06.json.
