# Business evidence and uncertainty experiment

Development-only: 48 companies, same 10 repeated four-fold partitions. No H10 rescoring, training on test labels, label changes, or deployment. Features and thresholds were fixed before this run, after inspecting H10 errors. Repeats are dependent and these are exploratory development results.

| Model | Margin cutoff | Coverage | Precision | Recall incl. deferred | False positives | Deferred relevant |
|---|---:|---:|---:|---:|---:|---:|
| baseline | 0.00 | 100.0% | 72.1% | 75.5% | 8.5 | 0.0 |
| baseline | 0.05 | 51.9% | 83.0% | 46.9% | 2.9 | 12.5 |
| baseline | 0.10 | 18.1% | 94.0% | 20.3% | 0.4 | 22.3 |
| baseline | 0.15 | 6.5% | 100.0% | 9.3% | 0.0 | 25.9 |
| evidence_indicators | 0.00 | 100.0% | 76.4% | 73.1% | 6.5 | 0.0 |
| evidence_indicators | 0.05 | 79.4% | 75.8% | 54.1% | 5.0 | 7.3 |
| evidence_indicators | 0.10 | 61.0% | 74.1% | 41.0% | 4.1 | 13.3 |
| evidence_indicators | 0.15 | 45.6% | 74.6% | 31.0% | 3.0 | 17.5 |

Counts are averages per 48-company repeat. Relevant means Medium or High. Deferred cases require human review, not a Low label; recall includes missed/deferred relevant companies. Precision is calculated only among accepted relevant predictions. A margin is an uncalibrated score gap, not a confidence guarantee. No threshold was selected as optimal.

baseline: three-class macro F1 55.7%; within-fold NDCG@10 86.6%.

evidence_indicators: three-class macro F1 57.7%; within-fold NDCG@10 89.8%.

Investment-vehicle indicator support: 0. This dataset cannot validate rejection of investment entities. The indicator adds no learned discrimination when absent in training. Do not deploy a hard exclusion from this experiment. Needed next: a separate, sourced development expansion covering investment vehicles, operating property/financial technology firms, and transferable corporate workflows, labeled before a new experiment; retain H10 as the historical result.
