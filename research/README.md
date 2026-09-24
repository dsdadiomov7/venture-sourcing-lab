# Automated Venture Deal Sourcing and Ranking System

This repository is the working implementation for David Dadiomov's Northeastern University asynchronous Master of Data Science project course.

## Research question

Can an NLP- and machine-learning-based system identify and rank strategically relevant venture opportunities more accurately than traditional keyword-based deal-flow monitoring?

## Current milestone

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

## Research sequence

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
