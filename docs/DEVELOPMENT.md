# Development guide

[Project overview](../README.md) · [Model walkthrough](../walkthrough/README.md)

## Which version am I running?

The web app here preserves the November TF-IDF classifier. Its score runs from 0 to 3. The [hosted shortlist](https://venture-sourcing-lab.dsdadio.chatgpt.site/) shows TF-IDF alongside two Qwen views. The default uses the original 0 to 1 score and breaks ties with an assessment out of 100. The other view reverses that order.

Use the [Python walkthrough](../walkthrough/README.md) for the four methods. The optional [two-pass Qwen example](../walkthrough/README.md#compare-both-qwen-rankings) computes both orders on a local CSV. The hosted Sunday schedule runs separately.

After installing the walkthrough requirements, run these checks from the repository root. The tests use controlled responses and do not need a running model.

```bash
python3 -m unittest discover -s walkthrough -p 'test_qwen_points.py'
```

## Web application

Search stored public funding signals by theme or capability. The search page includes filters for stage, date, sector, round size and profile coverage. Results show funding dates and source information. A user can save search criteria, contact details and an optional thesis document as a sourcing brief.

The application uses D1 for structured records and object storage for uploads. Search uses keyword matching over stored business descriptions and sectors. The Python research pipeline evaluates alternative rankings offline. The historical 2025 pilot is available separately. The [company profile audit](../research/data/enrichment/README.md) documents coverage of founders, investors and source links.

## Build the web application

From the repository root, use Node.js 22.13 or newer.

```bash
pnpm install
pnpm run build
node scripts/test-company-search.mjs
node scripts/test-weekly-shortlist.mjs
```

## Run the research pipeline

From the repository root, use Python 3.11 or newer.

```bash
cd research
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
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
