# Life and health insurance ranking study

Scope confirmed by David on September 27, 2026: recently raised, pre-seed through
Series B, life and health insurance. The initial configurable definition of recent
is 90 calendar days, inclusive of the as-of date. Geography is global. Publication
recency is not a verified financing close date. This is a relevance study, not an
investment-return prediction model.

## What is implemented

- Separate `config/life_health_thesis.json`; the prior generalized thesis and pilot
  remain reproducible. The study protocol now points to the focused thesis.
- Date/stage/transaction gates before relevance ranking. Unknown stages go to
  review; SEC notices do not establish an early-stage equity round.
- Headline discovery audit with explicit keyword contributions. It is not a
  validated ML ranking and does not infer a business model from a company name.
- A real TF-IDF / logistic-regression training pipeline. Vocabulary and IDF are fit
  on training text only; C is selected on validation macro F1. Predictions include
  contributing terms and expected ordinal relevance gain.
- A local Sentence Transformer adapter with cosine similarity to the thesis.
  Relevance thresholds are selected on validation labels. No hidden model downloads.
- A label-blind LLM request exporter and prediction importer. Imported outputs must
  match the source-text hash, thesis version and prompt hash, and quote exact source
  evidence. This is an adapter, not a completed LLM experiment; no API call is made.
- Equal held-out record coverage across evaluated methods, classification metrics,
  Precision/Recall/NDCG at 10 and 20, runtime and provenance. Factual accuracy, cost
  and human review time remain separate measurements. No score predicts investment
  returns; cosine scores and ordinal gain are not calibrated probabilities.

## Active source integration

The active discovery pool now includes recent SEC Form D/D/A records alongside this
news snapshot. See [the combined-source guide](combined_sources.md) and
`data/life_health/combined_2026-09-27.json`. The counts below describe the preserved
news component; they are not the complete active source pool. SEC candidates can
enter review without a news match. No discovered SEC stage is assumed to be early-stage.

## Expanded snapshot — September 27, 2026

`data/life_health/expanded_2026-09-27.json` contains **2,488 distinct discovery
URLs**, retaining all 199 records from the original snapshot. Collection used 72
queries across 11 insurance capability/market topics and a separate early-stage
control query, each divided into six disjoint 15-day publication windows. The
scope remains June 30–September 27, 2026, inclusive. Explicit date filters reject
out-of-window articles. Collection succeeded for all 72 queries; eight returned
at least 100 items and may be capped. Raw responses contributed 3,670 items before
URL deduplication and earlier-snapshot merging. Counts are not a market census.

| Measure | Count | Meaning |
|---|---:|---|
| Distinct discovery URLs | 2,488 | Includes noise and repeated company coverage |
| Normalized headline groups | 2,453 | Removes 35 repeated-headline records; not semantic deduplication |
| Headlines with a financing signal | 898 | Heuristic screening, not verified rounds |
| Financing signals passing provisional date/stage gates | 616 | Includes broader relevance controls |
| Financing signals requiring stage review | 252 | Not automatically treated as early-stage |
| Financing signals excluded by gates | 30 | Such as later stages, IPOs or debt |
| Insurance-query financing signals | 366 | Query membership does not prove life/health fit |
| Additional blinded review candidates | 278 | 218 insurance-query candidates and 60 controls |
| Actual human labels / verified company-rounds | 0 / 0 | No real model performance is reported |

`outputs/life_health_expanded_2026-09-27/` contains six new review batches (five
of 50 and one of 28), with independent R1/R2 packets. Selection targets 300, with
20% controls. The focus pool has only 218 distinct provisional candidates after
screening and known pilot/name/headline/group exclusions, leaving a **22-candidate
shortfall**. Extra unrelated controls are not used to fill that gap. In the queue,
130 candidates pass provisional date/stage gates; 148 need stage verification.
21 company names remain unresolved. The reviewers must consolidate aliases,
syndication and actual company-rounds before any train/test split. The 278 queue
entries are not a guarantee of 278 eligible, independent labeled examples.

The existing 48-record focused calibration pilot and historical 2025 pilot are
unchanged. New sampling excludes their known IDs, URLs and extracted company names;
unresolved identities may still overlap and need review. Selection is deterministic,
includes unknown-stage focus candidates for resolution, and never uses predicted
relevance labels. The new packets include original headlines and provisional
related-coverage links, with no scores or sampling tags. Complete calibration before
final labeling; the research target remains 300 adjudicated company-rounds.

All counts and selection provenance are available in `collection_audit.json` and
`review_plan.json`. Company and round counts are explicitly provisional. Source
queries include P&C and general technology false positives that can serve as
adjacent/negative examples, not claimed life/health opportunities. Although the
geographic scope is global, discovery uses the English-language US Google News
edition and does not establish global or multilingual coverage.

Only headline metadata is retained. Original article text and human ground truth
remain outstanding. Discovery growth is not training-data growth. Neither the
planning target nor the raw sample size establishes statistical adequacy: assess
final class counts, independent company groups, source concentration and temporal
coverage before freezing evaluation. The existing model readiness report remains
blocked; no live website model is replaced.

### Reproduce the expanded collection and review queue

From the repository root:

```bash
PYTHONPATH=research/src python research/scripts/collect_expanded_discovery.py \
  --as-of 2026-09-27 \
  --seed-snapshot research/data/life_health/discovery_2026-09-27.json \
  --checkpoint /tmp/venture-discovery-checkpoints \
  --output research/data/life_health/my_new_snapshot.json

PYTHONPATH=research/src python research/scripts/prepare_expanded_review.py \
  --dataset research/data/life_health/my_new_snapshot.json \
  --output research/outputs/my_new_expanded_review --target 300 --batch-size 50
```

