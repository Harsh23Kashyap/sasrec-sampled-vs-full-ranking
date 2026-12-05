# Findings

Study of Kang and McAuley, "Self-Attentive Sequential Recommendation" (arXiv 1808.09781v1), Table III, Amazon Games. Question: does SASRec's relative NDCG@10 gain over PopRec stay the same when the true item is ranked against the whole catalogue instead of against 100 sampled items? Label: actual local execution, locally frozen protocol, separately implemented local validation, clean rerun.

## Primary result

Over 27,000 cohort users (drawn from the 30,629 users with a test item), SASRec's relative NDCG@10 gain over PopRec was 1.219 under full ranking (95% interval 1.027 to 1.439) and 0.645 under the paper's 100-negative protocol (0.624 to 0.664). The difference D is 0.574 (0.383 to 0.792). The whole interval is above the pre-registered margin of 0.20, so the verdict under the sealed protocol is supported: on this setup, sampling shrinks SASRec's relative advantage over PopRec by a little under half.

The full-ranking numbers rest on few hits. SASRec placed the true item in the top 10 for 1,440 of 27,000 users (Hit@10 0.0533, NDCG@10 0.0262); PopRec did so for 554 of 27,000 (Hit@10 0.0205, NDCG@10 0.0118). Both clear the pre-registered floor of 200 users.

## Control beside it

Under the sampled protocol the ordering in the paper holds: SASRec Hit@10 0.7050 and NDCG@10 0.4845 against PopRec 0.5010 and 0.2945 (paper: SASRec 0.7410 and 0.5360, PopRec 0.4724 and 0.2779).

The secondary control, a first-order transition count model that needs no training, goes the other way. Under full ranking it beats SASRec: NDCG@10 0.0499 against 0.0262, Hit@10 0.0819 against 0.0533 (2,211 of 27,000 users with a hit). Under sampling SASRec beats it: NDCG@10 0.4845 against 0.3463. SASRec's relative gain over this control is minus 0.474 under full ranking and 0.399 under sampling, a D of minus 0.873 (minus 0.906 to minus 0.839). The paper did not compare against this model, and our SASRec was trained for 40 epochs rather than to the paper's early-stopping rule, so this is a difference in setup, not a test of the paper's reported numbers.

Mechanism check: 9.9% of the sampled negatives fall in the 10% most popular items, against 50.9% of test targets. The negatives are mostly rare items, which is the mechanism the hypothesis named.

## What failed or fell short

- SASRec's sampled Hit@10 is 0.7050, 0.0360 below the paper's 0.7410. Validation chose epoch 40 of checkpoints 10, 20, 30 and 40 (development NDCG@10 0.422, 0.464, 0.488, 0.516), the last one, so training had not plateaued.
- On the 3,000-user development slice, PopRec's sampled Hit@10 was 0.5187, 0.0463 above the paper and outside the 0.03 tolerance. On the test cohort it is 0.5010, 0.0286 above. The cause was not found.
- The first equivalence margin of 0.05 could not be resolved at any available cohort size; it was raised to 0.20 before the seal.
- The realised interval half-width for D is 0.204, slightly above the 0.20 the cohort was sized for. The verdict rule depends on the interval's position, which is above the margin, so the verdict stands, but the precision target was missed by 0.004.

## Checks

- An independent validator that imports none of the study code recomputed 38 of 38 quantities from the per-user ranks and rejected 5 of 5 planted corruptions. Its own bootstrap gives a D interval of 0.381 to 0.790.
- A clean rerun of the unmodified sealed runner gave identical G_full, G_sampled, D and verdict, and a byte-identical per-user file (27,000 of 27,000 users, all 6 rank columns equal).

## Limits

One dataset (Amazon Games), one trained SASRec with a 40-epoch budget, one training seed, CPU only. PopRec counts training plus validation items, which may differ from the paper's implementation. Items recur across users and the bootstrap does not model that. Nothing here speaks to the other three datasets in Table III or to other baselines in the paper.

## Unrun

- Training to the paper's early-stopping rule (about 53 minutes or more at the measured speed).
- Popularity-matched negatives, and pre-norm against post-norm blocks.
- The same comparison on the other three datasets in Table III.
- Seeds other than training seed 1.
