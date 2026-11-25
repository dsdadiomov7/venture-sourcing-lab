# Local MiniLM experiment: checked results

October 6, 2026. User-supplied run on an Apple M1 Mac with 8 GB RAM; recorded Python 3.11.1 and scikit-learn 1.8.0. This is a local frozen-encoder embeddings experiment with a trained logistic-regression relevance classifier. It is not language-model pretraining or encoder fine-tuning.

The eight uploaded files are preserved unchanged. `verification.json` records the integrity and arithmetic checks. All 95 known labels, including Numerant = Medium, match the frozen development dataset. Five unknown labels remain excluded; all 100 reviewed rows remain excluded from a future test.

## Classification comparison

Same three outer evaluation folds; three inner folds select regularization. Broad relevance means Medium or High.

| Method | Precision | Recall | Binary F1 | Three-class macro F1 | Accuracy |
|---|---:|---:|---:|---:|---:|
| Frozen keywords | 85.7% | 14.3% | 24.5% | 29.2% | 56.8% |
| Existing TF-IDF model-selection procedure | 72.2% | 61.9% | 66.7% | 46.5% | 60.0% |
| MiniLM embeddings + trained classifier | 61.4% | 64.3% | 62.8% | 41.7% | 50.5% |

MiniLM found 27 of 42 relevant companies, versus 26 for the existing procedure, but produced 17 false positives versus 10. Its slightly higher recall came with lower precision, binary F1 and the primary three-class macro F1. The embeddings method did not win the primary classification comparison on this development sample. This does not establish that embeddings in general are inferior.

## Ranking comparison

The original generated `report.md` omitted the embeddings ranking row. The values below were recomputed from `predictions.json` and match `metrics.json`.

| Outer fold | Evaluation pool | Existing Precision@10 | MiniLM Precision@10 | Existing NDCG@10 | MiniLM NDCG@10 |
|---|---:|---:|---:|---:|---:|
| 1 | 32 | 70.0% | 70.0% | 0.558 | 0.619 |
| 2 | 32 | 80.0% | 60.0% | 0.711 | 0.551 |
| 3 | 31 | 70.0% | 90.0% | 0.491 | 0.728 |
| Descriptive mean across folds | — | 73.3% | 73.3% | 0.586 | 0.633 |

Both methods placed 22 relevant companies in the 30 combined top-10 slots from the three separate folds. This is not a single global top-30 or deployed-model score. MiniLM's higher mean graded NDCG suggests a potentially useful ranking tradeoff, with substantial fold variation. It is not evidence of a statistically significant improvement. No choice or threshold was tuned on these outer scores in this run.

## What is and is not verified

The uploaded input/script/protocol hashes match the frozen project. Every aggregate, fold and source/description-subgroup classification measure was recomputed. Probability sums, predicted classes, ranking scores, both @10 and @20 metrics, and outer/inner group boundaries were checked. This validates the saved results; it does not independently rerun the embedding encoder or establish factual correctness of labels and source text.

`model.json` is still the final word-TF-IDF candidate fitted on all development labels. It is not an exported MiniLM classifier. The comparison script evaluates the embeddings head within folds but does not export a final embeddings deployment model. The live website is unchanged.

Checkpoint hashes and dimension (384) are recorded. The upload does not record the exact sentence-transformers/torch versions, actual checkpoint revision text, inference device, runtime or peak memory. Capture the environment and checkpoint revision before claiming complete computational reproducibility. No paid inference API was used in the supplied local workflow; no cost or performance benchmark was measured.

## Next step

Run the remaining fixed-prompt local LLM comparison using the existing label-blind requests. Preserve its exact outputs, model identity/version, abstentions and evidence citations. Then choose and freeze the final approach before selecting fresh companies for the final test. All previously reviewed and historical-pilot companies must be screened using `../final_test_boundary_2026-10-06/registry.json`; manual alias/issuer checks still apply. A single reviewer remains the agreed protocol.

These are exploratory development results on previously inspected, enriched samples, not an untouched test or a measure of market-wide recall. Funding eligibility and source factuality remain separate assessments.

To repeat the artifact checks from the repository root:

```bash
python research/scripts/verify_local_embedding_run.py research/outputs/local_minilm_2026-10-06 --output /tmp/minilm-verification.json
```

The verification output path must not already exist.
