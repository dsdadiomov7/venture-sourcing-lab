# Venture Sourcing Lab

Venture Sourcing Lab is a thesis-led deal-sourcing and ranking platform developed as a Northeastern University Master of Data Science project. The repository combines a public-facing web intake with the reproducible research engine used to compare keyword rules, traditional machine learning, semantic embeddings, and LLM-assisted classification.

## Current product

The web application lets a user:

- provide their name, organization, and role;
- describe an investment thesis or upload a PDF, DOCX, TXT, CSV, or Markdown file;
- select sectors, funding stages, and geography;
- add required keywords, exclusions, and round-size preferences;
- choose a ranked shortlist of 5–100 companies;
- save the sourcing brief and uploaded file for later processing.

The intake has durable storage. `/companies` now provides three initial sourced
company profiles with founder biographies, named investors, official firm links,
funding context and source dates. These are research profiles, not personalized
ranked results. Automated company matching and results delivery remain the next
integration. See `research/data/enrichment/README.md` for coverage and the data audit.

## Repository structure

```text
app/           Web interface and request API
components/    Reusable interface components
db/            Durable request schema
drizzle/       Generated database migrations
public/        Brand assets
research/      Python data pipeline, methodology, sample data, and tests
```

## Web development

Requires Node.js 22.13 or newer.

```bash
pnpm install
pnpm run db:generate
pnpm run build
```

The hosted application uses a D1-compatible database for structured sourcing requests and object storage for uploaded thesis files. Local runtime resources are configured by the Sites development workflow.

## Research engine

Requires Python 3.11 or newer.

```bash
cd research
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
python scripts/run_pipeline.py
python -m unittest discover -s tests
```

The original 10-record dataset is synthetic and exists only to verify software.
Milestone 0.2 adds 50 real-source announcement metadata records, reproducible EDA
and two independent reviewer packets covering 48 company-rounds. Original article
texts and human labels are not yet collected. Neither dataset establishes model
performance, and assistant summaries are excluded from the model corpus.

Milestone 0.3 adds SEC Form D bulk ingestion and a source-linked review queue from
all four 2025 quarters. The 24 candidate filings are not confirmed entity/round
matches. See `research/data/sec/README.md` for reproducibility and limitations.
This research extension is not yet connected to live website results.

```bash
PYTHONPATH=src python scripts/build_pilot.py
```

Open `research/outputs/pilot/pilot_report.html` and read
`research/PROJECT_STATUS.md` for research scope, limitations and remaining work.

## Research question

Can an NLP- and machine-learning-based system identify and rank strategically relevant venture opportunities more accurately than traditional keyword-based deal-flow monitoring?

## Privacy and scope

The research workflow uses public or synthetic data and excludes confidential employer information, proprietary deal records, and nonpublic investment decisions. Users should upload only material they are authorized to share. The system supports human sourcing and prioritization; it does not make autonomous investment decisions.
