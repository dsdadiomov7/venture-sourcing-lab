# H14 — frozen unseen-company review

Ready for David's ratings. No new test predictions, labels or performance metrics have been generated. Existing development labels and website rankings are unchanged.

## Review

Download `review.html` and open it in a browser. Rate each entry High, Medium, Low or Unknown, then click **Download answers** and return `h14-review-answers.json`. Partial exports are allowed. `REVIEW.md` provides the same evidence in a readable GitHub view. Model files are for reproducibility; do not inspect model outputs while reviewing.

Capability fit is independent of financing eligibility and current strategic priority. High means direct insurance/benefits use or strong organizational fit; Medium is plausible transferable workflow requiring validation; Low means sufficient evidence but no fit; Unknown means insufficient evidence. Two investment vehicles use a separate fund-interest field. Seven unresolved cases have evidence gaps, not automatically assigned Unknown labels.

## Frozen design

- 30 archive identities: 15 SEC-containing and 15 news-only. Lowest salted SHA256 order after cumulative identity exclusions, with no score/relevance-based sampling or replacements.
- Original July 12–October 9 archive restored losslessly and checked against its historical manifest. This is fresh **company identity** evaluation, not prospective November sourcing or recent-funding validation.
- Prior H12 protected identities plus H12 records, exclusions, D13 identities and all 80 training group IDs excluded. Follow-up source/name checks found no known protected or within-batch identity overlap. Identity resolution is not guaranteed exhaustive.
- Model and selection freeze: commit `8cdfdfb70b7d8edaa036bef81290e179c28de094`, before this review packet and any new ratings.
- Primary comparison: corrected v4 descriptions versus v3 training descriptions, both fitted on all 80 fixed labels with unchanged TF-IDF, logistic regression and quarter-weight indicators. Both will receive the same H14 evidence. Secondary comparator: v4 TF-IDF only. This tests the fitted models on new companies; it does not isolate the effect of rewriting H14 descriptions.
- No threshold tuning, holdout-label training, label-driven enrichment or deployment. No test probabilities generated yet.

## Evidence and scope

Source-linked assistant paraphrases checked November 16, 2026: 21 operating entries, two investment vehicles and seven unresolved entities. Current product evidence can postdate archived funding events. Each record preserves archived events separately, exact model text, text hash, source URLs, identity notes and blank ratings. Input/output fields are explicitly unverified rather than inferred. Descriptions reflect vendor claims, not independent efficacy verification.

Company fields, funding headlines, reviewer notes and identity decisions are not classifier inputs. The sole input is `evidence_description`. The sample intentionally retains irrelevant firms, non-venture financing events and uncertain cases. It is not a curated list of eligible Series B-or-earlier investments. Source balance does not represent natural market prevalence. Manually routed investment vehicles are reported separately; routing is not a learned model result.

## Next evaluation

Validate returned packet hash, one rating per ID, legal values and separate fund/operating tracks. Resolve reviewer-reported identity/evidence concerns explicitly before freezing labels; never silently rewrite evidence or backfill labels. If material changes are needed, retain this version and document how they affect test independence. Unknown and unresolved cases remain visible in coverage counts and are not automatically converted to Low. Do not infer operating eligibility solely from a non-Unknown rating.

After labels are frozen, score once using the stored vocabulary, IDF, coefficients and indicator patterns. Evaluate sourced operating cases with known labels, reporting all selected/routed/unknown/excluded counts. Report macro F1, per-class recall and confusion matrix, binary precision/recall, P@10/20 and NDCG@10/20 with grades 0/1/3 and expected tie credit; omit K exceeding the eligible pool. Rank using P(Medium)+3P(High), round scores to 12 decimals. Report paired comparator differences and source strata; no claim of statistical significance or superiority from this small single-reviewer sample. Metrics may be uninformative if few or no relevant companies are labeled.

## Validation and reproduction

From repository root, after restoring the archived inputs:

```
python research/scripts/restore_review_inputs.py
python research/scripts/verify_h14.py
node research/scripts/verify_h14_form.cjs
```

The verification regenerates frozen selection/models in a temporary directory and compares parsed contents, then checks identity overlap, blank labels and evidence hashes. It does not generate test predictions. `freeze_h14.py` and `build_h14_packet.py` refuse to overwrite frozen outputs. `render_h14_review.py` rebuilds only the display artifacts.

Functional form checks cover initial blanks, change events, browser-storage logic, answer-export schema and separate fund fields using a Node VM and minimal DOM. Browser visual QA and actual download interaction were unavailable because Chromium could not launch under the runtime's socket restrictions. All form values are inserted as text; no external scripts or dependencies are loaded.
