# Corrected descriptions: fixed v3 versus v4 comparison

Restoring six source-supported descriptions modestly improved classification, particularly Medium recall, but did not improve ranking on this development set. Retain the factual corrections; do not claim a general performance improvement or deploy a new model based on this result.

## Design
Same 80 companies, capability-fit ratings (including Akur8 Medium), full-text TF-IDF plus quarter-weight evidence indicators, logistic regression settings and 20 saved group-disjoint folds (five repeats of four folds). Both arms were refitted: 40 fits and 800 saved out-of-fold predictions. Each vocabulary and IDF was fitted on its training fold only. The v3 reproduction matched the historical predicted classes and probabilities within 1e-10 before v4 fitting.

Only the six previously verified descriptions changed. No additional descriptions, labels, features, hyperparameters, thresholds or folds were tuned. Strategic priority and funding eligibility were not modeled.

## Results
Means across five repeats. Relevant means Medium or High.

| Metric | v3 descriptions | Corrected v4 | Change |
|---|---:|---:|---:|
| Macro F1 | 0.5710 | 0.5821 | +0.0111 |
| Relevant precision | 80.14% | 79.79% | -0.35 percentage points |
| Relevant recall | 83.46% | 81.92% | -1.54 percentage points |
| Precision@10 | 83.50% | 83.50% | unchanged |
| NDCG@10 | 0.8753 | 0.8740 | -0.0013 |
| Medium recall | 33.33% | 38.33% | +5.00 percentage points |

Macro F1 improved in three of five repeats; NDCG fell in four of five. Medium recall improved in four and tied in one. Per-repeat differences are retained in metrics.json. Ranking uses within-fold top 10 among 20 validation companies, expected ties, score P(Medium)+3P(High), and gains 0/1/3. These are not global top-10 metrics.

## Interpretation for the course
Source verification improved factual completeness and helped identify more Medium examples, but it did not establish better overall retrieval. Earlier field separation also did not improve ranking. This supports treating evidence quality and model performance as separate questions.

This is development analysis: the six cases were chosen after inspecting errors, the sample is small and purposive, and the repeated folds are dependent. The 800 predictions do not represent 800 independent companies. These results do not replace the earlier H12 result or a frozen prospective evaluation.

Next: retain v4 for its factual accuracy, freeze the evidence-generation and scoring procedure, and evaluate on a new independently reviewed set before making performance claims. Additional tuning on these 80 companies should remain explicitly development work.

## Reproduce and audit
Run:
`OPENBLAS_NUM_THREADS=1 python research/scripts/compare_corrected80.py`

Requires the existing research dependencies (numpy 2.3.5, scipy 1.17.0, scikit-learn 1.8.0) and helper scripts named in protocol.json. The script refuses to overwrite an existing result directory.

Files include the pre-fit protocol, all probabilities, metrics, classification changes and validation. Inputs were retrieved at cf52c2edb6b3a550f2d88b26292347e73d65630f and checked against Git blob hashes. Historical JSON run hashes include one extra final newline relative to committed JSON; the integrity check accepts exact bytes or exactly one appended newline, and records actual input hashes. Initial integrity checks stopped before any fitting or output; after this serialization difference was resolved there was one completed comparison run. Predictions were written before metric calculation and independently checked again without refitting.

No website deployment or production model replacement occurred.

