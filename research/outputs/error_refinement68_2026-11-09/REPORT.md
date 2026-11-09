# Repeated error analysis and one focused refinement

68 operating-company examples; 10 repeated four-fold partitions. Each prediction excludes its company from training. Repeated partitions reuse the same companies and are not independent samples. Fund interest is separate. No protected test was rescored.

## Controlled comparison on the same companies

| Method | Precision | Recall | Macro F1 | P@10 | NDCG@10 |
|---|---:|---:|---:|---:|---:|
| baseline | 81.0% | 87.3% | 64.9% | 79.8% | 88.4% |
| evidence_indicators | 85.0% | 82.5% | 63.9% | 85.5% | 87.7% |
| soft_indicators | 83.2% | 88.9% | 65.9% | 83.0% | 90.1% |

Binary relevance combines Medium and High. Macro F1 averages Low/Medium/High equally. Ranking uses grades 0/1/3. P@10 and NDCG@10 are averaged within 17-company validation folds, not a global production top ten.

## Repeated errors

| Method | Company | Your label | Model labels over 10 repeats | Binary errors |
|---|---|---|---|---:|
| baseline | ClearOffice Inc. | Low | {'Medium': 7, 'High': 3} | 10/10 |
| baseline | Complaion | Low | {'Medium': 10} | 10/10 |
| baseline | CuriousBox AI Inc. / ProdE | Medium | {'Low': 10} | 10/10 |
| baseline | Miter | Low | {'High': 10} | 10/10 |
| baseline | Model ML | Medium | {'Low': 10} | 10/10 |
| baseline | Pathwork | Low | {'High': 10} | 10/10 |
| baseline | RiskScout | Medium | {'Low': 10} | 10/10 |
| baseline | Ando | Low | {'High': 5, 'Medium': 4, 'Low': 1} | 9/10 |
| evidence_indicators | Ando | Low | {'Medium': 10} | 10/10 |
| evidence_indicators | Baselayer | Low | {'Medium': 10} | 10/10 |
| evidence_indicators | Converus AI, Inc. | Medium | {'Low': 10} | 10/10 |
| evidence_indicators | CuriousBox AI Inc. / ProdE | Medium | {'Low': 10} | 10/10 |
| evidence_indicators | FinQuery | Medium | {'Low': 10} | 10/10 |
| evidence_indicators | Heron | Low | {'High': 10} | 10/10 |
| evidence_indicators | Miter | Low | {'Medium': 10} | 10/10 |
| evidence_indicators | Modulate | Medium | {'Low': 10} | 10/10 |
| soft_indicators | Ando | Low | {'High': 4, 'Medium': 6} | 10/10 |
| soft_indicators | ClearOffice Inc. | Low | {'Medium': 9, 'High': 1} | 10/10 |
| soft_indicators | Complaion | Low | {'Medium': 10} | 10/10 |
| soft_indicators | CuriousBox AI Inc. / ProdE | Medium | {'Low': 10} | 10/10 |
| soft_indicators | FinQuery | Medium | {'Low': 10} | 10/10 |
| soft_indicators | Pathwork | Low | {'High': 10} | 10/10 |
| soft_indicators | RiskScout | Medium | {'Low': 10} | 10/10 |
| soft_indicators | Miter | Low | {'Low': 1, 'High': 8, 'Medium': 1} | 9/10 |

Full audit records class errors, binary errors, average relative rank and expected top-ten appearances for every company. Relative ranks are within different 17-company cohorts; they are not a single ranked list.

## Hypothesis and result

The unit-weight indicators repeatedly miss some transferable workflows, including finance and knowledge tools, and overselect some insurance/identity descriptions. This suggests dominance of broad indicators, but is not proof of the cause. We tested only a fixed weight reduction from 1.0 to 0.25, with the same text, labels, folds and classifier settings. No coefficient or label was manually assigned to a company.

Decision: soft_indicators candidate for future frozen test. No deployment or new production model fit.

## Interpretation limits

Some persistent errors may reflect preferences that public descriptions cannot explain. For example, Pathwork remains Low in the saved review despite a description of life/health underwriting capabilities. This is a prompt for understanding label criteria, not permission to change the label. Corporate applicability, existing internal solutions, geography and strategic interest must not be silently conflated. Reviewer notes are excluded from predictors.

This hypothesis was chosen after looking at the same development errors, so the result is exploratory. No statistical superiority claim; repeat ranges would not be confidence intervals. The sample is small, purposively assembled and rated by one reviewer. A fresh untouched sample is still needed after model selection.
