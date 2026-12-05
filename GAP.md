# Gap

## Demonstrated

Kang and McAuley (arXiv 1808.09781v1) show that a two-block causal self-attention model (SASRec) beats eight baselines on four datasets. On Amazon Games (31,013 users, 23,715 items, 0.3M actions) it reaches Hit@10 0.7410 and NDCG@10 0.5360 against PopRec's 0.4724 and 0.2779 (Table III). Every number in Tables III to V is computed the same way: each user's last action is ranked among itself and 100 items drawn uniformly from items the user has not rated. The comparison assumes that this sampled ranking orders models the way a ranking over the whole catalogue would.

## Reproducible here

The Games experiment runs on this CPU at the paper's data scale: the preprocessed file ships with the code under Apache 2.0, and its user, item and action counts match Table II. Training is slower than the selection estimate: about 16 s per epoch with 4 threads, so training to the paper's early-stopping rule does not fit the package budget. A 20 to 40 epoch run does. PopRec needs no training. Scoring all 23,715 items for every user is cheap, so full-catalogue metrics can be computed next to the sampled ones from the same trained model.

## Weakness

The paper reports only the 100-negative sampled metric. Uniform negatives are mostly long-tail items, which any model that has learned popularity can rank below the true item. This inflates scores for every model and can compress or stretch the gap between them, so the reported relative gains (for example 14.5% NDCG over the best non-neural baseline) may not hold under full ranking. The paper does not state or test this assumption.

## Prior work

Krichene and Rendle, "On Sampled Metrics for Item Recommendation" (KDD 2020, https://doi.org/10.1145/3394486.3403226), argue in general that sampled metrics can be inconsistent with exact metrics and can change model orderings. That paper is cited in SELECTION.md as context; its datasets and models were not read at quick depth, so whether it covers SASRec on Amazon Games is not known here. No other later work was searched (quick depth).

## Outcomes

- Useful: on the Games test users, SASRec's relative NDCG@10 gain over PopRec under full ranking differs from its gain under the paper's sampled protocol by more than the equivalence margin, with a 95% interval that excludes zero. That shows the paper's headline gain depends on its protocol.
- Tie: the difference sits inside the equivalence margin. The sampled protocol then preserves the relative gain for this pair on this dataset.
- Failure or inconclusive: the interval is wider than the margin, or the trained model does not reproduce the paper's ordering on the development slice, so the comparison says nothing about the paper's model.
