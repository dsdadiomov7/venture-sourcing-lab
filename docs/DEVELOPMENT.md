# Development guide

[Project overview](../README.md) · [Model walkthrough](../walkthrough/README.md)

## Web application

Search stored public funding signals by theme or capability. The search page includes filters for stage, date, sector, round size and profile coverage. Results show funding dates and source information. A user can save search criteria, contact details and an optional thesis document as a sourcing brief.

The application uses D1 for structured records and object storage for uploads. Search uses keyword matching over stored business descriptions and sectors. The Python research pipeline evaluates alternative rankings offline. The historical 2025 pilot is available separately. The [company profile audit](../research/data/enrichment/README.md) documents coverage of founders, investors and source links.

## Build the web application

From the repository root, use Node.js 22.13 or newer.

```bash
pnpm install
pnpm run db:generate
pnpm run build
node scripts/test-company-search.mjs
```

## Run the research pipeline

From the repository root, use Python 3.11 or newer.

```bash
cd research
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
python scripts/run_pipeline.py
python -m unittest discover -s tests
```

The default pipeline uses synthetic sample records to check the software. The [research guide](../research/README.md) includes commands for rebuilding the historical pilot.

## Repository layout

| Directory | Contents |
| --- | --- |
| [app](../app/) | Search interface and API routes |
| [components](../components/) | Shared interface components |
| [db](../db/) and [drizzle](../drizzle/) | Database schema and migrations |
| [public](../public/) | Brand assets |
| [research](../research/) | Python pipeline, study protocols, datasets, evaluations and tests |
| [walkthrough](../walkthrough/) | Runnable model examples, trained weights and expected scores |
