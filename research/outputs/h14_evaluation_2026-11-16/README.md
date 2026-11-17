# H14: ranking improved slightly, relevant-company detection remains weak

David completed all 30 entries. Operating-track ratings: 24 Low, 3 Medium, 1 High. Both investment vehicles received Low fund-interest ratings. The seven pre-existing unresolved-evidence entries are retained with their submitted Low ratings but excluded from the primary model evaluation, as specified before labels. The primary denominator is 21 sourced operating cases: 17 Low, 3 Medium and 1 High. All four relevant companies are in the news-only stratum; the seven eligible SEC cases are all Low. No source-generalization claim follows.

| Metric | Before corrections | Corrected model | TF-IDF-only comparator |
|---|---:|---:|---:|
| Macro F1 | 0.4730 | 0.4730 | 0.5163 |
| Relevant-company classification precision | 100% (1/1) | 100% (1/1) | 50% (2/4) |
| Relevant-company classification recall | 25% (1/4) | 25% (1/4) | 50% (2/4) |
| Medium recall | 33.3% | 33.3% | 66.7% |
| High recall | 0% (0/1) | 0% (0/1) | 0% (0/1) |
| Precision@10 | 20% | 30% | 30% |
| Relevant-company recall@10 | 50% | 75% | 75% |
| NDCG@10 | 0.2040 | 0.2865 | 0.2385 |
| Precision@20 | 20% | 20% | 20% |
| NDCG@20 | 0.4360 | 0.4642 | 0.4219 |

The corrected model makes the same class predictions as before corrections: Cyera is Medium; all other evaluated entries are Low. It correctly rejects all 17 user-labeled Low cases but misses Island (High), enso (Medium) and Dodge AI (Medium). Its accuracy is 85.7%, but always predicting Low already yields 81.0%; accuracy therefore overstates practical usefulness. Its 100% classification precision reflects only one positive prediction.

| Company | David's rating | Corrected prediction | Corrected rank |
|---|---|---|---:|
| Cyera | Medium | Medium | 2 |
| Dodge AI | Medium | Low | 5 |
| enso | Medium | Low | 10 |
| Island | High | Low | 12 |

Classification and ranking are different outputs: a Low prediction can still be above other companies in the ranked list. HiringCafe, rated Low, ranks first. The model thus remains unsuitable for autonomous sourcing decisions. The corrected ranking gains amount to one additional relevant company in the top 10, with only four relevant companies available. Even a perfect ranking can achieve no more than 40% P@10 on this pool. Random-order expected P@10 is 19.0%.

## Preserved review concerns

Wealthcome's optional funding field says Eligible, while the note says it should not be eligible due to advisor focus and geography. Preserve both; eligibility requires clarification and is not used here. Its capability rating remains Low. No US-only sourcing rule has been silently applied.

Notes supply additional claims about Smash IP Holdings (iSmash), Myotis (drones) and Middleton Ventures (ventures firm). They remain unverified reviewer notes and are not added to frozen inputs or used to change routing. Vesta Hearth's Low accompanies an insufficient-knowledge note; Low is preserved and the case remains excluded under its prior unresolved status. No submitted labels were converted to Unknown.

## Interpretation and next step

This is a small single-reviewer unseen-company archive test, not proof of November deal-sourcing performance or statistical superiority. Evidence was written before ratings using current company sources; it may postdate the archived events. All H14 Inputs/Outputs fields were marked unverified, unlike some development descriptions; this representation limitation is retained, not repaired after observing results. Manual entity routing is outside the learned classifier. No model was fitted, tuned, deployed or promoted during evaluation; original model and packet hashes were checked.

Preserve this first result. Any investigation of missed enterprise-security, ERP or marketing use cases is now development analysis. Future review packets should use familiar layout, direct verified website links beside company names, and an upfront explanation of sampling purpose and any format change. A deliberately Unum-focused batch could test prioritization among plausible candidates, but must be identified as targeted sampling and cannot be pooled uncritically with this broad archive test.

## Reproduction

The original submission is preserved byte-for-byte at `../h14_labels_2026-11-16/submitted-answers.json`. `validation.json` there documents all review issues and the predetermined evaluated IDs. Run `python research/scripts/verify_h14_evaluation.py` to verify the saved results without fitting or rescoring. It independently checks confusion counts, F1, precision@K and discounted gains. The evaluator refuses to overwrite the first label/evaluation directories. `predictions.json` stores class order and all 63 predictions; `metrics.json` includes each model and source stratum.

The user explicitly approved saving the submitted ratings, reviewer notes and evaluation results to the project GitHub repository on November 16, 2026. The original H14 packet and frozen models remain unchanged at the earlier repository commit.
