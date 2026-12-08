# Venture Sourcing Lab

A Northeastern University Master of Data Science project on venture sourcing. The prototype gathers public funding announcements and SEC Form D filings. The research asks whether automated ranking helps an analyst find recently funded companies with a useful product or workflow for Unum, focusing on life and health insurance and employee benefits from pre-seed through Series B.

## Try the ranking models

[Start with the model walkthrough](walkthrough/README.md). Download the repository, score three example companies, then change a description and compare the rankings. The walkthrough includes an example results CSV, instructions for running MiniLM and Qwen locally, and links to the research evaluations.

## Project guide

| To explore | Start here |
| --- | --- |
| How the prototype collects and filters funding signals | [Funding feed](docs/FUNDING_FEED.md) |
| How companies are matched and reviewers assess fit | [Research guide](research/README.md) · [Company review protocol](research/docs/company_review_pilot.md) |
| How the ranking methods performed on the October sample | [October 11 evaluation of 50 companies](https://github.com/dsdadiomov7/venture-sourcing-lab/blob/d27e2ceaa81680a5cb448cba0bb03519a7e980be/research/outputs/final_review_results_2026-10-11/README.md) |
| How buyer and workflow evidence affected the November experiments | [November 18 experiment summary](https://github.com/dsdadiomov7/venture-sourcing-lab/blob/d27e2ceaa81680a5cb448cba0bb03519a7e980be/research/outputs/h14_workflow_experiment_summary_2026-11-18/README.md) |
| How the project began | [September milestone notes](research/PROJECT_STATUS.md) |

The dated evaluation links point to a fixed revision of the research branch so readers can inspect the evidence used for each comparison.

## Web application

Search stored public funding signals by theme or capability. The search page includes filters for stage, date, sector, round size and profile coverage. Results show funding dates and source information. A user can save search criteria, contact details and an optional thesis document as a sourcing brief.

The application uses D1 for structured records and object storage for uploads. Search uses keyword matching over stored business descriptions and sectors. The Python research pipeline evaluates alternative rankings offline. The historical 2025 pilot is available separately. The [company profile audit](research/data/enrichment/README.md) documents coverage of founders, investors and source links.

## Development

### Web application

From the repository root, use Node.js 22.13 or newer.

```bash
pnpm install
pnpm run db:generate
pnpm run build
node scripts/test-company-search.mjs
```

### Research pipeline

From the repository root, use Python 3.11 or newer.

```bash
cd research
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
python scripts/run_pipeline.py
python -m unittest discover -s tests
```

The default pipeline uses synthetic sample records to check the software. The [research guide](research/README.md) includes commands for rebuilding the historical pilot.

## Repository layout

| Directory | Contents |
| --- | --- |
| [app](app/) | Search interface and API routes |
| [components](components/) | Shared interface components |
| [db](db/) and [drizzle](drizzle/) | Database schema and migrations |
| [public](public/) | Brand assets |
| [research](research/) | Python pipeline, study protocols, datasets, evaluations and tests |

## Data and scope

The research uses public or synthetic records. Confidential employer information, proprietary deal records and nonpublic investment decisions fall outside the study. Upload only materials you are authorized to share. An analyst makes the final decision about which opportunities to explore.
