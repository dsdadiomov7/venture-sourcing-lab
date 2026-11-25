# Venture sourcing research

See the [October ranking results](https://github.com/dsdadiomov7/venture-sourcing-lab/blob/d27e2ceaa81680a5cb448cba0bb03519a7e980be/research/outputs/final_review_results_2026-10-11/README.md) and the [November buyer and workflow experiments](https://github.com/dsdadiomov7/venture-sourcing-lab/blob/d27e2ceaa81680a5cb448cba0bb03519a7e980be/research/outputs/h14_workflow_experiment_summary_2026-11-18/README.md) for the evaluated studies. The notes below describe the September pilot and earlier implementation milestones.

## September 2026 pilot for early-stage life and health insurance

## Error analysis and one focused revision — October 9, 2026

The [description-first experiment](outputs/description_first_2026-10-09/README.md) is complete, with a visual report, all source-linked disagreements and reproducible code. Original TF-IDF predictions reproduced before testing the one input-policy change; labels and company-grouped nested folds are unchanged.

Three-class macro F1 increased **46.5% → 49.9%**, and Medium correct increased **2/22 → 4/22**. However, broad recall fell **61.9% → 50.0%**, broad F1 **66.7% → 56.8%**, and mean Precision@10 **73.3% → 66.7%**. Exact accuracy stayed 60.0%: 10 errors fixed, 10 introduced. This is a classification-versus-sourcing tradeoff, not an overall improvement or final-test winner. Preserve both experiments and retain the original operational reference; live search is unchanged.

Four artifact/feature checks passed. The revision used existing development data and no paid API or Mac run. No fresh companies were selected. Final protocol revision, classifier/scoring artifact gates and blind fresh-company evaluation remain ahead.

## Direct thesis-similarity comparison — verified October 9, 2026

The local Mac run is complete. Start with the [verified results and interpretation](outputs/thesis_similarity_2026-10-09/README.md) and the offline visual report `outputs/thesis_similarity_2026-10-09/report.html`. All 100 cosine scores and every ranking metric were recomputed against the saved vectors and frozen evaluation pools. There are 95 known labels and five Unknowns; this remains exploratory development evidence.

Mean Precision@10: direct similarity **66.7%**, keywords **52.9%**, TF-IDF and MiniLM classifiers **73.3%** each. Direct similarity NDCG@10 was **0.635**, nearly identical to MiniLM + classifier (**0.633**); this small difference is not a superiority claim. At K=20 the trained embedding classifier had higher NDCG. Similarity has no class thresholds, so classification F1 is not applicable. Existing model results are preserved.

The [Mac guide](docs/thesis_similarity_mac.md) describes reproducing inference. The [offline verifier](scripts/verify_thesis_similarity.py) checks the archived results without model weights. No live-site ranking or final-test result is claimed. Before including similarity in the final test, freeze a prospective protocol revision; the October 8 protocol remains intact.

## Verified local Qwen comparison — October 8, 2026

The user's Mac completed the local Qwen run. Start with the [raw-answer audit and diagnostic](outputs/local_qwen_diagnostic_2026-10-08/README.md), the unchanged [original evaluation](outputs/local_qwen_2026-10-08/report.md), and the [fresh-company test protocol](docs/final_test_protocol_2026-10-08.md).

All 100 raw answers were verified and the original evaluation reproduced. Evidence-checked Qwen broad precision/recall/F1 are 78.3%/42.9%/55.4%. A separately marked post-hoc labels-only diagnostic gives 80.0%/57.1%/66.7%; three-class macro F1 is 44.2%, versus 46.5% for the TF-IDF selection procedure. Qwen correctly classified none of the 22 Medium labels. All 16 evidence failures are documented; original answers and scores are preserved.

The fresh-test rules separate classification from evidence compliance and retain a single blinded human reviewer. No fresh companies have been selected. Before sampling, the frozen MiniLM training procedure still needs its final classifier artifact, and a separate fresh-test adapter must be saved and verified. The target is 50 unseen companies (25 SEC-containing, 25 news-only), subject to available records and identity checks. No final-test performance or deployment is claimed.

The [Mac guide](docs/local_llm_mac.md) remains available for reproducing the local inference workflow. To reproduce the offline audit:

```bash
python research/scripts/audit_local_llm.py --output research/outputs/local-llm-audit-recheck
```

## October 6, 2026: combined development comparison

Start with the [verified local MiniLM comparison](outputs/local_minilm_2026-10-06/README.md). The [original development comparison](outputs/development_2026-10-06/report.md) and [experiment handoff](docs/development_handoff_2026-10-06.md) remain available.

The local embeddings run completed on the user's Mac. MiniLM + logistic regression reached 61.4% broad precision, 64.3% recall and 41.7% three-class macro F1, versus 72.2%, 61.9% and 46.5% for the existing TF-IDF model-selection procedure. Both averaged 73.3% Precision@10 across the three separate folds; MiniLM had higher mean graded NDCG@10 (0.633 versus 0.586). These are development tradeoffs, not a final-test winner or a significance result. Uploaded files, full checks and reproduction gaps are documented in the linked local-run summary.

- One reviewer has reviewed 100 company rows across R1 and R2. There are 95 known relevance labels and five unknowns; Numerant is Medium.
- R1 and R2 are now development data. The original [R2 evaluation](outputs/r2_holdout_2026-10-06/report.md) and [Numerant correction](outputs/r2_numerant_correction_2026-10-06/report.md) remain preserved.
- The nested model-selection procedure reached 72.2% broad precision, 61.9% broad recall and 46.5% three-class macro F1 on outer development folds. On the same sample, frozen keywords reached 85.7%, 14.3% and 29.2%, respectively. These are exploratory development results, not a new final test.
- Word-only, word-plus-character, frozen MiniLM embedding classifiers and local Qwen have run. The October 8 Qwen results and limitations are linked above. No paid inference API was used in these local workflows.
- The [final-test exclusion registry](outputs/final_test_boundary_2026-10-06/registry.json) includes both reviewed batches and historical pilots. No fresh final-test sample has been selected. Check aliases and SEC issuers before freezing one.
- Six focused checks pass, including exact metric recomputation and fold/label-leakage safeguards. The trained model is a research candidate; live search has not changed.

Reproduce from the repository root with Python 3.12.14:

```bash
python -m pip install -r research/requirements-development.txt
python research/scripts/compare_development.py --output research/outputs/development-rerun
python -m unittest discover -s research/tests -p test_development.py
```

The user chose a single-reviewer study. Earlier two-reviewer and full-original-text guidance below describes the historical protocol, not the current headline/industry/company-description experiment. Financing eligibility remains separate from relevance; SEC amounts sold do not prove round size or an open raise.

## Archived September 27 status

The following is retained for provenance. Statements about pending labels/model evaluation and reviewer requirements reflect that earlier stage.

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
