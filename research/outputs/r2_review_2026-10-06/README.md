# R2 company review packet

This folder preserves the 50-company blinded review prepared on 6 October 2026 UTC (5 October Pacific). The workbook remains the user-facing review file. Its model-answer fields were never filled; all 50 human review rows are blank.

## Contents

- `workbook-extract.json`: complete saved workbook text, including Review, Evidence and Guide.
- `review-packet.json`: 50 company rows, 55 news/SEC source records, 40 company descriptions, missing-information notes and frozen v2 model inputs.
- `recover_packet.py`: standard-library Python parser and integrity checks.
- `protocol.json`: model versions, input rules, evaluation metrics and limitations.
- `error-audit.md`: lessons from the first calibration experiment.

21 companies have SEC evidence; one also has news. Ten descriptions remain missing or ambiguous. Company descriptions are paraphrases of company websites or company LinkedIn profiles. Source URLs, dates and notes are preserved. Source headlines are financing candidates, not confirmed investment opportunities.

## Recovery and reproducibility

The initial GitHub save was interrupted. None of the eight intended files reached the research branch. Temporary files were subsequently unavailable. The saved workbook survived, and all three sheets were recovered through its text extraction after the binary download returned HTTP 502 twice.

This is a recovered v2 dataset, not a byte-identical restoration of the original manifest. The original full collector snapshot, complete sampling frame and candidate hashes are unavailable. We cannot replay the original sampling process from this folder. The previously documented sampling design was 20 SEC-only, 20 thematic news and 10 broader news candidates with seed 20261005; this describes the design, not an independently replayed sample selection.

The selected companies, descriptions, source links and review instructions are recovered from the workbook. SEC model headlines use workbook display names and can differ in issuer spelling from the lost manifest. This input version is frozen before labels or predictions. No new collector data or model-generated labels were substituted.

Run `python recover_packet.py` from this folder to rebuild the selected packet and repeat counts, blank-label, duplicate-evidence and R1 exclusion checks. The repository's `research/data/labels/r1_2026-10-04.json` is required. The script checks old normalized names, source URLs and SEC CIKs; it does not prove exhaustive alias resolution.

## Next step

The user fills yellow cells E–I in the workbook's Review tab: relevance, stage, financing evidence, recent financing and reason. Then validate returned labels and evaluate the frozen keyword baseline and trained model once under `protocol.json`. Keep R2 labels out of training until the initial held-out report is complete.

No website deployment or access settings were changed by this save.
