# Methodology and Experimental Protocol

## Study design

This project separates four tasks that should not be collapsed into one score:

1. information extraction;
2. duplicate resolution;
3. relevance classification;
4. opportunity ranking.

The keyword-and-rule method is the pre-registered baseline. Later approaches—TF-IDF classification, semantic embeddings, and LLM-assisted classification—must use the same frozen test set and human labels.

## Dataset targets

- 500–1,000 public funding announcements;
- about 300 manually reviewed company-round records;
- a 15–20% double-labeled subset if a second reviewer is feasible;
- raw and processed versions retained separately.

## Partitioning

Use group-aware partitions so the same company or financing round never crosses splits. If coverage is sufficient, train on earlier announcements and test on later announcements. Select thresholds and hyperparameters using only the validation set.

## Primary metrics

| Task | Primary measures |
| --- | --- |
| Extraction | Field precision, recall, F1, exact match |
| Classification | Macro F1, per-class precision/recall, confusion matrix |
| Ranking | Precision@10, Recall@K, NDCG@10 |
| Deduplication | Pairwise precision/recall, false merges, missed duplicates |
| LLM factuality | Field accuracy, citation accuracy, unsupported-claim rate |
| Operations | Review time, relevant companies found, runtime, estimated cost |

Macro F1 is the primary classification metric because high-relevance opportunities are likely to be less common than low-relevance records. NDCG@10 is the primary ranking metric because it rewards placing high-relevance companies above medium-relevance companies near the top of the review queue.

## Error analysis

Before the final evaluation, sample false positives, false negatives, extraction failures, duplicate errors, and model disagreements. Code recurring causes such as sparse descriptions, ambiguous sectors, inconsistent round terminology, generic AI claims, and promotional language. Make one documented revision, then freeze the final pipeline.

## Reproducibility

Record configuration versions, random seeds, source timestamps, package versions, and run outputs. Never overwrite raw data. Any manually corrected field should retain its prior value and correction rationale.
