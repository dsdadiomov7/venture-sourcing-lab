# Ranking-focused training: 48-company development comparison

## Finding

A fixed pairwise ranker did **not establish a meaningful improvement** over the current classifier or keyword baseline. Mean within-fold NDCG@10 was 85.92%, compared with 85.88% for the nested-tuned classifier, 85.85% for the fixed classifier and 85.96% for keywords. The differences are tiny; no significance or generalization claim is justified. Keep the current website unchanged.

## What was trained

The model learns to order higher-rated companies above lower-rated ones. Each outer training set contains 36 companies. TF-IDF vocabulary is fitted only on those descriptions; unequal-label training pairs create difference vectors. Logistic regression learns pairwise preferences, weighted by the rating gain difference (Low=0, Medium=1, High=3). Both pair directions are included, with no intercept. C=1 and all settings were frozen before scoring; no parameter search or additional tuning followed the results.

Only original company descriptions enter the model. Ratings are training targets; reviewer notes, strategic priorities, source metadata and identifiers are not predictors. There are still only 48 independent company units: generated pairs do not enlarge the underlying sample.

## Same-data comparison

All methods use the identical 48 companies and 40 outer folds from the previous experiment: ten dependent repeats of four-fold validation. Each validation list contains 12 excluded companies. Previously saved classifier scores were reused exactly; frozen keywords were recomputed. Keywords were informed by earlier development labels and are not an independent blind benchmark.

| Method | Within-fold NDCG@10 (primary) | Within-fold NDCG@3 | Within-fold P@10 | Within-fold Recall@10 |
|---|---:|---:|---:|---:|
| reference | 85.85% | 74.82% | 65.25% | 90.00% |
| nested_tuned | 85.88% | 75.36% | 64.75% | 89.38% |
| keywords | 85.96% | 74.24% | 70.55% | 97.38% |
| pairwise | 85.92% | 75.23% | 64.75% | 89.42% |

Precision counts High and Medium as relevant. NDCG gives High more credit than Medium and rewards placing stronger matches earlier. Selecting 10 from just 12 candidates is a weak shortlist challenge; top-three and top-five results provide complementary checks. No within-fold P@20 is possible with these lists.

### Pooled rankings: secondary diagnostics only

These pool excluded-company predictions across four separately fitted models. Raw score scales are not calibrated across models, especially for the pairwise ranker; these are not equivalent to one model ranking a fresh 48-company list.

| Method | Pooled P@10 | Pooled NDCG@10 | Pooled P@20 | Pooled NDCG@20 |
|---|---:|---:|---:|---:|
| reference | 87.00% | 78.54% | 73.00% | 76.49% |
| nested_tuned | 86.00% | 77.05% | 73.00% | 75.32% |
| keywords | 90.00% | 68.73% | 81.36% | 70.92% |
| pairwise | 88.00% | 79.25% | 74.50% | 78.24% |

The pairwise ranker outputs an ordering score, not calibrated High/Medium/Low class predictions. Macro F1 therefore does not apply without a separately specified classification mapping. The prior saved three-class macro F1 remains 49.01% for the fixed classifier and 51.61% for the nested classifier; no new classification improvement is claimed here.

## Error analysis

The following uses prior nested-classifier pooled ranks, averaged across the ten dependent repeats. It is descriptive error analysis, not a new evaluation set. The descriptions below are the stored evidence, not newly verified company facts.

| Company | Reviewer label | Mean rank out of 48 | Top-10 appearances out of 10 |
|---|---|---:|---:|
| Prodoc AI | Low | 12.9 | 7 |
| Miter | Low | 13.6 | 2 |
| Heron | Low | 18.8 | 2 |
| Consint.AI | High | 25.1 | 0 |
| FurtherAI | High | 26.3 | 0 |
| Sherpa | High | 35.4 | 0 |
| Siftwell Analytics, Inc. | High | 36.4 | 0 |

Prodoc's stored description explicitly concerns hospital patient journeys; Miter's concerns construction workforce management. Both nevertheless share automation or benefits language with relevant examples. Conversely, Siftwell's description concerns community health-plan member analytics and Sherpa's concerns external-worker operations, yet both receive High reviewer ratings and low model ranks. Heron (Low) and FurtherAI (High) have overlapping insurance-workflow language in their descriptions. These examples suggest that the specific customer, task, and applicability rationale may matter more than broad vocabulary. They do not prove which words caused a particular prediction, and they do not justify changing the labels or adding company-name exceptions.

## Verification and limitations

An independent verifier reconstructed all 160 fold-level and 40 repeat-level metric sets using explicit tie-averaged gain/discount calculations. It refitted all 40 pairwise models using independently constructed ordered pairs, checked 1,920 prediction rows, recomputed keywords, matched saved classifier scores and checked input hashes. All checks passed.

This is exploratory development on a small purposefully selected sample with one reviewer. Repeated folds are dependent; ranges are not confidence intervals. Prior analysis of these companies informed model design. No F1/U5/H8 historical evaluation records were used or rescored. No independent final test, full-data model promotion, website deployment, encoder fine-tuning or source/label change occurred.

## Recommended next experiment

Audit the evidence for the recurring false positives and missed High examples. Check whether customer, product task and transferable workflow are actually documented in the source descriptions. If descriptions are enriched, apply the same evidence checklist to every company, keep sourced facts separate from reviewer reasoning, and preserve this dataset as a versioned baseline. Do not insert labels or review notes into text features. A fresh blinded cohort will be needed to judge generalization after selecting the next development approach. This run does not show that another hyperparameter search would help.

## Relation to the proposal

This adds a reproducible learning-to-rank experiment and same-data comparison against traditional classification and keywords. It supplies ranking metrics and error analysis for the course report. It does not fill the separate outstanding needs for independent evaluation, extraction/deduplication quality evaluation, or a larger reviewed sample. The single-reviewer limitation remains explicit.
