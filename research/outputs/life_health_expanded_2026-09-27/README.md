# Expanded source-screening queue

278 additional candidates in 6 batches, against a target of 300 (shortfall: 22). Existing calibration packets are preserved.

These are provisional candidate sources, not verified unique companies or completed labels. The queue excludes known pilot IDs, URLs and extracted company names; aliases still require human resolution. Unknown stages must be resolved before inclusion in the eligible corpus. Broad controls are deliberate relevance negatives/adjacencies, not claimed insurance opportunities.

Download each HTML file and open locally. R1 and R2 independently review the same candidates in different orders. Finish rubric calibration before final labels. Follow source links; export progress before closing. Do not read the other reviewer’s answers or model predictions. Related links are provisional company/stage matches.

| Batch | Candidates | Reviewer 1 | Reviewer 2 |
|---|---:|---|---|
| batch_01 | 50 | [R1](batch_01/reviewer_R1.html) | [R2](batch_01/reviewer_R2.html) |
| batch_02 | 50 | [R1](batch_02/reviewer_R1.html) | [R2](batch_02/reviewer_R2.html) |
| batch_03 | 50 | [R1](batch_03/reviewer_R1.html) | [R2](batch_03/reviewer_R2.html) |
| batch_04 | 50 | [R1](batch_04/reviewer_R1.html) | [R2](batch_04/reviewer_R2.html) |
| batch_05 | 50 | [R1](batch_05/reviewer_R1.html) | [R2](batch_05/reviewer_R2.html) |
| batch_06 | 28 | [R1](batch_06/reviewer_R1.html) | [R2](batch_06/reviewer_R2.html) |

Use `scripts/compare_focused_reviewers.py` with `--blank-packets` pointing to the relevant batch directory to validate exports and measure agreement. Final adjudication and canonical company/round resolution remain human work.

See `review_plan.json` for selection provenance and `collection_audit.json` for all denominators. Neither the 300-review planning target nor raw news counts establish statistical adequacy. Training still requires permitted original text, human labels and a frozen company-separated split.
