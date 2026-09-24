# Project Status — Initial Build

## Completed

- Converted the approved proposal into a reproducible project structure.
- Defined the canonical announcement schema and audit fields.
- Drafted a generalized, non-confidential investment thesis.
- Implemented JSONL/CSV ingestion, normalization, duplicate grouping, baseline scoring, and evaluation.
- Created the labeling guide, source register, data dictionary, methodology, and milestone tracker.
- Added a 10-record synthetic dataset that includes one duplicate announcement.
- Verified the end-to-end pipeline and automated tests.

## Important interpretation note

The synthetic sample is designed to test behavior, so its model metrics are not research results and must not be reported as evidence of performance. Formal results begin only after the thesis, sources, labels, and test partition are frozen.

## Next milestone

The next build should complete source selection and create the first real, provenance-preserving collection batch of approximately 50 announcements. That batch will expose schema gaps before scaling collection to 500–1,000 announcements.

## Decisions needed from David

1. Approve or edit the generalized thesis in `config/investment_thesis.json`.
2. Decide whether geography should affect relevance or remain a dashboard filter.
3. Choose dashboard, digest, or both for the final prototype.
4. Confirm candidate sources and their permitted collection methods.
5. Identify a possible second reviewer for 15–20% of the labeled sample.
