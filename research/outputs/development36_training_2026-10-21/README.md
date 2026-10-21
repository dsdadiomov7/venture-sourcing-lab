# Expanded development training results

36 distinct companies: 10 High, 11 Medium, 15 Low. One reviewer; 10 repeated four-fold partitions, 27 training and 9 validation companies per fold. These repeats do not create independent examples.

| Method | Precision | Recall | F1 | P@5 | NDCG@5 | Within-fold NDCG@3 |
|---|---:|---:|---:|---:|---:|---:|
| original_binary | 59.2% | 85.7% | 70.0% | 88.0% | 82.4% | 65.1% |
| structured_binary | 59.2% | 84.3% | 69.4% | 88.0% | 81.8% | 62.8% |
| original_graded | 58.3% | 100.0% | 73.7% | 100.0% | 93.6% | 65.4% |
| structured_graded | 58.3% | 100.0% | 73.7% | 98.0% | 88.4% | 65.3% |
| keywords | 76.2% | 76.2% | 76.2% | 80.0% | 66.1% | 76.3% |
| always_review | 58.3% | 100.0% | 73.7% | 58.3% | 38.0% | 41.1% |

Primary ranking comparison is within-fold NDCG@3, where candidates are scored by one model. Pooled P@5/NDCG@5 mix fold-specific models and are secondary. Gains are High=3, Medium=1, Low=0. Ties receive expected credit. Binary relevance combines High and Medium. Precision is reported as zero when no positives are predicted.

All four learned models were fitted again on all 36 rows and exported as development candidates in models.json. These full-data fits are not the source of reported validation scores. Original binary remains the reference; no automatic winner selection, tuning, deployment, or new independent test occurred. MiniLM and Qwen were not rerun.

Interpretation limits: small selected sample, single reviewer, description-style differences between D7 and D8. Batch-transfer diagnostics are saved in metrics.json. Ranges across repeated splits are sensitivity ranges, not confidence intervals. Do not compare these numbers with the prior 24-company experiment as a controlled improvement claim. F1/U5/H8 were not used for training or scored. H8 was previously inspected and cannot validate a revised model independently.
