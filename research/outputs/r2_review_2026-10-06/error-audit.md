# R1 error review

The prior 47-label experiment is exploratory development work. Original labels and the trained model remain unchanged at commit `92a643fdd1855aa9743c625196fe61722457f5cd`.

Inspection suggested three issues: headlines can refer to non-financing events; sparse business descriptions leave little useful classification evidence; and relevance judgments need a consistent distinction between direct insurance use and adjacent healthcare.

Examples from the calibration review include Morgan Stanley's analyst price-target headline, TSMC's expansion headline, and unrelated aerospace or marine businesses producing false positives. Clinical care companies such as Handspring and Flourish Health illustrate the need to record the insurance-related buyer or use case. Athene illustrates why business relevance and early-stage venture eligibility need separate labels. These are qualitative hypotheses, not causal findings or automatic corrections to the original reviewer.

R2 therefore asks for five separate human entries: relevance, stage, financing evidence, recent financing and rationale. Missing information stays unknown when evidence cannot resolve the business. Form D alone does not establish a venture stage, confirmed round size or open raise.

The evaluation protocol compares frozen methods on the same new labels and reports macro F1, precision, recall, confusion matrices and ranking measures with unknown-label coverage. One reviewer means no inter-rater reliability statistic. The clarified rubric and enriched sample mean that an R1-to-R2 score increase cannot by itself establish model improvement.
