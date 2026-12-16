# Venture sourcing research

[Project overview](../README.md) · [Run the models](../walkthrough/README.md) · [Company review protocol](docs/company_review_pilot.md)

## Semester review count

From September through December 2026, I completed **547 manual reviews** covering an estimated **508 companies and issuers**. I revisited some companies as I refined the criteria for Unum and Colonial Life.

| Review period | Manual reviews | Estimated additional companies and issuers |
| --- | ---: | ---: |
| Through November 20, across 19 batches | 488 | 449 |
| Funding week of November 23–29 | 27 | 27 |
| Funding week of November 30–December 6 | 32 | 32 |
| **Semester total** | **547** | **508** |

I matched names and earlier identity records to group reviews of the same company or issuer. By November 20, I had reviewed 24 groups more than once, accounting for 39 repeat reviews. The 17 ratings for November 13–19 were already in that count of 488.

The final comparison added 59 ratings. I found no matching names in the earlier inventory after standardizing capitalization, punctuation and common legal suffixes. The estimate of 508 includes investment funds and some unresolved identities. I excluded the 39 profiles I did not grade in the final comparison and the separate December 9 audit of funding signals.

Report page 12 and `Supporting-Materials/Evidence/README.md` in the course submission explain how to check these totals.

## Weekly comparison

I treated each list as a decision about where to spend my time. I gave each method ten names per week and asked how many companies I’d explore for Unum or Colonial Life. I used High for a strong fit, Medium for a lead I’d explore and Low for a weak fit. I checked the financing separately.

- **November 23–29, 2026.** I combined the three original top tens, removed duplicates and graded 22 of 40 companies with ranks hidden. Six earned Medium and 16 earned Low. Workflow TF-IDF found four relevant names. Keywords and MiniLM found three each. My notes questioned two Medium grades. When I counted both as Low in a separate check, TF-IDF and MiniLM tied at three. I kept my submitted grades in the main results.
- **November 30–December 6.** The original lists gave me 22 distinct names out of 58. I mixed in eight companies drawn at random from the other 36 before grading. I rated all eight Low. With such a small sample, I could still have missed relevant companies below tenth place.
- **Later Qwen comparison.** I used those same 98 profiles, without supplying my grades or the other models’ ranks. I kept all 52 original grades and graded seven more companies with their rankings hidden. I ended up with 27 grades for November and 32 for December. This let me measure precision at ten for every method. I can’t measure full recall across both weeks because 39 companies remain unreviewed.

I also asked Qwen for an exact quote of 20 words or fewer from each profile. Only 49 of 98 responses passed all the checks. Putting failed responses last cost two relevant picks across the two weeks. I kept Qwen’s original score as my first criterion and check the source myself before passing a lead along.

