# Separate-field candidate — November 16, 2026

The candidate failed the predefined development gate. Retain the result; do not promote or deploy.

## Design
Executed the specification saved at commit 676ac950959a28109df5d5ef6d5af157b1f939b0. Customer/Market and Product/Workflow/Inputs/Outputs each have a separately fitted, L2-normalized TF-IDF representation, concatenated at equal weight. Existing indicators remain at weight .25; logistic regression settings are unchanged. Vocabulary and IDF are fitted only on each training fold.

Same 80 development companies, capability labels and 20 saved folds (five repeats × four folds). 20 candidate fits, 400 saved out-of-fold predictions. Comparator reuses verified predictions from the refreshed-description indicator model. No labels, source descriptions, thresholds or parameters changed. No historical test data read.

Four descriptions omit unavailable input/output fields. The initial pre-fit schema check required all six fields and stopped before fitting or writing results. The parser was corrected to preserve omitted fields as empty text, consistent with the predefined missingness rule. Unknown and duplicate field prefixes remain errors. This was the only execution correction; there was one completed training run.

## Results
Means across repeats; relevant means Medium or High.

| Metric | Existing refreshed indicator model | Separate-field candidate |
|---|---:|---:|
| Macro F1 | .5710 | .5580 |
| Relevant precision | .8014 | .7828 |
| Relevant recall | .8346 | .8462 |
| Precision@10 | .8350 | .8250 |
| NDCG@10 | .8753 | .8664 |
| Medium recall | .3333 | .3583 |

Medium recall improves by 2.5 percentage points, but macro F1 declines .0129, Precision@10 declines 1 point and NDCG@10 declines .0088. The saved gate required macro F1 and NDCG to improve and Precision@10 and Medium recall not to decline. It failed three criteria.

Ranking is computed within each 20-company validation fold using P(Medium)+3P(High), gains 0/1/3 and expected ties; these are not global top-10 metrics. Per-seed metrics and differences are retained in metrics.json. Repeated observations are dependent, not 400 independent companies.

## Interpretation
Separating these fields at the specified weights did not improve overall performance. This does not establish that all field-aware models fail. Independently normalizing two channels also changes total feature magnitude relative to the comparator; the experiment does not isolate field separation from this scaling effect.

The repeated development process, small purposive sample and descriptions curated after error analysis limit generalization. This is not an independent test. Earlier H12 recall failure is not superseded.

Next priority: verify and restore material customer/market distinctions lost during description compression against original primary sources, before trying further model variations. Do not restore claims just because they improve agreement with labels. Keep capability relevance, strategic priority and funding eligibility separate.

## Verification and reproduction
Input, dependency and script hashes are recorded in protocol.json. Comparator metrics were reproduced from saved predictions before fitting. Candidate predictions were saved before metrics and then reloaded; all reported candidate metrics were independently rerun from saved probabilities without another fit. Confirmed 400 unique seed/company predictions and no train/validation group overlap.

Run python research/scripts/train_field_channels80.py using the existing development environment. The script refuses to overwrite results. Requires compare_operating68.py and compare_refreshed80.py. Version records are in protocol.json. No production model artifact or website deployment was created.

