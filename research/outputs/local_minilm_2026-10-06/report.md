# Ranking development comparison — October 6, 2026

One reviewer · 95 known labels · 5 unknown labels excluded. Numerant is Medium.

**These are development results, not a new held-out test.** R1 and R2 were already inspected. Three outer grouped folds estimate development performance; three inner grouped folds choose features and regularization using macro F1. All vocabularies, IDF weights and classifiers are fitted inside their training folds. Original holdout reports remain unchanged.

| Method | Precision, Medium/High | Recall, Medium/High | Binary F1 | Three-class macro F1 | Accuracy |
|---|---:|---:|---:|---:|---:|
| word_tfidf | 66.7% | 61.9% | 64.2% | 43.4% | 55.8% |
| word_character_tfidf | 70.6% | 57.1% | 63.2% | 45.3% | 58.9% |
| inner_selected | 72.2% | 61.9% | 66.7% | 46.5% | 60.0% |
| semantic_embeddings | 61.4% | 64.3% | 62.8% | 41.7% | 50.5% |
| frozen_keywords | 85.7% | 14.3% | 24.5% | 29.2% | 56.8% |
| majority | undefined | 0.0% | 0.0% | 23.9% | 55.8% |

Precision asks how many recommendations matched your Medium/High labels. Recall asks how many Medium/High companies in this reviewed sample were found. Three-class macro F1 weighs Low, Medium and High equally. These metrics measure agreement with one reviewer, not funding verification or market-wide recall.

The inner_selected procedure chooses between word-only and word-plus-character features using inner-fold results. Its outer predictions assess that selection procedure. Comparing the separate family rows after seeing their outer scores is exploratory.

## Ranking within each outer evaluation fold

| Fold | Method | Pool | Precision@10 | Recall@10 | NDCG@10 |
|---|---|---:|---:|---:|---:|
| 1 | frozen_keywords | 32 | 56.6% | 40.4% | 0.551 |
| 1 | inner_selected | 32 | 70.0% | 50.0% | 0.558 |
| 2 | frozen_keywords | 32 | 54.7% | 36.4% | 0.513 |
| 2 | inner_selected | 32 | 80.0% | 53.3% | 0.711 |
| 3 | frozen_keywords | 31 | 47.5% | 36.5% | 0.451 |
| 3 | inner_selected | 31 | 70.0% | 53.8% | 0.491 |

Ranking averages score ties. NDCG rewards High above Medium. The JSON includes @20, per-class confusion matrices, source/description subgroups, and every train/validation/evaluation ID. Scores are not calibrated probabilities.

## Semantic and LLM experiments

- semantic_embeddings: evaluated. See metrics.json for measured results.
- llm_assisted: not_run. No independently executed, provenance-checked LLM predictions supplied.

No semantic or LLM score is fabricated. Label-blind requests are ready in llm-requests.jsonl. Supply a local embedding checkpoint or externally generated, provenance-checked LLM predictions to run those comparisons. The embeddings encoder is frozen; only its classifier head is trained. LLM classification uses prompting, not fine-tuning.

## Final-test boundary

All 100 reviewed rows, including unknown labels, are recorded in final-test-exclusions.json. No fresh final-test sample has yet been selected or labeled. Freeze the model, rubric and prompt first; then sample new companies and check normalized names, aliases, official sites, evidence URLs and SEC issuers against the registry. Do not reuse either reviewed batch as an untouched test.

## Limitations and research status

- Single reviewer, nonrandom enriched sample, small class counts and inconsistent description coverage.
- Identity grouping is conservative and deterministic but cannot prove all aliases were resolved. Shared evidence stays in one fold.
- Business descriptions include source excerpts and analyst paraphrases; human source/funding corrections are not new model features.
- A financing eligibility decision needs separately verified stage/date/event. SEC securities amounts sold do not establish a venture-round size or current open raise.
- The portable model was fitted on all known development labels after evaluation. It is a research candidate, not a deployed model or a fresh-test result.

## Reproduction

Run `python research/scripts/compare_development.py --output research/outputs/development-rerun` from this branch. Existing output directories are never overwritten. Python/scikit-learn versions and input/code hashes are in metrics.json. Optional flags: `--embeddings-model /local/checkpoint` and `--llm-predictions /path/run.json`.