[Two-week results](../README.md#what-i-found) · [Company rankings on the live site](https://venture-sourcing-lab.dsdadio.chatgpt.site/weekly-review) · [How to reproduce the results](../walkthrough/README.md#check-the-weekly-results)

## How I tested the tiebreaker

All ten November picks tied at 1.00 on the original Qwen score. I wanted to know whether asking more specific questions about the product and buyer would help me choose what to read first. I used the same profiles and the same 59 grades. I chose this ordering after I knew the grades, so I treat the result as exploratory.

| Order | Nov. first 5 | Dec. first 5 | First 5 per week | First 10 per week | Mean NDCG@10 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original Qwen, fixed ties | 2 of 5 | 4 of 5 | 6 of 10 | 9 of 20 | 0.587 |
| **Original Qwen, then 100 points** | **3 of 5** | **4 of 5** | **7 of 10** | **9 of 20** | **0.626** |
| 100 points, then original Qwen | 2 of 5 | 2 of 5 | 4 of 10 | 8 of 20 | 0.468 |

I ranked the 27 graded November and 32 graded December companies within each week. The counts include my Medium and High grades. For NDCG@10, I gave Low, Medium and High gains of 0, 1 and 3, discounted lower ranks and averaged the two weekly scores.

The gain came from November. Inqase moved from sixth to second and Playbook from seventh to third. AidenAI fell from fourth to eighth. I rated all three Medium, so the net gain in the first five was one.

**What happens when I restore all 98 companies?** Every first-five pick still has a grade. In the two full top tens, original Qwen has nine confirmed leads and no missing grades. The default has nine confirmed leads and one unrated company. Putting points first gives seven confirmed leads and four unrated companies. I can’t conclude that the default finds more relevant leads at ten.

The earlier points-only test kept a fixed order for equal point totals. The current points-first view uses Qwen’s original score to settle those ties. Both current views use a fixed order for exact ties on both scores.

[Scoring questions and weights](../docs/WEEKLY_SHORTLIST.md#how-i-assigned-the-points) · [Reproduce the two rankings](../walkthrough/README.md#check-the-weekly-results)

## Earlier evaluations

| Study | Question | Where to look |
| --- | --- | --- |
| October broad search | Which model puts the most relevant companies in the first ten? | [Seven ranking methods on 48 graded companies](https://github.com/dsdadiomov7/venture-sourcing-lab/blob/d27e2ceaa81680a5cb448cba0bb03519a7e980be/research/outputs/final_review_results_2026-10-11/README.md) |
| November workflow model | How many useful leads survive a classification cutoff? | [Ranks and predictions on 21 operating companies](https://github.com/dsdadiomov7/venture-sourcing-lab/blob/d27e2ceaa81680a5cb448cba0bb03519a7e980be/research/outputs/h14_evaluation_2026-11-16/README.md) |
| November model experiments | How do buyer information and workflow descriptions affect ranking? | [Experiment summary and comparison results](https://github.com/dsdadiomov7/venture-sourcing-lab/blob/d27e2ceaa81680a5cb448cba0bb03519a7e980be/research/outputs/h14_workflow_experiment_summary_2026-11-18/README.md) |

I was the sole reviewer. The samples and scoring rules changed as I tested different questions. The links above preserve the results at the Git revisions used for each comparison.

## Quick start

From the repository root, use Python 3.11 or newer to run the original pipeline on synthetic records.

```bash
cd research
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python scripts/run_pipeline.py
python -m unittest discover -s tests
```

The pipeline reads `data/raw/sample_announcements.jsonl` and writes three files.

- `data/processed/canonical_announcements.csv`
- `outputs/ranked_opportunities.csv`
- `outputs/run_summary.json`

I use these synthetic records to check that the software runs. The study results above come from the reviewed company samples.

## Repository map

```text
config/                 Generalized investment-thesis configuration
data/raw/               Source announcements (synthetic sample included)
data/processed/         Generated canonical datasets
docs/                   Methodology, schema, labeling, and milestone documents
outputs/                Generated rankings and run summaries
scripts/                Command-line entry points
src/venture_sourcing/   Reusable Python package
tests/                  Unit tests
```

## September pilot archive

The sections below preserve the pilot’s scope and status at the time. Later evaluation results are linked above. [September milestone notes](PROJECT_STATUS.md) · [Company profile audit](data/enrichment/README.md)

<details>
<summary>September pilot, implementation milestones and original research plan</summary>

## September 2026 pilot for early-stage life and health insurance

**Start with the [combined company review pilot](docs/company_review_pilot.md).**
The combined pool has 3,097 source records (2,488 news and 609 SEC). A 50-entry
review packet and a separate 15-entry independent subset are ready, with source
links, missing-data flags and blank human labels. All company matches remain
provisional until reviewed. The 60-test research suite passes.

The active scope is pre-seed through Series B, announced in the last 90 days by
default. See [the focused study guide](docs/life_health_study.md) for the dataset,
review forms, training/evaluation commands and remaining human work.

**The September pilot combined SEC filings and news.** Use
`data/life_health/combined_2026-09-27.json` and the
[combined-source guide](docs/combined_sources.md). SEC-only discoveries are retained;
possible news matches are linked for review, with no automatic stage/amount copying.
Additional SEC review packets are in `outputs/life_health_sec_2026-09-27/`.

The expanded September 27 snapshot contains **2,488 discovery URLs**, including
898 headlines with a financing signal. These are unverified sources, not that many
relevant companies. [Six new review batches](outputs/life_health_expanded_2026-09-27/README.md)
contain **278 additional candidates** (218 insurance-query candidates, 60 controls),
with a 22-candidate shortfall against the 300-review target. The original 48-record
calibration pilot is preserved. Unknown stages and company aliases require review.

TF-IDF/logistic regression code and embedding/LLM comparison adapters are implemented.
At the September milestone, evaluation on human-labeled real data was still pending. Training requires verified
original text, adjudicated human labels and a frozen company-separated split.

## Research question

Can an NLP- and machine-learning-based system identify and rank strategically relevant venture opportunities more accurately than traditional keyword-based deal-flow monitoring?

## Implementation milestones

### Version 0.3 — SEC Form D ingestion and source linkage

Official 2025 Q1–Q4 bulk data are joined and checked against the existing pilot.
The output retains 24 distinct candidate filings for 12 of 48 pilot companies;
only six companies have exact normalized-name candidates. **No entity or round
match is confirmed.** Broad candidates include unrelated name lookalikes.

See `data/sec/review.md` for the source-linked review queue, `data/sec/pilot_matches.json`
for provenance and diagnostics, and `data/sec/README.md` for reproducible download
and import commands. Amendments, amount sold versus offered, pooled funds,
missing values and source conflicts are handled explicitly. The website is unchanged.

### Version 0.2 — real-source metadata pilot

50 individually opened issuer announcements from 2025 represent 48 companies and
48 round families. The manifest contains source links, factual metadata, explicitly
marked assistant paraphrases and funding-quality notes. It is a convenience sample
for schema testing and rubric calibration, **not a full-text model corpus or ground truth**.

From this directory, rebuild the EDA and two blank independent reviewer packets:

```bash
PYTHONPATH=src python scripts/build_pilot.py
PYTHONPATH=src python -m unittest discover -s tests -v
```

Open `outputs/pilot/pilot_report.html` for the descriptive report and
`outputs/pilot/reviewer_R1.html` / `reviewer_R2.html` for local review. Reviewer pages
do not upload or automatically persist responses: download JSON before closing.
Different people must complete the two packets. The 48 review items include links
to related earlier announcements but hide summaries, sector tags and model scores.

The protocol now requires independent double-labeling of the entire pilot and test
set and at least 25% of train/validation. The thesis and rubric remain drafts.
See `docs/labeling_guide.md`, `config/study_protocol.json` and `PROJECT_STATUS.md`.

Original source text, collection permissions, human labels, final split and the
three non-baseline model implementations remain outstanding. Do not report pilot
metadata or software test results as evidence of model performance.

### Version 0.1 — synthetic software foundation

Version 0.1 implements the Week 1–2 foundation:

- a documented announcement schema;
- ingestion from JSONL or CSV;
- normalization of company names, funding stages, dates, and amounts;
- conservative duplicate grouping;
- a configurable keyword-and-rule baseline;
- classification and ranking evaluation utilities;
- a synthetic demonstration dataset;
- an academic labeling guide and milestone plan.

The sample records are synthetic and use `example.invalid` URLs. They exist only to verify the workflow. No employer-confidential data or investment criteria are included.

## Original research plan

1. Freeze the generalized investment thesis and approved source list.
2. Collect 500–1,000 public announcements while retaining provenance.
3. Label about 300 companies using the documented rubric.
4. Evaluate the keyword baseline.
5. Add TF-IDF plus logistic regression.
6. Add embedding similarity and LLM-assisted classification.
7. Compare classification, ranking, factuality, runtime, cost, and review time.
8. Build the final dashboard or digest and complete the report.

## Reproducibility and ethics

Raw and processed records remain separate. Missing values are preserved, conflicting fields must be flagged, and duplicate articles remain in the same experimental partition. The project uses public or synthetic data only and is a decision-support prototype, not an autonomous investment system.

</details>
