# Run the venture sourcing models

[Download the repository ZIP](https://github.com/dsdadiomov7/venture-sourcing-lab/archive/refs/heads/main.zip), extract it and open a terminal in the repository root. You can also clone the repository. To see a result before installing Python, open the [three example companies](example-companies.csv) and [their scored rankings](example-results.csv) side by side. The companies in this exercise are fictional.

## Run the first comparison

From the repository root, run these commands in a macOS or Linux terminal with Python 3.11 or 3.12. On Windows, use an Ubuntu WSL terminal for these commands.

```bash
cd walkthrough
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp example-companies.csv my-companies.csv
python test_companies.py my-companies.csv
```

Open `results/custom-rankings.csv` in a spreadsheet. Sort either rank column smallest to largest. Both methods put Example Benefits first. Its keyword score is 14 and its workflow TF-IDF score rounds to 1.907. The models use different score scales, so compare their positions across companies.

| Company | Keyword position | Workflow TF-IDF position |
| --- | ---: | ---: |
| Example Benefits | 1 | 1 |
| Example Routing | 2 | 2 |
| Example Staffing | 3 | 3 |

## Change the evidence

In `my-companies.csv`, change “disability insurance” to “disability coverage.” Keep the headers and save your changes. Run the command below and compare the two CSVs.

```bash
python test_companies.py my-companies.csv --out results/second-run.csv
```

The keyword score for Example Benefits falls from 14 to 9. Inspect `keyword_matches` to see why. The five-point phrase disappeared. Workflow TF-IDF still ranks Example Benefits first. Its score changes from about 1.907 to 1.847. I’d still explore the company because the buyer and the claims work stayed the same. Try a different buyer in the customer column and compare both scores. To test your own companies, use one row per name and give enough evidence to identify the customer, product and workflow. Model rankings help decide what to read first.

## Download and run the optional models

**MiniLM.** Install the encoder package in the same activated environment. The first run downloads the public [MiniLM encoder](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2). The trained relevance-classifier weights are included in this repository.

```bash
python -m pip install sentence-transformers
python test_companies.py my-companies.csv --minilm --out results/semantic.csv
```

Compare `minilm_rank` with `similarity_rank`. The first uses a classifier trained on graded examples. The second orders each description by its similarity to the thesis.

**Qwen.** [Install Ollama](https://ollama.com/download) and start it on the same computer running Python. Download the [1.7B model](https://ollama.com/library/qwen3:1.7b) and score the same CSV.

```bash
ollama pull qwen3:1.7b
python test_companies.py my-companies.csv --qwen --out results/qwen.csv
```

Compare `qwen_raw_rank` with `qwen_checked_rank`. Inspect the excerpt or validation reason when a checked score is missing. The evidence rule requires a verbatim excerpt of at most 20 words for a scored answer. The CSV also records the model digest and Ollama version. Use both flags to produce one CSV with all methods. If Ollama is unreachable, open it or start `ollama serve` in a separate terminal and retry.

## Check the weekly results

The three examples above let you test the software. I used different inputs for the two-week comparison.

1. Open the [results table](../README.md#what-i-found). With the course guest login, open [Model comparison](https://venture-sourcing-lab.dsdadio.chatgpt.site/weekly-review#weekly-positions) and choose a week. Compare the first five with the first ten. You can search by company name across the entire week.
2. For the offline version, extract the course submission ZIP and open `START-HERE-Model-Explorer.html`. The explorer contains all 40 November and 58 December profiles and the earlier 16-company H15 comparison.
3. To check the totals without downloading a model, run these commands from the **extracted course submission folder**. The saved responses and grades are in that package.

```bash
cd Evidence/Weekly-Qwen
python3 finalize.py Qwen-Weekly-Results.zip supplemental-ratings.csv reproduced
```

In `reproduced/final-precision.csv`, filter to `cutoff = 10` and add the `relevant` counts by method across both weeks. Qwen raw gives 4 + 5 = 9. MiniLM gives 3 + 5 = 8. The other three lists give 7 each. The estimates in the original results ZIP predate seven additional grades. The completed comparison uses those grades.

## Earlier studies

[October held-out evaluation](https://github.com/dsdadiomov7/venture-sourcing-lab/blob/d27e2ceaa81680a5cb448cba0bb03519a7e980be/research/outputs/final_review_results_2026-10-11/README.md) · [November workflow model evaluation](https://github.com/dsdadiomov7/venture-sourcing-lab/blob/d27e2ceaa81680a5cb448cba0bb03519a7e980be/research/outputs/h14_evaluation_2026-11-16/README.md)

For the November rankings and the H15 evaluation, the course package includes a separate `Model-Lab` folder. Follow `Model-Walkthrough.pdf` to replay the saved inputs. Downloading new model versions can change the scores.

## Project contributions

I set the sourcing criteria and graded the companies. I used ChatGPT to help write and debug the walkthrough code, review the analysis and edit the report and slides. I used AI-assisted research for the separate December 9 coverage audit.
