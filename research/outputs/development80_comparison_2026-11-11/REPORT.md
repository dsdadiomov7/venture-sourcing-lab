# D13 review and development experiment — November 11, 2026

All 12 answers validated against the original review packet. Capability fit and Unum priority agree on every record: five High, two Medium, five Low. All submitted wording and ratings are preserved. The agreement is limited to this targeted sample and does not justify combining the two targets generally.

High: Cocoon, Noyo, EvolutionIQ, Tilt, Sparrow.
Medium: Vanta, Tennr.
Low: Tractable, Abridge, Akur8, Anterior, Ramp.

Reviewer notes suggest procurement as a possible use for Vanta and claims for Tennr. These are hypotheses, not verified vendor capabilities. Five High companies were already familiar to the reviewer, a useful context and a selection limitation. Funding stage and investment availability are separate from these capability judgments.

## Comparison

Added 12 development examples to the existing 68 operating companies, giving 80: 28 High, 23 Medium and 29 Low. Kept fund-interest examples separate and did not use H12 or other historical tests. Only sourced descriptions entered features, never reviewer notes or company names.

Three methods used the same five repetitions of four-fold cross-validation: 60 training companies and 20 validation companies per fold. Vocabulary and IDF were fit only on each training fold. The new model used seven fixed quarter-weight indicators for leave, benefits workflows, life/disability, property/casualty, provider, health-plan and document workflows. These were features learned by the classifier, not automatic exclusion rules. No weight or threshold search was performed.

| Method | Macro F1 | Binary precision | Binary recall | Precision@10 | NDCG@10 |
|---|---:|---:|---:|---:|---:|
| TF-IDF baseline | 0.583 | 75.7% | 78.8% | 81.0% | 0.872 |
| Previous quarter-weight refinement | 0.623 | 80.3% | 82.7% | 81.5% | 0.876 |
| New workflow indicators | 0.605 | 78.8% | 78.8% | 83.0% | 0.863 |

Classification metrics average the five complete out-of-fold runs. Ranking metrics average the 20 validation folds, each a pool of 20 companies. Medium/High count as relevant; NDCG uses linear gains 0/1/3 and expected credit for ties. Precision@10 here is not live-feed precision, and repeated folds are not independent samples.

The new method failed the advance rule: mean macro F1 AND NDCG@10 had to exceed both comparators. It increased top-ten relevant count slightly but ordered graded relevance worse. No model was deployed or promoted. This is development evidence, not proof that the previous refinement will generalize: it failed the preserved H12 test.

## What remains difficult

All methods correctly labeled Cocoon, Noyo, Tilt and Sparrow High in all five out-of-fold predictions. All correctly labeled Akur8 Low. Yet all missed Anterior, Ramp, Vanta and Tennr in every repetition; the two indicator models also missed Tractable in all five. These results suggest the problem is not solved by adding sector flags. The Medium boundary and distinctions between health-plan, insurer and provider workflows need closer attention. No submitted labels were changed to fit a model.

The next useful analysis is an audit of earlier development labels and the evidence supporting these workflow distinctions, followed by a documented contextual approach. Avoid another broad review round or adding increasingly specific rules just to fix these examples. Preserve H12 as historical and use new company-disjoint data for any future independent evaluation.

## Limitations and reproducibility

This is adaptive development: H12 errors and D13 labels informed the hypothesis. D13 was purposively selected, and legacy labels may mix capability with strategic priorities. Changes in population and folds prevent comparing these scores directly with earlier 68-company averages as a measured improvement. The model is a lightweight TF-IDF/logistic-regression classifier; no LLM weights were fine-tuned.

Setup and labels were saved before training in commit f87c281d592e0292448841c8bd92fd75b5d636b5. The first 60 fits produced 1,200 saved out-of-fold predictions. Metrics serialization then failed on NumPy integer types; finalization computed metrics from those preserved predictions without refitting. Independent checks verified all 60 fold/method groups, 45 classification summaries, 60 ranking summaries, probability sums, fold membership and source hashes. See predictions.json, metrics.json, error-audit.json, decision.json and verification.json. Website, funding collector and H12 results unchanged.
