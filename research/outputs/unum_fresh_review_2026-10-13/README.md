# Unum public-capability evaluation packet

Status: selected and enriched; all human labels blank; real-company scoring has not run.

The ranking rules, old TF-IDF model, keyword comparator, metrics and selection procedure were committed and fetched back before company selection. Setup commit: `f8a8b3dd857a53a5ed8aa1cd1811dc83b370a44f`. The protocol is in `../unum_test_setup_2026-10-13/protocol.json`.

## Sample and evidence

- 50 deterministic selections: 25 SEC-containing and 25 news-only, from the archived October 9 collector frame. Evidence dates in that frame range from July 12 through October 9, 2026. This is a company holdout, not a prospective temporal test or current funding refresh.
- The exclusion registry has 198 historical entries, including development and earlier discovery/pilot exposures, plus the completed 50-company fresh test. These are exclusion records, not 248 distinct labeled companies. The 15-company recent calibration reused development companies.
- After website enrichment, no verified overlap was found by normalized names/aliases, SEC CIK, source URL or company website host. Ambiguous identities remain ambiguous; hidden aliases cannot be ruled out. No replacements were made.
- 32 company descriptions are neutral paraphrases from company-owned websites: 9/25 SEC and 23/25 news. Eighteen exact issuer descriptions remain unverified. The NOX Energy description uses indexed company-site text because the full page did not render in retrieval.
- One name correction: the collector's `A serial entrepreneur` is Arceus, as identified in the original article. The original extracted name is preserved, and no company description is inferred from the headline.
- Three selected news signals concern purchase orders or contracts, and one is Series C-1. They remain in the test. Selection did not filter for apparent relevance, funding stage or a model score.
- SEC amounts are cumulative issuer-reported securities sold, not confirmed venture round sizes or evidence of a currently open raise. Offering targets and first-sale dates retain their original meanings. Unknown stages remain unknown.
- Evidence was researched on October 13, 2026 Pacific time, after the snapshot. Website text may be newer than the collected event. Every description has a URL; identity gaps and source-event caveats are retained in the packet.

## What the reviewer supplies

Use the workbook's Review column C for **public capability fit**: High, Medium, Low or Unknown. This means insurance back-office automation, related InsurTech or AI capabilities in employee benefits. Public evidence supports this judgment. Hospital care, clinical products and P&C-only businesses are not automatically relevant.

Optional column E records **Unum priority**, which may reflect internal tools, vendor overlap, past diligence and current demand. Optional column F records reasons, uncertainty and additional URLs consulted. These private judgments are not model inputs and are not substituted for public-fit labels.

This changes the reference target from the earlier blended relevance/strategic judgments. Absolute scores from the new test must not be presented as a controlled before/after improvement over earlier tests. One human reviewer is used; inter-reviewer agreement is unavailable.

## After the workbook is returned

1. Verify unchanged IDs, source descriptions and packet hash. Import all 50 public-fit labels, retaining Unknown and optional priorities/notes separately. Save the exact returned workbook checksum and import audit. Freeze the labels before scoring.
2. Run `research/scripts/evaluate_unum_fresh.py` with the frozen packet and frozen labels. No Ollama or embedding checkpoint is needed. Use a new output directory and preserve the first run.
3. Report the primary paired Precision@10 difference against the frozen legacy model, its company-bootstrap interval, precision/recall/F1, ranking metrics, confusion matrices, class counts, source-stratum results and evidence coverage. Unknown human labels are not silently negative; report the full-pool bounds.
4. Discuss relevance filtering and missing-evidence retrieval as separate problems. Do not tune on these labels or claim marketplace recall, causal time savings, or deployment readiness from one small study.

## Reproduction

The selector and packet builder use no predictions. Run from repository root:

```bash
python research/scripts/select_unum_fresh.py --out /tmp/unum-selection-reproduction --setup-commit f8a8b3dd857a53a5ed8aa1cd1811dc83b370a44f
python research/scripts/build_unum_fresh_packet.py
```

`selection.json` preserves the selected records, excluded candidates and remaining hash order. `enrichment.json` preserves descriptions, identity decisions and deviations. `review-packet.json` is the immutable review/model input. `validation.json` records hashes, coverage, identity checks and blank-label checks. The XLSX is distributed separately; its builder is `research/scripts/build_unum_fresh_workbook.mjs`.

Protocol deviation: Arceus received a third identity-search query despite the two-query limit. It supplied no usable company description; the row remains unsourced. This is recorded in enrichment and validation. No candidate was scored or replaced because of it. The broader historical exclusion registry is the actual frozen input used by the selector, beyond the protocol's abbreviated description of the labeled development sets.
