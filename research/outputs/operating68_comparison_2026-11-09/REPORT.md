# Business evidence and uncertainty experiment

Development-only: 68 companies, 10 repeated four-fold partitions. No H10 rescoring, training on test labels, label changes, or deployment. Features and thresholds were fixed before this run, after inspecting H10 errors. Repeats are dependent and these are exploratory development results.

| Model | Margin cutoff | Coverage | Precision | Recall incl. deferred | False positives | Deferred relevant |
|---|---:|---:|---:|---:|---:|---:|
| baseline | 0.00 | 100.0% | 81.0% | 87.3% | 9.0 | 0.0 |
| baseline | 0.05 | 60.3% | 89.9% | 60.7% | 3.0 | 14.9 |
| baseline | 0.10 | 33.5% | 94.3% | 35.2% | 1.0 | 28.2 |
| baseline | 0.15 | 18.2% | 99.2% | 22.7% | 0.1 | 34.0 |
| evidence_indicators | 0.00 | 100.0% | 85.0% | 82.5% | 6.4 | 0.0 |
| evidence_indicators | 0.05 | 93.8% | 85.2% | 78.6% | 6.0 | 3.1 |
| evidence_indicators | 0.10 | 83.7% | 87.5% | 72.7% | 4.6 | 7.3 |
| evidence_indicators | 0.15 | 73.7% | 87.6% | 63.6% | 4.0 | 12.4 |

Counts are averages per 68-company repeat. Relevant means Medium or High. Deferred cases require human review, not a Low label; recall includes missed/deferred relevant companies. Precision is calculated only among accepted relevant predictions. A margin is an uncalibrated score gap, not a confidence guarantee. No threshold was selected as optimal.

baseline: three-class macro F1 64.9%; within-fold NDCG@10 88.4%.

evidence_indicators: three-class macro F1 63.9%; within-fold NDCG@10 87.7%.

The 10 investment vehicles remain in a separate fund-interest dataset (3 Medium, 7 Low), with no fund model trained. This experiment does not validate automatic entity routing. No submitted ratings were changed. Do not compare these scores directly with the earlier 48-company scores as proof that adding data helped: the evaluated population and folds changed. A fresh untouched test is still needed. No threshold selected or model deployed.
