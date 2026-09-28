# First combined company review

Prepared September 28, 2026 using the frozen June 30–September 27, 2026 window.
The 90-day study scope is unchanged. This is initial rubric calibration, not a
labeled training corpus or final held-out benchmark.

## Combined data

The manifest contains 2,488 news discovery records and 609 SEC filings: 3,097
source records. SEC search returned 352 new notices and 257 amendments across
538 indexed CIKs. All ten planned queries completed. Original-document retrieval
was capped at 80: 78 succeeded and two failed (connection closure and tunnel/proxy
403). The other 529 documents were not attempted. News collection has eight
potentially capped queries. This is bounded topic discovery, not market coverage.

Company groups preserve every source ID and URL. SEC identity uses primary CIK.
News names are normalized only for punctuation and legal suffixes. One SEC issuer
has two provisional links to news sources. Those sources share a review entry,
but entity/round identity remains unverified. Names linked to multiple CIKs stay
separate. No fuzzy merging, stage inheritance or amount summation occurs. There
are 2,789 provisional groups, including unresolved records, not verified companies.

## First batch

`outputs/company_review_pilot_2026-09-28/` contains blank `reviewer_R1.json`
(50 entries) and `reviewer_R2.json` (15 overlapping entries in different order).
`selection_audit.json` records sampling provenance and must stay outside the blind
review workbooks because it reveals sampling categories.

The batch includes 20 SEC candidates with retrieved filing facts, 20
insurance-query news candidates and ten broader financing controls. SEC stages
remain unknown. General healthcare and established businesses can appear;
reviewers must establish strategic relevance and stage separately. Known historical
calibration names are excluded. Obvious pay increases, earnings guidance and
aggregate multi-deal headlines are excluded from this pilot but retained in raw
snapshots. Other extraction errors can remain.

Selection uses fixed seeds within source strata, not model relevance scores.
Review packets omit search terms, strata, automatic eligibility and model output.
The 15 overlaps include six SEC, six focus-news and three control entries.

## Human labels

Reviewers independently complete strategic relevance (Highly relevant, Somewhat
relevant, Not relevant, Insufficient information), stage eligibility (Series B or
earlier, Later stage, Unknown), recent funding (Within the window, Outside the
window, Unclear), reason, evidence URL, reviewer name and date. Unknown is not a
negative. Filing date alone does not establish recent funding. SEC offered,
cumulative sold and remaining amounts are distinct from announced round sizes.

These simplified fields are separate from the previous five-dimension rubric and
do not bypass final-model evidence validation. The 15 overlaps are an initial
calibration subset. The study protocol still requires full double labeling of
calibration and held-out test items before final use; add the remaining 35 second
reviews later. All pilot identities, including aliases and CIKs, stay out of final
test data. Calculate agreement before adjudication and preserve original answers.
No human labels or model metrics have been generated.

Return the completed workbooks for import by stable Review ID. Reviewer notes must
not overwrite source metadata. Inaccessible evidence should be recorded explicitly.

## Reproduce

```bash
PYTHONPATH=research/src python research/scripts/prepare_company_review.py \
  --dataset research/data/life_health/combined_2026-09-27.json \
  --output research/outputs/my_company_review
```

This also writes `company_groups.json`, a reproducible view that repeats the source
data and is not committed. Excel files are delivery copies of the review packets.
The deployed site's collector and access policy are unchanged by this work.
