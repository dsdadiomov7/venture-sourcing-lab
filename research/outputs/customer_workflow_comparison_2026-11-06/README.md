# Customer and workflow feature experiment

36 development companies, one reviewer, 10 repeated four-fold splits. Three-class macro F1 is the primary measure, as specified in the proposal. Fixed models; no threshold or feature search.

| Representation | Macro F1 | P@10 | NDCG@10 | P@20 | NDCG@20 | Within-fold NDCG@3 |
|---|---:|---:|---:|---:|---:|---:|
| text_only | 40.7% | 70.0% | 68.6% | 59.0% | 69.6% | 65.4% |
| features_only | 29.7% | 77.0% | 57.8% | 61.0% | 63.6% | 60.8% |
| text_plus_features | 31.2% | 78.0% | 60.5% | 61.0% | 65.4% | 63.3% |

P@K and Recall@K combine High/Medium as relevant; NDCG gains are 3/1/0. Three-class predictions use argmax, not the previous binary 0.5 threshold. Macro F1 is not comparable to the earlier binary F1. Class-specific scores and confusion matrices are in metrics.json. All K=10/20 values pool out-of-fold scores from different models; the nine-company validation folds cannot support a within-fold top 10/20. These are development diagnostics, not the final ranking evaluation.

Feature extraction reads only the stored Customer segment and Workflow fields and records matching spans. Categories are lexical proxies, not confirmed buyers or product capabilities. Missing customers remain unknown. No new company-specific rules, reviewer notes, strategic-priority flags, funding guesses or source refreshes were used. Feature rules were frozen before this run, but informed by prior development error analysis. Training vocabulary and classifiers never see their validation companies.

No new embedding/LLM experiment, independent final test, production model or deployment occurred. Repeats are dependent and ranges are not confidence intervals.

Customer field unknown in 15/36 records. Features: 29 including 8 predefined customer/workflow interactions.
