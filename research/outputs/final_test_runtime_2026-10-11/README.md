# Runtime amendment for Ollama 0.40.2

The user confirmed both the CLI and running local server are Ollama 0.40.2. The October 9 v2 protocol requires 0.40.1. This separate v3 execution profile explicitly records the change before the first 50-company model run. It does not replace the original v2 files or claim exact reproduction of the earlier runtime.

The amendment was made after receiving the human labels. It is a documented post-label runtime deviation, not a fully prospective protocol. Model artifacts, Qwen model digest, prompts, generation options, embedding settings, company selection, evidence, human ratings and metric definitions remain unchanged. Qwen outputs may differ across runtime versions. This remains a single-reviewer test with only one High label and the evidence limitations recorded in the label audit.

`fresh_test_ollama_0402.py` is the original adapter with only two code changes: its bundle path and explicit acceptance of the original v2 input packet under the v3 execution protocol. It still rejects a mismatched model digest, runtime, dependency version, modified frozen asset, altered inference archive or label/packet mismatch. The new readiness manifest verifies every original v2 dependency plus this versioned profile. No experiment thresholds or model parameters are selected from test labels.

Run from the newly downloaded repository root:

```sh
python3 research/scripts/run_fresh_review_mac.py
```

The standard-library launcher checks existing virtual environments in the user's established project locations, verifies pinned package versions and study files, runs the models with their installed local checkpoints, evaluates once, and creates `fresh-review-results-2026-10-11.zip`. It does not install packages, train models, download weights, or change website access/deployment. An optional `--python /absolute/path/to/.venv/bin/python` specifies an existing environment. `--check-only` verifies the environment and study files without inference.

Partial inference resumes only through the original adapter's input/hash guards. Completed predictions and evaluation outputs are preserved rather than overwritten. Keep the first results archive for independent arithmetic and provenance verification. Report the actual Ollama version in the capstone.
