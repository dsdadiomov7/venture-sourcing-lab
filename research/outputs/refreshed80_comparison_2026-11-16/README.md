# Refreshed-description comparison — November 16, 2026

Refreshed evidence improves average top-10 relevance, but does not uniformly improve the model. Do not promote or deploy from this comparison.

## Fixed design
80 development companies; identical revised capability labels in both arms (28 High, 24 Medium, 28 Low). Akur8 is Medium in both. Same existing five seeds × four group-disjoint folds, 60 training / 20 validation companies per fold. Two fixed models × two descriptions × 20 folds = 80 fits; 1,600 out-of-fold prediction rows. TF-IDF vocabulary and IDF fitted on training folds only. No threshold or parameter tuning. Strategic priority is not trained or mixed with capability.

Old descriptions: evidence80_v2; refreshed descriptions: evidence80_v3. The latter includes manually researched customer, product, workflow, inputs, outputs and market fields. This comparison measures the combined content and formatting refresh, not source freshness alone.

## Results
Means across repeated validation runs. Relevant means Medium or High.

| Descriptions / model | Precision | Recall | Macro F1 | Precision@10 | NDCG@10 |
|---|---:|---:|---:|---:|---:|
| Old / baseline | .7522 | .7885 | .5665 | .8050 | .8710 |
| Refreshed / baseline | .7822 | .8269 | .5533 | .8350 | .8889 |
| Old / quarter indicators | .7915 | .8192 | .6070 | .8150 | .8764 |
| Refreshed / quarter indicators | .8014 | .8346 | .5710 | .8350 | .8753 |

Precision and recall evaluate the model's predicted relevant class (Medium/High). Macro F1 evaluates all three classes equally. Ranking uses P(Medium)+3P(High), with gains 0/1/3. Top-10 metrics are computed within each 20-company validation fold, then averaged; they are not a global top-10 list.

For the indicator model, refreshed descriptions change Precision@10 by +2 percentage points, NDCG@10 by −.0012, and macro F1 by −.0360. Macro F1 declines in all five repeats. Baseline Precision@10 rises in all five repeats; baseline NDCG rises in four, but macro F1 declines on average. Per-repeat paired effects are in metrics.json.

## Interpretation and next step
Preserve this first result. Better documentation does not automatically produce better three-class predictions. Investigate the development-set High/Medium/Low confusion patterns and whether refreshed details obscure discriminative customer/workflow wording. Predefine one targeted feature change before another experiment; avoid changing reviewer labels to fit predictions. Any selected candidate needs a genuinely new, frozen prospective evaluation.

No deployment, historical-test rescoring, strategic-priority model, or independent generalization claim was made. These 80 companies were purposively selected, descriptions were manually refreshed after error analysis, and repeated folds are dependent. Ranges are descriptive, not confidence intervals. This does not supersede the earlier H12 failure: both prior learned models missed all three relevant operating companies (recall 0).

## Reproduction and verification
Run python research/scripts/compare_refreshed80.py from the repository. It refuses to overwrite the first result. Requires the existing pinned development environment and compare_operating68.py for unchanged indicator features. protocol.json records input/script hashes, fixed parameters and scope. predictions.json was saved before metrics, and metrics.json was recomputed from those saved probabilities without refitting. Verified 1,600 unique version/model/seed/company predictions. No historical test data are imported by this script.

Akur8's review revision is preserved separately in evidence80_v3_2026-11-16/targets-revised.json (commit 426a102dbc7ec2421e98a179fe40b5d35cea1752).

