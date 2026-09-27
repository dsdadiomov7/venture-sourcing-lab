# Venture Sourcing Lab

Venture Sourcing Lab is a thesis-led deal-sourcing and ranking platform developed as a Northeastern University Master of Data Science project. The repository combines a public-facing web intake with the reproducible research engine used to compare keyword rules, traditional machine learning, semantic embeddings, and LLM-assisted classification.

## Product direction

The primary task is finding companies with recent funding announcements and emerging
businesses. The main search is for themes, problem areas, and capabilities, not
specific company or person names. Match it against business descriptions and sectors.
Keep theme search and advanced filters together on one page, with all
filters visible; do not use a dropdown, collapsible panel, or separate advanced-search
page. The opening page must not list companies before a search is submitted. Keep
the investment-thesis text box and document upload directly on this main page. Put funding dates and source coverage first. A recently announced round does not
establish an active raise, and an early funding stage does not establish founding date.
The stored current feed is separate from the optional 2025 historical pilot.

## Current product

The web application lets a user:

- discover companies across stored public funding signals by theme or capability, using business descriptions and sectors;
- use always-visible filters for sectors, stages, USD round size, announcement dates, founders, investors, exclusions, and profile coverage;
- choose last-7/30/90-day date presets or a Seed / Series A stage preset;
- sort by announcement date or company name and select a result limit;
- provide their name, organization, and role;
- describe an investment thesis or upload a PDF, DOCX, TXT, CSV, or Markdown file;
- select sectors, funding stages, and geography;
- add required keywords, exclusions, and round-size preferences;
- request a shortlist of 5–100 companies;
- save the sourcing brief and uploaded file for later processing.

The intake has durable storage. `/companies` now provides three initial sourced
company profiles with founder biographies, named investors, official firm links,
funding context and source dates. These are research profiles, not personalized
ranked results. Theme search uses deterministic keyword matching over business descriptions
and sectors in the
public feeds stored in the hosted database. New SEC Form D notices and funding
announcement candidates are labeled separately, with source health and collection
times visible in the search form. Historical 2025 pilot records require opt-in.
Round-size filters exclude SEC cumulative amounts sold and unknown currencies.
This operational feed is separate from the historical model evaluation.
Personalized thesis ranking and results delivery remain future integrations.
The main-page thesis upload and text are carried into the Save sourcing brief dialog
alongside the search criteria. Files are uploaded only when that request is submitted.
Automatic document parsing and thesis matching are not connected yet. See `research/data/enrichment/README.md`
for coverage and the data audit. Run `node scripts/test-company-search.mjs` for search checks.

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
The historical SEC research queue remains separate from the new operational feed.

```bash
PYTHONPATH=src python scripts/build_pilot.py
```

Open `research/outputs/pilot/pilot_report.html` and read
`research/PROJECT_STATUS.md` for research scope, limitations and remaining work.

## Research question

Can an NLP- and machine-learning-based system identify and rank strategically relevant venture opportunities more accurately than traditional keyword-based deal-flow monitoring?

## Privacy and scope

The research workflow uses public or synthetic data and excludes confidential employer information, proprietary deal records, and nonpublic investment decisions. Users should upload only material they are authorized to share. The system supports human sourcing and prioritization; it does not make autonomous investment decisions.
