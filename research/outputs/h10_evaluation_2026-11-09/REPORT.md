# H10: first frozen-model evaluation

**Result: this candidate has not demonstrated better ranking.** Against the submitted ratings, it returned 3 relevant companies in its top 10, below the tie-averaged keyword baseline (3.64) and an unranked baseline (3.2). These are small-sample observations, not significance claims. No model was retrained or deployed.

## Sample and label boundary

Thirty source-balanced records from the October archive were reviewed: 1 High, 7 Medium, 20 Low, and 2 Unknown. The frozen model could score 25 (17 Low, 7 Medium, 1 High); five had insufficient verified inputs and caused abstentions. Two of those abstentions were human Unknown and three were Low. Unknown was never converted to Low. All eight human-relevant records had model inputs.

Submitted labels were saved before scoring at GitHub commit `d22e79d7ce5fc6ecf30fc1354e1e1d6353346123`. The candidate was already frozen before review. Predictions use only evidence_description; names, source links, user notes and labels are excluded. Raw submitted answers are preserved unchanged.

## Main comparison: 25 scored and judged records

Relevant means High or Medium. Classification selects relevant when the most probable class is High/Medium; ranking separately uses P(Medium) + 3 × P(High). A company can therefore rank high even when its most probable class is Low.

| Method | Relevant precision | Relevant recall | Binary F1 | Precision@10 | NDCG@10 |
|---|---:|---:|---:|---:|---:|
| Frozen TF-IDF classifier | 41.7% | 62.5% | 50.0% | 30.0% | 0.197 |
| Frozen keyword rules | N/A | 0.0% | 0.0% | 36.4% | 0.347 |
| Review everything / unranked | 32.0% | 100.0% | 48.5% | 32.0% | 0.305 |

The classifier selected 12 records: 5 relevant and 7 Low; it missed 3 relevant records. Keyword rules selected none at their frozen threshold, so their selection precision is undefined. Their ranking metric still exists because tied scores receive expected credit. The unranked comparator has equal scores, not a particular random ordering.

Three-class macro precision **36.8%**, macro recall **38.7%**, macro F1 **36.3%**; exact-class accuracy **56.0%**.

| Actual \ Predicted | Low | Medium | High |
|---|---:|---:|---:|
| Low | 10 | 7 | 0 |
| Medium | 3 | 4 | 0 |
| High | 0 | 1 | 0 |

The model predicted no High labels. The only human High, Outerlimit, was predicted Medium and ranked 17th of 25. It was captured by the binary selection rule but missed from the top 10. With only one High example, High-class performance is especially unstable.

## Evidence and source breakdown

| Subset | Scored n | Relevant n | Precision | Recall | P@10 |
|---|---:|---:|---:|---:|---:|
| Original sourced descriptions | 17 | 7 | 62.5% | 71.4% | 40.0% |
| New entity/business context | 8 | 1 | 0.0% | 0.0% | N/A |
| SEC-containing records | 11 | 1 | 0.0% | 0.0% | 10.0% |
| News-only records | 14 | 7 | 62.5% | 71.4% | 50.0% |

These subsets overlap: the original 17 plus added eight partition the scored sample; source strata are a different partition. @10 is omitted for the eight-record subset; @20 is only available for the full 25-record pool. Full-pool classifier P@20 is 35.0%, recall@20 87.5%, NDCG@20 0.437. Rankings within subsets are recalculated within those pools using the same model.

SEC coverage is 11/15; news coverage is 14/15. End-to-end relevant capture including abstentions is 5/8 overall, 0/1 SEC and 5/7 news. These very small denominators are not a robust comparison of source quality. Source balance was deliberate and is not the live collector population.

## Errors that matter

The missed relevant companies are:
- **Marital Home Holdings, Inc.**: human Medium, model Low.
- **Rig Security**: human Medium, model Low.
- **Mal**: human Medium, model Low.

Seven Low companies were selected as Medium: EMIP 27, LLC, B3R ESTATES LLC, Raveum-PVC-Texas-D1 LLC, Lakeside Landing Investment Group LLC, Trebellar, StandardX, Efficient Computer.

The added eight descriptions produced four false positives, no true positives and one missed Medium. Richer research improved information coverage, but did not automatically improve this model’s screening. Their inputs are shorter, broader entity descriptions than the earlier product profiles. Vocabulary overlap ranges from 3 to 26 nonzero features across all scored records. That limited representation is a plausible contributor, not a demonstrated causal explanation.

## Label and identity cautions

- **Skyline:** the reviewer note describes a Los Angeles firm; the selected SEC issuer is in Pennsylvania. Its submitted Low is preserved, flagged and not silently corrected. The model abstained, so it is outside the 25-record classification/ranking pool.
- **Cardinal Club:** the note infers an investment club, which the packet did not establish. It also remains an abstention.
- **mika:** the Low rationale is geographic. That mixes market eligibility with the intended capability target; it is retained as submitted.
- **Ambitious Bio:** the potential genetic-predisposition use is reviewer speculation, not verified product evidence, and was not added to model text.
- **Curated Drops:** Unknown is retained; stealth status was not independently verified.

This is an as-submitted single-reviewer evaluation, not adjudicated objective ground truth. The reviewer requested deeper research after seeing the first packet, so evidence collection was not fully independent of reviewer feedback. Company identities are unseen under stored keys; the analyst had prior development exposure. November descriptions applied to an October archive do not constitute a prospective temporal test. Funding eligibility is separate and unverified for many records.

## Next development work

Keep these results as the first historical H10 test. Do not train on, relabel for better scores, choose thresholds on, or repeatedly retest against H10. On separate development data, prioritize: (1) explicit entity-type and evidence-completeness features, (2) examples that distinguish insurance/corporate workflow tools from property-investment entities, hospital products and other irrelevant sectors, and (3) a consistent separation of capability, geography/funding eligibility and strategic interest. Compare any change with the same keyword and simple baselines. A later untouched sample is required for a new generalization claim.

For the course presentation, this is a useful negative result: a development gain did not translate into better independent ranking, and both label definitions and source coverage constrain evaluation. It does not justify claiming the model is ready for automated investment decisions.

## Verification

All 25 probabilities were independently reconstructed from term counts, frozen IDF, coefficients and intercepts. Five metric groups and 15 ranking cutoffs were checked with separate calculations. Input hashes matched; no fitting or parameter search occurred. See verification.json and provenance.json.
