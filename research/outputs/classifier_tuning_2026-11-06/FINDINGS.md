# Classifier refinement: modest classification gain, ranking tradeoff

The nested selection procedure increased mean three-class macro F1 from 40.7% to 43.7% (+3.0 percentage points). Macro F1 improved in eight of ten repeated partitions. These partitions share the same 36 companies and are dependent; this is not a significance test or independent confirmation.

Per-class F1 means improved for Low (43.8% to 47.7%), Medium (30.6% to 32.4%) and High (47.5% to 51.0%). Medium remains the weakest class. Pooled Precision@10 rose from 70.0% to 73.0%, but NDCG@10 fell from 68.6% to 64.7%. Within-fold NDCG@3 was essentially unchanged (65.4% to 65.2%). Thus the change improves development classification, but does not establish better overall sourcing or ranking.

Selection was unstable: ten of the twelve candidate settings were selected in at least one outer split. The most frequent, unigrams with C=10 and no class weighting, was chosen in only 11 of 40 splits. Do not equate this frequency with a validated globally best configuration. The reported scores evaluate the nested selection procedure; no final production model or cutoff has been promoted.

## What changed

This experiment tunes the learned traditional classifier's regularization strength, word/word-pair representation and class weights. The vocabulary and classifier were fitted within each training split. Candidate choice used inner held-out predictions only, with no access to that outer fold's validation labels. Previously reported reference probabilities were reproduced exactly. No human labels, company descriptions, funding claims or website behavior were changed. This is classifier tuning, not neural encoder or Qwen fine-tuning.

## Practical next refinement

Keep the tuned procedure as a development candidate alongside the fixed reference and keyword baseline. Further useful work should address data coverage and the High/Medium boundary: reconcile more of the existing historical reviews under the current rubric, including similar-looking Low examples and clearly supported Medium cases. Do not select only easy positives. Any examples selected from model errors are development examples, not an independent test set.

A separate ranking-focused experiment could optimize a ranking objective inside training splits, but its success must be judged on both retrieval and graded ordering. Do not select a model solely because one displayed number improved. Preserve the proposal's common final evaluation of keywords, traditional ML, embeddings and LLM assistance once candidate versions are frozen. Single-reviewer and small-sample limitations remain.
