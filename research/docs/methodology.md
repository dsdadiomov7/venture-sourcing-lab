# Methodology and Experimental Protocol

This page preserves the original research plan. The [completed weekly study](../README.md#weekly-comparison) used a single reviewer and counted Medium and High as relevant at five and ten. The [later tiebreaker check](../README.md#how-i-tested-the-tiebreaker) reused those grades.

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
- two independent reviewers for the entire 30–50-record calibration pilot;
- independently double-label the entire test and at least 25% of train/validation;
- raw and processed versions retained separately.

## Partitioning

Use group-aware partitions so the same company or financing round never crosses splits. If coverage is sufficient, train on earlier announcements and test on later announcements. Select thresholds and hyperparameters using only the validation set.

## Primary metrics

| Task | Primary measures |
| --- | --- |
| Extraction | Field precision, recall, F1, exact match |
| Classification | Macro F1, per-class precision/recall, confusion matrix |
| Ranking | Precision@10/20, Recall@10/20, NDCG@10/20 |
| Deduplication | Pairwise precision/recall, false merges, missed duplicates |
| LLM factuality | Field accuracy, citation accuracy, unsupported-claim rate |
| Operations | Review time, relevant companies found, runtime, estimated cost |

Macro F1 is the primary classification metric because high-relevance opportunities are likely to be less common than low-relevance records. NDCG@10 is the primary ranking metric because it rewards placing high-relevance companies above medium-relevance companies near the top of the review queue.

## Error analysis

### SEC source-linkage extension

The v0.3 importer adds official quarterly Form D data as a structured companion
to announcements. Name matching generates review candidates, not canonical entity
merges. Evaluate linkage with independently verified positive and negative pairs
before measuring precision/recall; the current candidate counts are not accuracy.
Keep issuer-reported amount sold, offering target and announcement totals separate.
Retain amendment history and avoid summing cumulative updates.

For a later source-ablation experiment, compare announcement-only against combined
inputs using the same company-grouped split and labels. Freeze each company's
information availability at the decision timestamp; exclude later SEC filings and
amendments to prevent temporal leakage. A missing Form D is not a negative funding
or relevance label. See `data/sec/README.md` for current scope and exclusions.

### Model error analysis

Before the final evaluation, sample false positives, false negatives, extraction failures, duplicate errors, and model disagreements. Code recurring causes such as sparse descriptions, ambiguous sectors, inconsistent round terminology, generic AI claims, and promotional language. Make one documented revision, then freeze the final pipeline.

## Reproducibility

The 2025 convenience pilot is for schema and rubric development. Exclude its company
groups from final testing. Freeze the main sampling frame, company-level split,
labels, thesis and thresholds before evaluation. No final split exists yet.

The metadata pilot contains no original full texts or human-reviewed truth.
Assistant summaries cannot replace source texts in model experiments. Obtain
permitted original text and independently verify fields before extraction or
classification evaluation. Publication dates are not necessarily funding dates.
Preserve round updates, multiple-round announcements, debt/equity splits, lower
bounds and ambiguous currencies. No automatic FX conversion is performed.

Use the v0.2 labeling guide and retain separate original reviewer exports and an
adjudication log. Report agreement before adjudication. An undefined kappa is null.
Reviewer coverage is a required denominator, not merely a count of completed pairs.

Report both K=10 and K=20; do not report a final metric at K when the pool is smaller
than K. Proposed binary relevance is high; ordinal gains are low=0, medium=1, high=2,
transformed by 2**gain - 1 in DCG. Report class balance and denominators. Add
group-level bootstrap uncertainty when sample size permits. Negative or null
improvement over the baseline is a valid research result.

Record configuration versions, random seeds, source timestamps, package versions, and run outputs. Never overwrite raw data. Any manually corrected field should retain its prior value and correction rationale.
