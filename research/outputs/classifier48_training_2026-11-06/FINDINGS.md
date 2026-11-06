# 48-company training comparison

The fixed and nested-tuned traditional classifiers were evaluated on the same 48 development companies using 10 repeated four-fold partitions. Each outer model trains on 36 companies and predicts the 12 excluded companies. Parameter selection uses three-fold inner validation only. The 12-candidate grid is unchanged from the previous tuning study.

## Results

| Metric | Fixed reference | Nested tuning |
|---|---:|---:|
| Three-class macro F1 | 49.0% | 51.6% |
| Low-class F1 | 53.9% | 55.2% |
| Medium-class F1 | 40.6% | 44.4% |
| High-class F1 | 52.6% | 55.3% |
| Pooled Precision@10 | 87.0% | 86.0% |
| Pooled NDCG@10 | 78.5% | 77.0% |
| Within-fold NDCG@10 | 85.85% | 85.88% |
| Within-fold NDCG@3 | 74.82% | 75.36% |

Tuning raises mean macro F1 by 2.6 percentage points, with improvements in seven of ten repeated partitions. This supports a modest exploratory classification gain. The repeats are dependent and do not supply ten independent datasets or a significance claim. Medium remains the most difficult class.

The ranking tradeoff persists. Pooled top-ten precision and NDCG decline slightly. Within-fold top-ten NDCG is effectively unchanged; top-three NDCG rises slightly. Do not call this an overall ranking improvement. Pooled scores combine different fold-specific models. Within-fold top-ten uses only 12 candidates, making it a limited screening diagnostic, not a realistic large-pool top-ten evaluation.

## Interpretation and next step

Keep the tuned selection procedure as a classification candidate, and retain the fixed reference for ranking comparisons. Seven different parameter settings were selected across 40 outer splits; there is no universally established best setting. No final all-data deployment model or production cutoff has been promoted.

These numbers must not be compared with the earlier 36-company scores as a controlled before/after improvement: the companies, label distribution, evidence dates and splits differ. The valid paired comparison here is fixed versus tuned on the same 48-company folds. Historical F1/U5/H8 test sets were not scored. Keywords, embeddings and Qwen were not rerun in this experiment, so no superiority over those methods is established.

Further refinement can address the Medium/High distinction, expand verified current-rubric examples and test a separately frozen ranking objective. Retain all attempts and use a fresh identity-disjoint final evaluation for the proposal once candidate pipelines are fixed. One reviewer, purposive sample selection and source-description differences remain limitations. No website deployment or user-label change occurred.
