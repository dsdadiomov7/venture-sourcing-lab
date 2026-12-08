# Model walkthrough

Download the [repository ZIP](https://github.com/dsdadiomov7/venture-sourcing-lab/archive/refs/heads/main.zip), extract it and open `walkthrough/START-HERE-Model-Explorer.html` in a browser. You can also clone this repository. The weekly review compares 40 companies. The H15 study compares six ways of scoring the same 16 companies.

## Explore the rankings

Open Recoop Disaster Insurance in the weekly view. Keywords ranked it fifth, MiniLM first and workflow TF-IDF second. The company card shows the evidence behind those positions, its website and the reviewer’s grade. Switch the ordering to see which companies move into the first ten. Export the visible rows to compare them in a spreadsheet.

In H15, choose **Qwen checked**, show **All ranks**, and open **Coframe**. Qwen quoted a placeholder that met the format rule. Read the company evidence to judge whether the excerpt supports the score. Tied H15 scores share a rank range. The weekly view uses the original tie-break.

## Reproduce the results

From the repository root, use Python 3.11 or 3.12 on macOS or Linux. On Windows use Ubuntu under WSL for these commands.

```bash
cd walkthrough/Model-Lab
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python replay.py
```

The replay uses the archived weekly model parameters and MiniLM embeddings. It verifies each of the 40 positions under each method and re-evaluates the original H15 responses. Open `results/weekly-rankings.csv` for company-level scores and ranks. The weekly top tens contained three relevant companies for keywords, three for MiniLM and four for workflow TF-IDF. H15 metrics are in `results/h15-metrics.json`.

## Score your own companies

Start in the same activated environment. Copy the supplied three-company example and run it once before changing any descriptions.

```bash
cp example-companies.csv my-companies.csv
python test_companies.py my-companies.csv
```

Open `results/custom-rankings.csv`. Example Benefits ranks first under both methods, with 14 keyword points and a workflow TF-IDF score of about 1.907. Change “disability insurance” to “disability coverage” and rerun with `--out results/run2.csv`. The keyword score falls to 9. The CSV includes each matched term, score and rank.

For fresh MiniLM scores, install its encoder package in the same environment. The first run downloads the public encoder and applies the included classification weights.

```bash
python -m pip install sentence-transformers
python test_companies.py my-companies.csv --minilm --out results/semantic.csv
```

For fresh Qwen scores, [install Ollama](https://ollama.com/download) and start the local service on the computer running Python.

```bash
ollama pull qwen3:1.7b
python test_companies.py my-companies.csv --qwen --out results/qwen.csv
```

Compare the raw and evidence-checked Qwen ranks and inspect the quote or validation reason. Use both `--minilm --qwen` for one combined CSV. Fresh downloads can produce different outputs. The historical Qwen run used Ollama 0.40.2. Its prompts, model digest and settings are in [the original protocol](Model-Lab/h15-runner/october-protocol.json).

[Printable walkthrough](Model-Walkthrough.pdf) · [Example input CSV](Model-Lab/example-companies.csv) · [Weekly rankings](Model-Lab/weekly/reference-rankings.csv) · [H15 model comparison by company](Model-Lab/h15-recorded/company-comparison.csv)
