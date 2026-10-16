# H8 interpretation

The frozen classifier retrieved 3 of 4 relevant companies among 22 scorable, known-label records: precision 33.3%, recall 75.0%, F1 46.2%. It flagged 9 companies: 3 relevant and 6 irrelevant. Top-five precision was 40% (2/5). Including missing descriptions, it retrieved 3 of all 6 reviewer positives (50%).

Both keyword methods flagged zero companies at their frozen thresholds, so their recall and F1 are zero. Precision is mathematically undefined when nothing is flagged; metrics.json and the report use the inherited zero_division=0 reporting convention. Zero is not an observed 0%-correct set of positive predictions. Rank metrics can still be nonzero because they order scores independently of the classification threshold, with fractional credit for ties.

The classifier exceeds the fixed keyword methods and always-review comparator on F1 in this sample, but this small test does not establish a statistically reliable population advantage. Its false positives still outnumber its true positives. The development keyword result did not generalize to this sample at its fixed threshold. Differences in source mix, prevalence and description wording limit direct comparisons with D7 development scores.

Eight missing descriptions caused abstention: seven SEC and one news. Two of these received Medium human ratings. Their reviewer-supplied descriptions are retained only as notes; identity/product claims have not been verified or inserted into model inputs. Two Unknown human labels remain outside judged denominators. Funding eligibility was not evaluated.

No model was trained, no threshold changed, and no website was deployed. Labels were committed before scoring. All older protected input hashes were checked. Independent confusion-count arithmetic and output hashes were verified. Run research/scripts/evaluate_h8.py in a clean checkout with existing development dependencies to reproduce; the script refuses to overwrite existing results.

Next: synthesize the completed experiments, data-quality limitations and practical lessons for the capstone. No additional review batch is automatically required.