Use today's as-of date for ongoing collection. Rerunning an old date can retrieve
revised index results; the saved snapshot is the reproducible evidence. Outputs
refuse overwrite. Per-query checkpoints allow resumption; HTTP 403/429 stops
collection without repeated access attempts. Each source log retains query,
publication window, fetch time, response hash, item count and cap/failure status.
RSS links do not establish permission to retain full article text.

Download each batch's HTML forms for local review and export progress before closing.
Validate paired exports with `scripts/compare_focused_reviewers.py`, passing that
batch directory as `--blank-packets`. Keep independent exports and adjudicate after
measuring agreement. The original two-query snapshot and its commands below remain
available for historical reproduction.

## Labeling rubric to calibrate

Relevant capabilities include life/health underwriting, policy administration,
claims, insurance distribution, fraud, health-plan/payer operations, insurance-linked
benefits administration/navigation, disability and return to work. Generic AI,
hospital software, drug discovery, wellness and P&C-only insurance are not a direct
fit without evidence of a life/health insurance application. Adjacency alone does
not establish a direct insurer use case.

The HTML packets use five existing 0/1/2 dimensions: sector, strategic use case,
technology, customer and stage. High requires strategic=2, every other dimension at
least 1 and total >=7; low requires sector=strategic=0; otherwise medium. Unknown
facts mean insufficient evidence, not low. Verify financing date/stage and record
company-name/round corrections. Uncertain or undisclosed stages remain outside the
eligible ranking until resolved. Use evidence available at the announcement date.

Two people independently review the full pilot and test set, plus at least 25% of
train/validation. R1/R2 are packet identifiers, not actual reviewer identities.
Record who performed each review in the study log. Preserve separate exports and
measure agreement before adjudication. Resolve duplicate company-rounds, factual
corrections and disagreements before creating final labels. Never use AI output as
independent human ground truth.

## Reproduce discovery preparation

From `research/`, after installing the project with `python -m pip install -e .`:

```bash
PYTHONPATH=src python scripts/prepare_focused_study.py \
  --dataset data/life_health/discovery_2026-09-27.json \
  --as-of 2026-09-27 --output outputs/my_new_review
```

Outputs refuse overwrite. Open `reviewer_R1.html` and `reviewer_R2.html` on separate
reviewers' computers; read original sources and download JSON progress before
closing. The original 2025 packets retain their historical generalized rubric.
To collect another discovery snapshot, run `scripts/collect_focused_discovery.py`
with a new `--output` and today's `--as-of`. The live query is relative to collection
time; historical reconstruction uses the saved snapshot, not a new feed query.

```bash
PYTHONPATH=src python scripts/compare_focused_reviewers.py R1-export.json R2-export.json \
  --blank-packets outputs/life_health_2026-09-27 --output outputs/reviews/focused-001.json
```

This validates packet membership/source metadata and computes agreement without
fabricating missing reviews. Blank packets produce zero complete pairs and null
agreement. Retain the disagreement/adjudication queue.

## Prepare the final model corpus

Consolidate articles to one record per company-round and resolve company aliases.
Retain the existing record ID for the chosen article. Required record fields:

- `id`, verified `company_name`, canonical `round_id`, `source_url`, `published_date`,
  disclosed `stage`, `kind: "announcement"`, `funding_event_verified: true`.
- `source_text`, `source_text_sha256`, `text_origin: "original_source_text"`,
  `text_permission: "approved"`, `source_verified: true`.

Document source-specific retention permission; do not substitute assistant-written
summaries. Use text available as of publication, not later product/profile updates.
The manifest hashes the exact curated dataset, covers every record, assigns a
verified `company_group`, and has a timezone-aware `frozen_at`. Use train, validation,
test, pilot or excluded partitions. All company articles/rounds stay together;
review temporal coverage before freezing. The tool does not fabricate or silently
freeze a random split. Exclude both historical and focused calibration pilot groups
from final test. Correct provisional identities in the focused pilot registry.

The adjudicated labels file contains `dataset_sha256`, `thesis_version`, and records
with `id`, `status: "adjudicated"`, `label`, actual `reviewer_ids`, `adjudicator_id`,
`rationale`, an exact `evidence` excerpt, `source_text_sha256`, and timezone-aware
`reviewed_at`. The empty template is not training data. The implementation requires
at least five training examples per class and all three validation classes; these
are execution minimums, not a claim of statistical adequacy. The proposal's larger
corpus/review targets still apply.

```bash
PYTHONPATH=src python scripts/compare_models.py \
  --dataset data/life_health/curated.json --labels data/life_health/adjudicated.json \
  --manifest data/life_health/frozen_split.json --output outputs/comparison_001
```

For embeddings, install `python -m pip install -e '.[embeddings]'`, obtain and record
a versioned local Sentence Transformer checkpoint, then pass `--embeddings-model`.
For LLM comparison, run the generated `llm_requests.jsonl` with your chosen provider
outside this script. Preserve the exact prompt/provenance fields, dated model ID,
provider, run timestamp, runtime and cost. Import a JSON object with those run fields
and a `predictions` list using `--llm-predictions`. Each prediction contains its ID,
source hash, thesis version, prompt hash, label, score and exact evidence excerpt.
No provider, checkpoint or human labels are assumed to exist.

## Verification and references

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

Synthetic test fixtures check implementation only; their metrics are never exported
as research findings. Technical references:

- [scikit-learn pipelines and leakage control](https://scikit-learn.org/stable/modules/compose.html)
- [TF-IDF vectorizer](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html)
- [Logistic regression](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html)
- [Sentence Transformers similarity](https://sbert.net/docs/sentence_transformer/usage/semantic_textual_similarity.html)

Website ranking integration follows dataset review and held-out evaluation. Current
website searches retain their operational keyword behavior.
