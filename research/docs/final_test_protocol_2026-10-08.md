# Fresh-company test protocol — October 8, 2026

Status: study rules frozen before fresh-company selection; final test has not started.
The machine-readable companion is `research/config/final_test_2026-10-08.json`.
This is an internal prospective protocol, not a registered study or completed test.

## Research question and labels

Can the frozen methods identify and rank companies relevant to life/health insurance better than the frozen keyword baseline?

Use the existing life-health-0.3 thesis and the exact rubric stored in the companion configuration. High requires explicit support for a core life/health insurer, health-plan or distribution workflow. Medium requires a supported adjacent benefits, disability or return-to-work capability with a plausible insurance application. Low includes clear unrelated business and general clinical products/care without supported insurance use. Unknown means insufficient evidence; never convert it to Low. Numerant remains Medium in development data.

One human reviewer supplies the reference labels. Do not claim inter-rater agreement. Relevance and financing eligibility are separate. Record stage, event date, source, amount type and eligibility as separate fields; SEC stage remains unknown absent supporting evidence, and securities sold are not a confirmed venture round or proof of an open raise.

## Frozen methods and remaining artifact gate

- Keywords: use the unchanged baseline and thesis referenced by SHA-256 in the configuration.
- TF-IDF/logistic regression: use the existing portable full-development fit in `outputs/local_minilm_2026-10-06/model.json`. It was selected using development-only inner validation: word unigrams, C=10, balanced classes. Do not select another model using test performance.
- MiniLM/logistic regression: keep the exact frozen local encoder file hashes from the verified MiniLM run, normalize its 384-dimensional vectors, and use the existing development-only training procedure. Select C from [0.1, 1, 10] using three stratified group folds with seed 20261106, macro F1, candidate-order tie breaking; refit on all 95 known development labels, balanced classes, max_iter=3000, classifier seed 20261006. **This final classifier head has not yet been fitted/exported.** Save the head, selected C, runtime and hashes before selecting the test sample. No encoder fine-tuning.
- Qwen: use the recorded local `qwen3:1.7b` digest, Ollama 0.40.1, temperature 0, seed 20261008, context 4096, output budget 512, thinking off, exact prompt and response schema. Request content may contain only the frozen thesis and source text. No examples drawn from human labels, prompt tuning, paid API calls or retries chosen by answer quality. Preserve every raw answer. If runtime/model identity cannot be reproduced, declare a new protocol version before collecting test labels.

The current scripts target the development dataset. Before selecting the sample, implement and verify a separate fresh-test input/evaluation adapter against the frozen rules, then record its code and artifact hashes in a readiness manifest. Do not repurpose development rows as test rows. The readiness gate is incomplete until the MiniLM head and that adapter are saved; this document does not claim otherwise.

## Sampling and leakage controls

Target 50 distinct previously unreviewed companies: 25 with SEC Form D evidence and 25 news-only. A company with both sources belongs to the SEC-containing stratum. Use a dated, immutable collector snapshot and a 90-calendar-day inclusive window ending on its UTC snapshot date. For SEC use filing date; for news use announcement publication date. This measures recent public financing signals, not necessarily dates of closed rounds. Retain the source URLs and exact date interpretation.

The sampling frame is the collector's company-level financing candidates in that window, without filtering on model predictions, known human relevance, or confirmed stage. Exclude obvious non-company records such as pooled investment funds, document the reason for every exclusion, and retain uncertain company eligibility as a flag. The collector's discovery bias and equal-source sampling limit generalization.

Before sampling, resolve duplicate companies and check normalized legal names, aliases, official domains, LinkedIn company paths, SEC CIKs and shared source URLs against **all** records in `outputs/final_test_boundary_2026-10-06/registry.json`, plus any companies reviewed since that registry. Historical rows are not necessarily unique companies. Exclude unresolved possible overlaps conservatively. Record a manual identity decision and source for each selected company.

Sort eligible stable company IDs within each stratum by SHA-256 of `20261008|<company_id>` and take the first 25. Do not choose rows by apparent relevance or model scores. If a stratum is short, report the shortfall; do not silently fill it from the other stratum. Save the full sampling frame, exclusions, reserve order, selected IDs and snapshot hashes. Resolve identity/exclusion replacements from the next reserve candidate before any labels or predictions; afterward retain missing evidence as Unknown and report any unavoidable exclusions without outcome-based replacements.

For selected companies, use the same feature types as development: frozen headline, SEC industry when available, and a sourced website/LinkedIn company description. Record URL, retrieval date, exact text and whether the description is an excerpt or paraphrase. Leave unavailable descriptions missing. Complete and freeze these fields before review or scoring. No human rationales, funding eligibility judgments or identity notes become model features.

## Blind review and one-time evaluation

Give the reviewer the frozen evidence and source links with blank Low/Medium/High/Unknown labels and separate funding fields. Hide model predictions, scores and recommendations. The model requests contain no labels or reviewer notes. Freeze the reviewed labels with a timestamp and hash before revealing results. No accuracy-driven edits; any later factual correction is a versioned sensitivity analysis and the first result remains preserved.

Primary endpoint: **three-class macro F1 for relevance labels**, retaining all known human labels and counting model abstentions/invalid label outputs as class-recall misses and exact-accuracy errors. For Qwen, parse its unchanged raw label independently of the quote check. Still require the correct model, completed response, correct schema and a valid label/score; do not recover truncated or malformed answers. Exclude human Unknown from primary metrics and show its count.

This separation is declared prospectively for the fresh test after observing development quote failures. The October 8 development labels-only analysis remains post-hoc; it does not replace that run's original evidence-checked scores.

Secondary endpoints: per-class precision/recall/F1, exact accuracy, broad Medium-or-High precision/recall/F1, full confusion matrix including abstentions, and label coverage. Separately report exact source quotation, the 20-word limit, evidence-check coverage, and the original operational metrics where evidence failures become abstentions. Quote compliance is not semantic support or factual correctness; do not claim an entailment audit unless one is actually performed.

Ranking: one full test pool, @10 and @20, relevance gains Low=0/Medium=1/High=3, equal-score ties averaged. Classifier score is expected relevance gain, keywords use the unchanged baseline score, Qwen uses its raw relevance score; abstentions sort last. Show labels-only and evidence-checked Qwen ranking separately. Primary ranking excludes human Unknown; additionally report all-company Precision@K bounds treating Unknown as nonrelevant/relevant. Do not call these scores calibrated investment probabilities.

Report source-stratum and description-availability results alongside the combined equal-stratum sample. Recall concerns only relevant companies in this test pool, not all companies in the market. Report metric numerators/denominators, missing classes and uncertainty. Use 2,000 paired company-level bootstrap resamples (seed 20261008) for 95% percentile intervals on macro-F1 differences; report small-sample instability. If a class is absent from the original test pool, report the limitation and avoid a decisive three-class superiority claim. Report every frozen method, not only the winner. No multiple-comparison significance claims.

## Stop conditions and next milestone

Do not tune, select thresholds, change prompts, or train on final-test labels after unblinding. Any subsequent iteration belongs to a new development cycle and requires another untouched test. Keep original results even if the LLM or classifier underperforms.

Next milestone: complete the pre-sampling artifact gate, collect and freeze the frame, then prepare the blind 50-company review packet. No fresh-company packet, labels, final-test scores, website ranking change or deployment is produced by this protocol commit.
