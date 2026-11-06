# Alignment with the project proposal — November 6, 2026

Read in full: David_Dadiomov_Project_Course_Proposal_WITH_GRADING.docx (September 17, version 2) and David_Dadiomov_Project_Course_Proposalv2.pdf (September 17). Both describe Automated Venture Deal Sourcing and Ranking System, a Northeastern Master of Data Science project scheduled September 21–December 13, 2026. Neither file's approval status is assumed here.

Research question: whether NLP/ML can identify and rank strategically relevant venture opportunities more accurately than keyword monitoring. The project is a reproducible research comparison and decision-support prototype, not a requirement that ML win or a prediction of investment returns.

## This experiment's role

The proposals explicitly call for target-customer attributes, strategic relevance, error analysis and a documented revision. This experiment tests fixed, evidence-traceable customer/workflow features as a traditional-classifier ablation: text only, features only, and their combination. Same 36 companies and saved splits; three-class macro F1, class-specific scores, confusion matrices, and ranking diagnostics at K=10/20. No feature edits after viewing results. Prior binary F1 and K=5 experiments are retained as diagnostics, not relabeled as the proposal's primary evaluation.

## Requirements and limits that must remain visible

| Proposal component | What this step establishes | Still needed for the final project |
|---|---|---|
| Keyword / traditional / embeddings / LLM comparison | One controlled traditional-ML feature ablation | Consolidate all four approaches on a common frozen evaluation set, with a documented failure/abstention policy |
| High/Medium/Low relevance | Three-class macro F1 and per-class evaluation | Freeze the final scope and mapping; current labels measure strategic applicability, not a verified composite of sector, stage, technology and customer fit |
| Ranking | P/R/NDCG@10/20 on pooled development predictions; within-fold top-three diagnostic | A single frozen model per method scoring a common untouched set large enough for top 20 |
| Ground truth | Existing 36-company development subset; one reviewer | Report distinct counts across project datasets, selection history and rubric changes. Do not describe 36 as all prior reviews or as approximately 300 comparable labels |
| Source corpus | Existing public-source description snapshots | Audit corpus size against the proposed 500–1,000 announcements; report coverage, missingness and deduplication quality |
| Funding and extraction | Kept separate from strategic fit | Field-level accuracy, stage/amount uncertainty, duplicate-resolution evaluation. SEC amounts sold are not confirmed funding round sizes or open raises |
| Factuality and operational value | Feature evidence spans and local runtime diagnostic | LLM citation/unsupported-claim evaluation and measured review time; runtime alone does not prove analyst time saved |
| Report/prototype | Versioned experiment and findings | Consolidated comparisons, visualizations, limitations, final report and presentation; no deployment from this run |

The earlier DOCX makes a second reviewer conditional on feasibility. The later PDF requires a double-labeled pilot/test and part of training, with agreement statistics and adjudication. The user subsequently chose one reviewer. Preserve that choice and disclose the deviation from the later proposal; do not claim Cohen's kappa, independent agreement or adjudicated ground truth, and do not silently invent a second reviewer.

Feature rules are human-designed after prior development inspection. This remains exploratory even though folds exclude validation companies from fitting. Historical F1/U5/H8 tests have been inspected and cannot serve as new independent tests of this revision. Stop expanding the search after this documented ablation, freeze the final candidate(s), and prioritize the common final evaluation and submission deliverables. This note does not alter either original proposal or assert faculty approval of scope changes.
