# Ideas

## Candidates

1. Sampled versus full ranking. Score the same trained SASRec and PopRec under the paper's 100-uniform-negative protocol and under a ranking over all 23,715 items, and compare SASRec's relative gain under each. Cost: one training run plus cheap scoring.
2. Popularity-matched negatives. Replace uniform negatives with negatives drawn in proportion to item popularity, which removes the easy long-tail items. Predicts that PopRec loses most of its sampled score. Cost: scoring only.
3. A stronger equally informed control. Add a last-item transition count model (an untrained first-order Markov chain) and check whether SASRec's lead over it survives full ranking. Cost: scoring only.
4. Pre-norm versus post-norm. The paper uses pre-norm; the PyTorch port defaults to post-norm. Measure whether the choice moves Games NDCG@10. Cost: a second training run, which the budget does not allow.

## Novelty check

Not searched (quick depth). The closest paper already met in the reading is Krichene and Rendle, "On Sampled Metrics for Item Recommendation", KDD 2020 (https://doi.org/10.1145/3394486.3403226), which studies sampled metrics in general. Candidate 1 is a targeted measurement on one published result, not a new method; its value is the per-paper number, and it may overlap with that work or with later SASRec re-evaluations that were not searched.

## Chosen hypothesis

Candidate 1, with candidate 3 as a secondary measure.

Mechanism: uniform negatives are dominated by rarely bought items. PopRec ranks the true item above them whenever the true item is moderately popular, so its sampled score is high, while under full ranking it must beat the roughly 10 most popular unrated items, which it rarely does. SASRec's score depends less on popularity alone. So the sampled protocol should raise PopRec's NDCG@10 proportionally more than SASRec's.

Hypothesis: on the Games test users, SASRec's relative NDCG@10 gain over PopRec is larger under full ranking than under the paper's sampled protocol.

Outcomes that can be told apart:

- Supported: the full-ranking gain minus the sampled gain is positive and its paired bootstrap 95% interval lies above the equivalence margin.
- Reversed: the difference is negative with the interval below minus the margin.
- Tie: the interval lies inside plus or minus the margin.
- Inconclusive: the interval crosses a margin boundary.

Mechanism check: the share of sampled negatives that fall in the 10% most popular items, against the share of test targets that do. If negatives are not mostly less popular than targets, the mechanism above is wrong even if the endpoint moves.
