# Frozen final-test setup — October 9, 2026

The model artifacts and scoring/evaluation code were completed before selection of new companies. This is a prospective internal protocol revision, not external preregistration. The October 8 v1 protocol remains unchanged for history. No final-test performance is reported here.

The primary metric remains three-class macro F1 on known human labels, with Qwen label validity separated from its exact-quote/20-word evidence gate. Rankings are evaluated at K=10 and K=20 with gains Low/Medium/High=0/1/3 and ties averaged. Direct similarity has ranking metrics only. The original keyword, TF-IDF, trained MiniLM and Qwen methods are retained; direct similarity and the description-first revision are added as documented comparisons. The latter does not replace the original operational reference.

## Artifact readiness

- Final MiniLM logistic-regression head fitted on the 95 known development labels, using three grouped validation folds, seed 20261106, C in [0.1,1,10], balanced classes and macro F1. Selected C=10. Exported coefficients reproduce the fitted classifier within 1e-12. The inner score is a development selection statistic, not test performance.
- Training uses the verified October 9 vectors from the same saved encoder file hashes; the encoder is not fine-tuned. The current recorded Mac package versions, CPU, batch size 8 and maximum sequence length 256 are frozen for subsequent encoding. Source text may be truncated by that fixed encoder limit; no outcome-based text edits are allowed.
- Original TF-IDF and description-first full-development artifacts are retained unchanged. Features are limited to headline, SEC industry and frozen sourced description. Relevance labels, reviewer notes and funding judgments cannot enter inference.
- Four synthetic checks passed: label/prior-company rejection, duplicate/feature injection rejection, labels-only versus evidence-failure behavior, and end-to-end archive arithmetic/unknown handling/tamper rejection. They are software checks, not research performance. The evaluator recomputes matrix scores and raw-response parsing before reading labels. Local inference itself still runs on the user's Mac; it has not been independently repeated here.
- `readiness.json` pins all model, source-code and configuration dependencies. `protocol.json` records the complete v2 rules; `minilm-head.json` records the final classifier and development training IDs.

## Packet preparation rules

Use a dated, complete (not truncated) snapshot of the collector's visible company results. This source already selects the latest non-amendment event per companyKey. Keep the source record and status snapshot; report pending filings and failed sources. This frame represents collected public financing candidates, not complete market coverage. Exclude historical pilots and every prior reviewed identity; merge duplicate company identities across SEC/news before stratum assignment. Both-source companies belong to SEC-containing.

Keep the existing 90-calendar-day inclusive window, original deterministic seed 20261008, and SHA256(`20261008|stable_company_id`) order within source strata. Target 25 SEC-containing and 25 news-only. Do not filter by apparent relevance, model predictions or confirmed funding stage. Exclude obvious pooled funds/non-company records with recorded reasons; keep uncertain eligibility flagged. A shortage stays a disclosed shortage, not a silently substituted source mix.

Check each selected company against names/aliases, domains, LinkedIn paths, evidence URLs and issuer CIKs in the complete exclusion registry. Resolve identity ambiguity before scoring or review, using next candidates in the fixed reserve order when an exclusion is warranted. Missing descriptions alone are not a replacement reason. Preserve unavailable stage as Unknown; Form D amount sold is not a confirmed round size or open raise.

Retrieve descriptions from an official company website or company LinkedIn page before freezing the packet. Retain the source URL and retrieval date; use a verbatim excerpt up to 600 characters at a sentence boundary. Do not infer missing company capabilities. The same frozen description is supplied to the reviewer and models. Unknown is a valid human response for insufficient evidence.

## Scoring and evaluation

Do not run new-company inference until the packet is frozen. Keep outputs hidden from the reviewer until labels are complete, timestamped and hashed. The single reviewer assesses relevance separately from financing eligibility. Every previously reviewed company, including Unknowns, remains outside the final sample. No inter-reviewer agreement is claimed.

The frozen adapter is `research/scripts/fresh_test.py`. Its `score` command runs local MiniLM and the already installed Qwen with the exact contract. Network model downloads, remote model code and paid APIs are not used. Repeating a partial run with identical inputs resumes durably saved Qwen records; completed outputs cannot be overwritten. A model/runtime mismatch requires a new prospective protocol decision, not bypassing checks.

The `evaluate` command requires a label JSON tied to the exact packet SHA-256, all company IDs/names and Low/Medium/High/Unknown labels. It verifies frozen assets, all stored scores, request hashes and raw Qwen responses before reading labels. It reports full classification denominators, abstentions, source/description subgroups, ranking, Unknown bounds and descriptive paired bootstrap macro-F1 differences against keywords (2,000 resamples, seed 20261008). Small-sample and missing-class limitations must remain visible; no market-wide recall or multiple-comparison superiority claims.

The worksheet importer/label transcription must preserve the frozen packet identities and original human answers. No grade correction may be based on model outputs. Preserve the first evaluation; any later factual correction is a versioned sensitivity analysis. No tuning on test labels.

The next milestone after this setup is selecting and enriching the blind review packet. The broader proposal's additional labeling, extraction/duplicate/factuality audits, review-time measurement and report/presentation remain separate work.
