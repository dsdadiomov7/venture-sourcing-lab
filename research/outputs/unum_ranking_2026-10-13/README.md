# Unum ranking prototype 0.4.1

This development version separates public capability evidence from the reviewer's Unum judgment. It is not deployed, newly trained or newly validated for generalization.

## What changed

The new ranker accepts only sourced company descriptions for capability screening. Financing headlines, previous relevance labels, reviewer notes and analyst use-case questions are excluded. Missing descriptions remain visible as an enrichment group and do not receive a learned score.

Five ordered evidence groups distinguish direct workflow evidence, potential transfer, adjacent markets, no supported match and insufficient evidence. The matching rules use no company names or company-specific overrides. Explanations retain matched terms, offsets and snippets from the supplied description. Those descriptions may be excerpts or analyst paraphrases; they are not independent product verification.

Within each evidence group, the existing description-first TF-IDF logistic-regression model supplies an expected relevance-gain signal from 0 to 3. It retains its prior training and scope. The signal is not calibrated confidence, a new Unum-fit probability or an estimate of investment quality. Its original description-plus-industry input policy applies to scored records; rows without sourced descriptions abstain instead of falling back to headlines. No model weights were refitted.

Human High/Medium/Low/Unknown judgments are attached only after public ranking, without changing public scores or ranks. A separate review-board view groups those manual decisions. The reviewer's notes remain verbatim. Internal vendor overlap, business demand and past diligence stay unknown for unreviewed companies, and no separate component labels are invented from the notes.

## Development demonstration

100 previously reviewed development companies are retained. Fifteen descriptions are refreshed from the v0.4 calibration packet, and all 15 current reviewer judgments are attached: 5 High, 4 Medium, 6 Low. The other 85 are explicitly not reviewed under v0.4; old ratings are not silently reused as current ground truth.

The public evidence groups contain 9 direct, 5 potential, 11 adjacent, 57 no-supported-match and 18 insufficient-evidence records. These are screening outputs, not measured relevance prevalence or accuracy. Fisent and Healia illustrate why the two views matter: their public capabilities match, but their human strategic labels remain Low. Artificial Labs is adjacent in the screening view and Medium in the human view. No disagreements were automatically “corrected.”

The legacy model was fitted on 95 of the displayed companies. This is a training-set demonstration with changed evidence for 15 rows, not an out-of-sample comparison. Do not calculate or report fresh-test precision/recall from this preview, or use the human decision board as automated ranking performance.

## Files and reproduction

- `report.html`: self-contained interactive preview with evidence filters, company search and separate public/reviewer views. It includes private reviewer context; do not publish it as a public report.
- `ranking.json`: complete outputs, explanations and separate review fields.
- `manifest.json`: exact input/code/model and generated-output hashes.
- Configuration: `research/config/unum_ranking_v0_4_1.json`.
- Implementation: `research/src/venture_sourcing/unum_ranking.py` and `research/scripts/run_unum_ranking.py`.

From the repository root, use the existing Python development environment:

```bash
python -m unittest discover -s research/tests -p test_unum_ranking.py
python research/scripts/run_unum_ranking.py --output research/outputs/unum-ranking-reproduction
```

The output directory must be new. No model downloads, paid APIs, network calls or collector refresh are required. The run uses the repository's existing numerical Python dependencies.

## Verification and limitations

Six unit checks passed: reviewer/headline isolation, abstention on missing descriptions, market boundaries, preservation of manual Low judgments, traceable evidence offsets, and rejection of duplicate identities/invalid scores. The original frozen-study manifests remain unchanged. Preview interaction logic was checked with a Node DOM stub (100 rows, High filter, search, review grouping, and 18-row enrichment filter). A rendered browser check could not run because this environment has no Chromium executable; visual layout is not browser-verified.

The new evidence tier is an analyst-authored lexical rule layer. It can miss synonyms, overmatch terms and mishandle complex negation or multi-product context. Its conservative local negation guard is not semantic entailment. The legacy classifier was trained under the older scope. The 15-company calibration set was purposively selected, assisted with analyst questions, previously reviewed, and labeled by one reviewer. These limitations prevent claims of improved model performance.

Before live adoption: freeze the next comparison protocol and thresholds, assemble a new reviewed sample with entity overlap exclusions, and compare automated methods using precision, recall, F1, Precision@K and NDCG. Report missing-evidence coverage and private-context disagreements separately. Keep manual decisions out of model-only metrics. Financing stage/date/event checks remain separate; SEC amounts sold do not prove a venture round size or open raise.
