# H8: unseen-company evaluation

October 16, 2026. Frozen D7 model and rules; no retraining or threshold changes.

30 archive records: 6 Medium, 22 Low, 2 Unknown. There are no High labels. 22 records have sourced descriptions and known labels; these include 4 relevant companies. The other 8 cause abstention, including 2 additional Medium ratings. Reviewer notes were not used to fill missing descriptions.

| Method | Precision | Recall | F1 | P@5 | R@5 | NDCG@5 | P@10 | R@10 | NDCG@10 | All-positive retrieval |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Always review | 18.2% | 100.0% | 30.8% | 18.2% | 22.7% | 20.9% | 18.2% | 45.5% | 32.2% | 66.7% |
| Original keywords | 0.0% | 0.0% | 0.0% | 18.2% | 22.7% | 20.9% | 18.2% | 45.5% | 32.2% | 0.0% |
| Updated keywords | 0.0% | 0.0% | 0.0% | 23.5% | 29.4% | 27.1% | 23.5% | 58.8% | 41.7% | 0.0% |
| TF-IDF + logistic regression | 33.3% | 75.0% | 46.2% | 40.0% | 50.0% | 55.9% | 30.0% | 75.0% | 68.9% | 50.0% |

Precision, recall and ranking metrics above are conditional on the 22 scorable known-label records. All-positive retrieval uses all 6 human positives, so missing descriptions count as unretrieved opportunities. Always review uses the same evidence restriction for a fair method comparison. Ties receive expected credit; gains High=3, Medium=1, Low=0.

## Source coverage and classifier results

| Source | Sourced / total | Scorable positives | TP | FP | FN | TN | Precision | Recall |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| SEC-containing | 8/15 | 1 | 1 | 2 | 0 | 5 | 33.3% | 100.0% |
| news-only | 14/15 | 3 | 2 | 4 | 1 | 7 | 33.3% | 66.7% |

## Decisions for every company

| Company | Human rating | Original keywords | Updated keywords | Classifier |
|---|---|---|---|---|
| Lateral Care Inc. | Medium | Abstain | Abstain | Abstain |
| Steward Holdings (US), Inc. | Low | Skip | Skip | Skip |
| VPP WHS LLC | Unknown | Abstain | Abstain | Abstain |
| Superhuman Platform Inc. | Medium | Skip | Skip | Review |
| Notes Frequencies, Inc. | Low | Skip | Skip | Skip |
| Fortem Technologies | Low | Skip | Skip | Skip |
| NDD on State Street LLC | Unknown | Abstain | Abstain | Abstain |
| Maase Inc. | Low | Skip | Skip | Review |
| Jellicle Cast Album Ltd Liability Co | Low | Abstain | Abstain | Abstain |
| VBG XLIII GLOBAL REIT LLC | Low | Abstain | Abstain | Abstain |
| Swarm Defense Technologies, Inc. | Low | Skip | Skip | Review |
| Erad | Low | Skip | Skip | Skip |
| Evolution Metals & Technologies Corp. | Low | Skip | Skip | Skip |
| Varda Space Industries | Low | Skip | Skip | Review |
| Mangoceuticals | Low | Skip | Skip | Skip |
| Apogee Semiconductor, Inc. | Low | Skip | Skip | Review |
| Pictura Bio US, Inc. | Low | Abstain | Abstain | Abstain |
| UNLOKD, INC | Medium | Abstain | Abstain | Abstain |
| South Pacific Metals Corp. | Low | Skip | Skip | Skip |
| Series 96-1 a series of StartEngine Private LLC | Low | Skip | Skip | Skip |
| Serco | Low | Skip | Skip | Skip |
| Relay | Medium | Skip | Skip | Skip |
| Nscale | Medium | Skip | Skip | Review |
| Global Uranium Corp. | Low | Skip | Skip | Skip |
| EUCLYD | Low | Skip | Skip | Review |
| newcleo | Low | Skip | Skip | Skip |
| Voltaback | Low | Skip | Skip | Review |
| SafeSpace Global | Medium | Skip | Skip | Review |
| Xirang Kaiwu | Low | Abstain | Abstain | Abstain |
| Dialybrid | Low | Skip | Skip | Skip |

## Interpretation and limitations

This test measures agreement with one reviewer on organizational applicability, not verified product truth, funding eligibility or investment quality. Some reviewer notes invoke geography, existing systems or hypothesized uses. They are preserved separately as judgments, not converted to verified company facts; no labels were revised to suit the model.

Only four scorable positives means each missed positive changes conditional recall by 25 percentage points. The SEC slice has only one scorable positive. No significance or broad improvement claim is justified. There are no High ratings, so this sample cannot test whether High ranks above Medium.

The sample is balanced 15 SEC / 15 news from an October 9 archive; it is not live population precision or a future temporal test. Eight descriptions are missing, disproportionately in SEC records. Conditional metrics can overstate end-to-end usefulness. Collector records also include non-venture entities and events. SEC securities amounts are not confirmed round sizes or open raises.

Earlier embedding and local-LLM studies used earlier scopes and are not directly compared here. H8 remains excluded from training for this comparison. Preserve this first evaluation. Any later development should use separate examples, with a new test only if a new claim requires one.

Next: consolidate the completed studies and data-quality findings into the capstone report and presentation; do not automatically request another labeling round.
