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

## Compare both Qwen rankings

The `--qwen` example above reproduces the original scoring and quote check. For the current two-pass approach, run this in the same activated environment from `walkthrough/` with Ollama running locally. The command includes the first pass and asks [eight additional questions](weekly/qwen-prompt.json) about each profile. The installed Ollama version must return first-token log probabilities.

```bash
python test_companies.py example-companies.csv --qwen-points --out results/two-passes.csv
```

Sort the CSV by either rank column, smallest first. Look at `tfidf_rank` alongside it.

| Column | What it tells me |
| --- | --- |
| `qwen_default_rank` | Original Qwen score first, higher point total for ties |
| `qwen_points_first_rank` | Point total first, higher original Qwen score for ties |
| `qwen_raw` and `qwen_points` | Original fit from 0 to 1 and the separate assessment out of 100 |
| `points_insurance`, `points_automation`, `points_benefits`, `points_fit`, `points_evidence` | The five awards that make up the point total |
| `qwen_points_status` and `qwen_rubric` | Whether the second pass was valid and which questions were used |

A missing primary score leaves a blank rank in that view. If both scores match, the walkthrough uses a stable key based on the company name. The hosted site and the study replay each use their own fixed candidate order. Changing the order of rows in your CSV will not change who wins a tie.

For your own CSV, you can supply **both** `customer_name` and `customer_story_url` for a verified customer deployment. The named example earns five evidence points. I check the link myself. The script checks the URL format and does not fetch it. Leave both fields blank if there is no example. A profile without a linked story can earn at most 95 points. The walkthrough runs locally and never publishes a batch to the website.

To check how scores, ties and missing responses are handled without installing a model, run `python -m unittest test_qwen_points` from this folder. [See how I use the two views](../docs/WEEKLY_SHORTLIST.md).

## Check the weekly results

Over the semester, I completed **547 manual reviews** covering an estimated **508 companies and issuers**. The [review count](../research/README.md#semester-review-count) explains how I grouped repeat entries. For the final comparison, four methods ranked 98 companies from two funding weeks. I graded 59 with the rankings hidden.

The examples above use fictional companies. To check the study with the saved data, extract the full course ZIP. In the steps below, the **extracted course submission folder** means `Supporting-Materials`.

1. Open the [results table](../README.md#what-i-found). With the course guest login, open [Model comparison](https://venture-sourcing-lab.dsdadio.chatgpt.site/weekly-review#weekly-positions) and choose a week. Compare the first five with the first ten. You can search by company name across the entire week.
2. For the offline version, open `START-HERE-Model-Explorer.html` in `Supporting-Materials`. The explorer contains all 40 November and 58 December profiles and the earlier 16-company H15 comparison.
3. To check the totals without downloading a model, run these commands from the **extracted course submission folder**. The saved responses and grades are in that package.

```bash
cd Evidence/Weekly-Qwen
python3 finalize.py Qwen-Weekly-Results.zip supplemental-ratings.csv reproduced
```

In `reproduced/final-precision.csv`, filter to `cutoff = 10` and add the `relevant` counts by method across both weeks. Qwen raw gives 4 + 5 = 9. MiniLM gives 3 + 5 = 8. The other three lists give 7 each. The estimates in the original results ZIP predate seven additional grades. The completed comparison uses those grades.

### Reproduce the tiebreaker

From a new terminal in the **extracted course submission folder**, run the following command with Python 3. It uses the saved scores. The public examples above use fictional inputs, and the live list changes over time.

```bash
python3 Evidence/Tiebreaker/replay.py
```

Open `Evidence/Tiebreaker/reproduced/summary.csv`. Add `graded_first5` across the two weeks by method. Original Qwen gives 6, the default gives 7 and points first gives 4. At ten per week, `graded_first10` gives 9, 9 and 8. The `full_` and `ungraded_` columns show what changes when all 98 companies return to the pool.

In the same folder, open `rankings.csv` and look for Playbook. Its original rank is 7 and its default rank is 3. The `points_only` comparison preserves the older fixed order for equal point totals. The site uses `points_first` for the alternate view. To see the results without running code, open `Qwen-100-Point-Comparison.html` in the submission folder.

## Earlier studies

[October held-out evaluation](https://github.com/dsdadiomov7/venture-sourcing-lab/blob/d27e2ceaa81680a5cb448cba0bb03519a7e980be/research/outputs/final_review_results_2026-10-11/README.md) · [November workflow model evaluation](https://github.com/dsdadiomov7/venture-sourcing-lab/blob/d27e2ceaa81680a5cb448cba0bb03519a7e980be/research/outputs/h14_evaluation_2026-11-16/README.md)

For the November rankings and the H15 evaluation, the course package includes a separate `Model-Lab` folder. Follow `Model-Walkthrough.pdf` to replay the saved inputs. Downloading new model versions can change the scores.

## Project contributions

I set the sourcing criteria and graded the companies. I used ChatGPT to help write and debug the walkthrough code, review the analysis and edit the report and slides. I used AI-assisted research for the separate December 9 coverage audit.
