# Local LLM comparison on David's Mac

For Apple M1, 8 GB RAM, macOS 15.4 and Python 3.11.1. Prepared October 8, 2026. The runner and evaluator were checked with synthetic responses; no actual LLM results have been produced yet.

This adds a fixed-prompt classifier to the existing keyword, TF-IDF and MiniLM experiments. It uses the same frozen company text and rubric without sending human grades or notes to the model. It does not fine-tune Qwen. Local inference requires no paid API; downloads, storage, electricity and processing time still use your computer's resources.

## 1. Install Ollama and the small model

Download [Ollama for Mac](https://ollama.com/download/mac), move it into Applications, and open it. If prompted to install its command-line tool, accept. macOS 15.4 meets Ollama's documented macOS 14 minimum. The official `qwen3:1.7b` download is about 1.4 GB; runtime memory is larger. Close memory-heavy applications while running the experiment. Do not choose a cloud model.

To disable Ollama cloud features for the app, run this in Terminal, then fully quit and reopen Ollama:

```bash
launchctl setenv OLLAMA_NO_CLOUD 1
```

In Terminal, check the installation and download the local model:

```bash
ollama --version
ollama pull qwen3:1.7b
```

`pull` downloads the model and returns to the command prompt. A paid account or API key is not needed for this public local model. If `ollama` is not found, reopen Terminal after installing the app/command-line tool.

## 2. Get the new project code

Open the [research branch](https://github.com/dsdadiomov7/venture-sourcing-lab/tree/research/r1-single-reviewer-calibration-2026-10-04), choose **Code → Download ZIP**, and extract it into a fresh folder. Keep your earlier folder and results. A ZIP download does not update automatically when GitHub changes.

Type `cd ` in Terminal (including the trailing space), drag the new extracted folder into Terminal, and press Enter. Then run:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r research/requirements-development.txt
```

You do not need to reinstall MiniLM or sentence-transformers to run this LLM comparison. The inference runner itself uses only Python's standard library; the evaluator uses the project's existing analysis dependencies.

## 3. Run the 100 label-blind requests

Keep Ollama open. Run:

```bash
python research/scripts/run_local_llm.py
```

The script prints progress out of 100. It sends one request at a time to `127.0.0.1:11434`, bypasses HTTP proxy settings, refuses redirects/cloud metadata, and requires an already downloaded local GGUF model. It does not pull a model, sign into a provider, or send your requests to a hosted API. Qwen thinking is disabled for this fixed experiment; temperature is zero, seed is 20261008, context is 4096, and output is capped at 512 tokens. Inputs are checked against a conservative context bound, not silently shortened.

If interrupted, run the **same command** again. Completed records are saved atomically and skipped. A changed request file, model digest, Ollama version or runner code requires a new output directory; no existing experiment is silently overwritten. A generation interrupted before its result is durably saved may need to run again. Do not update Ollama or its model in the middle of a run.

Invalid JSON, a truncated answer, or unsupported evidence becomes an explicitly flagged abstention. The original response is preserved. The script never retries until it gets a desired label. Connection failures stop the run so you can restore Ollama and resume. Model scores are reported relevance scores, not calibrated confidence.

## 4. Evaluate after inference finishes

Run:

```bash
python research/scripts/evaluate_local_llm.py
```

This step reads your labels, checks every answer against its raw response and source/prompt hashes, and compares against the saved local MiniLM experiment on the same 95 known labels and folds. It makes no network calls and does not retrain the baseline models.

The protocol keeps model/invalid-output abstentions in classification denominators and places them last for ranking. The five *human* unknown labels remain excluded from primary metrics; all-100 ranking precision bounds are also included. The confusion matrix has an explicit abstention column. No threshold is tuned on these results. Tests use synthetic replies only; their scores are never research findings.

The evaluation output directory must be new. If you need to repeat an evaluation without changing predictions:

```bash
python research/scripts/evaluate_local_llm.py --output research/outputs/local-llm-evaluation-repeat
```

## 5. Return the results

Open both folders:

```bash
open research/outputs/local-llm-evaluation
open research/outputs/local-llm-run
```

Upload `report.md` and `metrics.json` from the evaluation folder, plus `predictions.json` and `manifest.json` from the run folder. Keep the `record-001.json` through `record-100.json` files too; these preserve raw replies for audit. For the complete audit, compress and upload the `local-llm-run` folder as well. Do not upload the model weights or `.venv` directory.

The manifest records the model digest/quantization/template, Ollama version, Python/platform, request hash and generation settings. Timings cover local inference requests, not downloads or a hardware benchmark. Seeds/temperature improve repeatability but do not guarantee bit-identical results on different runtimes or hardware.

R1 and R2 are development data. After all comparisons are complete, freeze the final approach and screen fresh companies against the full historical exclusion registry before collecting final-test labels. The website ranking remains a separate deployment decision.

## Sources and validation

- [Ollama macOS requirements](https://docs.ollama.com/macos)
- [Qwen3 1.7B model, size and license](https://ollama.com/library/qwen3:1.7b)
- [Chat API and generation controls](https://docs.ollama.com/api/chat)
- [Structured output schemas](https://docs.ollama.com/capabilities/structured-outputs)
- [Local models and digests](https://docs.ollama.com/api/tags)
- [Ollama FAQ, including cloud disabling and context](https://docs.ollama.com/faq)

Validation command:

```bash
python -m unittest discover -s research/tests -p test_local_llm.py
```

Seven tests cover field restrictions, frozen request hashes, context overflow, malformed/truncated answers, local-only checks, resume/model-change behavior, full inference-to-evaluation handoff using synthetic responses, raw-output tampering, and abstention denominators. Actual Ollama compatibility and model quality are verified by the first real local run; they have not been simulated as measured results.
