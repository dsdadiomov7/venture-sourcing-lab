# Venture sourcing research

[Project overview](../README.md) · [Run the models](../walkthrough/README.md) · [Company review protocol](docs/company_review_pilot.md)

## Evaluations

| Study | Question | Where to look |
| --- | --- | --- |
| October broad search | Which model puts the most relevant companies in the first ten? | [Seven ranking methods on 48 graded companies](https://github.com/dsdadiomov7/venture-sourcing-lab/blob/d27e2ceaa81680a5cb448cba0bb03519a7e980be/research/outputs/final_review_results_2026-10-11/README.md) |
| November workflow model | How many useful leads survive a classification cutoff? | [Ranks and predictions on 21 operating companies](https://github.com/dsdadiomov7/venture-sourcing-lab/blob/d27e2ceaa81680a5cb448cba0bb03519a7e980be/research/outputs/h14_evaluation_2026-11-16/README.md) |
| November model experiments | How do buyer information and workflow descriptions affect ranking? | [Experiment summary and comparison results](https://github.com/dsdadiomov7/venture-sourcing-lab/blob/d27e2ceaa81680a5cb448cba0bb03519a7e980be/research/outputs/h14_workflow_experiment_summary_2026-11-18/README.md) |

One reviewer supplied the grades. Read each evaluation with its own sample, scoring rule and definition of relevance. The original records for these comparisons are linked at fixed Git revisions.

## Quick start

Requires Python 3.11 or newer.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
python scripts/run_pipeline.py
python -m unittest discover -s tests
```

The pipeline reads `data/raw/sample_announcements.jsonl` and writes:

- `data/processed/canonical_announcements.csv`
- `outputs/ranked_opportunities.csv`
- `outputs/run_summary.json`

Any metrics produced from the included synthetic records are smoke-test results only, not academic findings.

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
