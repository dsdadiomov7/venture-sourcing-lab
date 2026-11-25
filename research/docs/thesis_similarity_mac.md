# Direct thesis similarity — local development experiment

Status: the October 9 Mac run is complete and its saved vectors, scores and metrics have been verified. See the [results](../outputs/thesis_similarity_2026-10-09/README.md). Instructions below reproduce inference; no live search change or final-test performance is claimed.

This adds the proposal's company-to-thesis similarity method alongside the existing MiniLM + logistic-regression classifier. It does not replace or retrain the existing models. The frozen October 6 MiniLM checkpoint encodes the exact archived company text and the unchanged `semantic_query`. Cosine similarity ranks companies; labels are used only afterward to evaluate the ranking.

## Run on the Mac

1. Download the latest ZIP from GitHub branch **research/r1-single-reviewer-calibration-2026-10-04** and unzip into a new folder. Keep the previous project, its `.venv`, model files and results. Do not replace old results. GitHub's main branch does not contain this research update.
2. Use the Python environment that successfully ran the MiniLM experiment. An already active environment can be reused while changing to the newly downloaded project folder. If necessary, activate the old project's `.venv/bin/activate` using its full path. You do not need to run Qwen or download another model.
3. From the new repository's top-level folder, run:

```bash
python research/scripts/compare_thesis_similarity.py
```

The helper first checks the original saved checkpoint at `~/.cache/venture-sourcing-models/minilm`, then searches project `models`, `research/models`, and `.models` directories, the corresponding locations in other `venture-sourcing-lab*` folders under Desktop/Downloads, and the standard MiniLM Hugging Face cache. It accepts only the file hashes from your previous run. No network access, remote model code, API credential, or automatic download is used.

If it cannot find the checkpoint, locate the folder containing `modules.json`, `model.safetensors`, and `download-revision.txt` from the previous MiniLM run. Use that folder's absolute path:

```bash
python research/scripts/compare_thesis_similarity.py --model "$HOME/.cache/venture-sourcing-models/minilm"
```

This is the exact save location used in the October 6 Mac setup. If you deliberately moved the saved model, substitute its actual location. The raw Hugging Face cache may have different serialized files from the exported checkpoint; use the saved copy. The checkpoint includes both weights and tokenizer/configuration files. A different revision is rejected instead of silently changing the experiment. `--check` validates inputs and checkpoint without running inference. If the environment reports `No module named sentence_transformers`, use the original MiniLM environment rather than the environment used only for Qwen. Missing or incompatible dependencies should be resolved explicitly, not by changing the checkpoint or suppressing validation.

## What to return

The command prints two exact paths when finished:

- `report.html`: open in a browser for the visual comparison and metric explanations. It works offline and supports browser printing.
- `thesis-similarity-<timestamp>.zip`: upload this single ZIP to the conversation. It contains metrics, all 100 company scores, embeddings for numerical audit, runtime/package/checkpoint provenance, the visual report, and file hashes.

Each invocation uses a new timestamped output directory. Existing folders and ZIPs are never overwritten. You do not need to rerun the trained classifiers: the helper verifies and reuses their saved outer-fold predictions and independently recomputes their ranking metrics.

## Evaluation contract

- Frozen 100 reviewed companies, 95 known labels, 5 Unknown excluded from headline evaluation. Unknowns are still scored and retained, never converted to Low.
- Identical three evaluation pools and identity groups as the previous MiniLM experiment. Company source strings are used byte-for-byte, including their original separators. No reviewer rationale or financing judgment is added to model input.
- The thesis text was created during development and is not independent of the research history. This is exploratory development evidence, even though the cosine method does not fit on labels.
- Rankings at K=10 and K=20. Precision and Recall treat Medium/High as relevant; NDCG uses Low/Medium/High gains 0/1/3. Exact score ties are averaged.
- Compare keywords, TF-IDF selection, MiniLM + classifier, and direct similarity. Means are over three separate pools, not a global top-30. No significance or confidence claim.
- Direct similarity has no Low/Medium/High thresholds, so classification precision/recall/F1 and confusion matrices are **not applicable** to this method. Precision@K and Recall@K answer ranking questions. A classifier threshold experiment would be a separate development revision.
- CPU inference and batch size 8 limit memory demands; actual runtime is recorded. No paid inference API. Electricity, hardware cost, peak memory and analyst time are not measured.
- The saved company/thesis vectors permit score and metric checks without rerunning the encoder. They do not independently prove that the encoder generated those vectors.
- Funding eligibility and factual accuracy are separate. SEC amounts sold are not confirmed round sizes or evidence of an open raise.

## Final-test boundary and proposal completion

The October 8 final-test protocol remains preserved as version 1. **This new comparison is development-only and is not automatically added to that frozen protocol.** Before selecting a fresh test sample, issue a prospective protocol revision if similarity will be included. Specify its exact thesis/checkpoint/scoring rule, ranking endpoints and artifact hashes. Do not select or adjust the thesis using final-test results.

Remaining separate work: error analysis and one documented development improvement; final MiniLM head and fresh-test adapter; blinded fresh-company review; more labels toward the proposal's approximately 300-company target; field-level extraction and duplicate audits; support/factuality review beyond exact quotes; measured analyst review time; results-page integration and final report/presentation. The single-reviewer limitation remains and cannot be replaced by model-generated labels.

## Developer verification

```bash
python -m unittest discover -s research/tests -p test_thesis_similarity.py
```

These checks verify cosine geometry, invalid-vector rejection, unknown exclusion, tie averaging, immutable-input/checkpoint protection, and reuse of saved baseline metrics. Synthetic test scores are not research performance results.
