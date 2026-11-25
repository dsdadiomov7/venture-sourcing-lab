# Fresh company review — October 9, 2026

This is a blinded, unlabeled 50-company test packet. No predictions or human relevance labels are included. The model artifacts, prompts, metrics and scoring adapter were saved at commit `564b55cf8e2c24d3863ea82292348397c125320f` before selection. The frozen protocol is in `../final_test_setup_2026-10-09/`.

## Sample and evidence

- Read-only collector snapshot: October 9, 2026, 18:44:31.696 UTC; 983 stored events and 824 visible company entries, not truncated. The API exposes a representative event per company, not every historical event.
- Evidence-date window: July 12–October 9, 2026, inclusive.
- Initial eligible frame: 660 groups. Explicit identity reconciliation leaves 422 SEC-containing and 194 news-only candidates. Prior development companies, explicit pooled vehicles and non-company/listicle entries are excluded. No company is selected or replaced based on relevance or a predicted label.
- Select 25 per source stratum by SHA-256 ordering of `20261008|stable_company_id`. A merged identity retains the lexicographically smallest pre-existing stable ID. `identity-decisions.json` records aliases and exclusions.
- Final sample: 50 unique company groups, no known overlap with the development registry, 25 SEC-containing and 25 news-only. This is a deliberately balanced source sample; pooled metrics do not estimate the natural source mix or the whole venture market.
- 40 company descriptions are short sourced website/LinkedIn excerpts; 10 remain unverified. Description gaps do not trigger replacement. URLs, retrieval date and identity checks are retained.
- The model input is exactly the stored title, collected industry/capability text, and description excerpt. No model-generated descriptions, suggested labels, or human relevance judgments are present.

## Review instructions

In `Venture_Sourcing_Fresh_Review_50.xlsx`, read Guide, then complete Review column C with Low, Medium, High or Unknown. Column E notes and column G financing eligibility are optional. Keep every row and ID. The Evidence tab preserves financing evidence, stage and information gaps. Relevance concerns the life/health insurance thesis, independently of financing eligibility. Labels should use the supplied evidence; flag identity problems or additional information needed instead of silently changing the frozen inputs.

One reviewer is intentional. There is no inter-reviewer agreement estimate. Unknown is insufficient evidence, not a negative company. The packet has no predictions. Return the completed workbook before the one-time final evaluation; preserve its original unfilled version.

## Collector limits

The snapshot reports 80 unprocessed SEC filings. SEC collection was partial; PR Newswire and TechCrunch were complete at their last recorded check. Several indexed/news sources had prior HTTP 503 failures, direct GlobeNewswire had HTTP 520, and two direct sources were paused after HTTP 403. Exact statuses, timestamps and counts are preserved in the snapshot and validation file. This task did not refresh sources or change website access/configuration.

SEC amounts sold are issuer-reported cumulative securities sales, not confirmed venture round sizes or proof of an open raise. SEC round stages stay unknown unless corroborated. Collected announcement amounts and stages require verification, and the sample includes irrelevant companies and non-equity events.

## Reproduction and integrity

From the repository root:

```sh
python research/scripts/restore_review_inputs.py
python research/scripts/prepare_fresh_review.py
python research/scripts/build_fresh_packet.py
```

`collector-snapshot.json` and `initial-frame.json` are immutable captured inputs. These two files and `selection.json` are stored losslessly in three `captured-inputs.part*.b64` chunks to keep individual repository uploads small; the restore command reconstructs their exact bytes and checks them against the manifest before writing. The former preserves the API response; the latter preserves the initial identity/date filtering and exclusions. The sampler reproduces reconciliation and selection from those inputs. `enrichment.json` records the manual source enrichment. `manifest.json` hashes the inputs, packet, validation and preparation scripts.

Packet SHA-256: `44cc9ce9c89737bf11e5c0cdff8a99e05c3a6ee4e70a706ed41cc463cd30be5e`.

The workbook builder is `research/scripts/build_fresh_review_workbook.mjs`. It uses `@oai/artifact-tool` in the artifact runtime and accepts the packet directory and output directory as its two arguments. It is not a dependency of the Mac model evaluation scripts. Hyperlink formulas use IFERROR solely to provide friendly cached preview text when the authoring renderer cannot evaluate HYPERLINK; Excel evaluates the native link. Workbook QA checks blank labels, the completion formula, dropdowns, frozen panes, formula errors and rendered layout.

After labels are returned, use the frozen `fresh_test.py` adapter to score the unchanged packet and evaluate it once. Report precision, recall, macro-F1, prediction coverage, ranking metrics and uncertainty with class counts and source-stratified results. Do not tune on this final set or claim deployment gains from the development results. This batch increases reviewed coverage toward the proposal target; it does not fulfill the original approximately 300-reviewed-company target by itself.
