# Protocol: does the sampled metric change SASRec's relative gain over PopRec?

## Status at registration

UNRUN; locally frozen on 2026-12-01 by `prt seal`. Before the seal only the development slice (validation items of 3,000 users) was scored; see `results/exposure-ledger.md`. No test item was ranked.

## Question

Kang and McAuley (arXiv 1808.09781v1, Table III) report SASRec's gain over PopRec on Amazon Games using a ranking of the true item against 100 uniformly sampled unrated items. Is SASRec's relative NDCG@10 gain over PopRec the same when the true item is ranked against every unrated item in the catalogue?

## Hypothesis

SASRec's relative NDCG@10 gain over PopRec is larger under full ranking than under the paper's sampled protocol. Mechanism: uniform negatives are mostly rarely bought items, which PopRec beats easily, so sampling raises PopRec's score proportionally more than SASRec's.

## Data

`Video.txt` from pmixer/SASRec.pytorch at commit 26a8fa8 (sha256 b7376fe24430743f411dc7f567285657b2adb3f74361cc7ba0aee94f3024b651): 31,013 users, 23,715 items, 287,107 actions, matching Table II. Split per user as in the paper and the port: last action is test, second to last is validation, the rest is training; users with fewer than 4 actions have no held-out items (384 users).

## Evaluation cohort

Rule fixed now: 27,000 users drawn without replacement, seed 11, from the 30,629 users that have a test item (`cohort()` in `scripts/run_primary.py`). Each user's test item is ranked given the training items plus the validation item. The development slice (3,000 users, seed 0, validation items only) was used before the seal for the baseline and the power check below; it may overlap the cohort in users but never in scored items.

Size: on the development slice the bootstrap standard deviation of the primary endpoint was 0.3060 at 3,000 users. The precision floor is a 95% interval half-width of at most 0.20, which needs 1.96 x 0.3060 x sqrt(3,000 / n) <= 0.20, so n >= 26,983. 27,000 is the smallest round size that clears it; the full 30,629 would give 0.188.

Design change made at this check: the first draft used an equivalence margin of 0.05, which no cohort available here can resolve (half-width 0.188 even with all 30,629 users). The margin was raised to 0.20 and the cohort fixed at 27,000 before the seal.

## Methods

- SASRec: `src/sasrec_model.py` (the port's model class, unmodified), pre-norm (`norm_first=True`), d = 50, n = 50, 2 blocks, 1 head, dropout 0.5, Adam lr 0.001 betas (0.9, 0.98), batch 128, BCE with one sampled negative per position, training seed 1. 40 epochs; after epochs 10, 20, 30 and 40 the model is scored on the development slice's validation items with the sampled protocol, and the epoch with the highest sampled NDCG@10 is kept. Test items play no part in selection.
- Sampled protocol: for each cohort user, 100 negatives drawn uniformly (seed 12) from items not in the user's training items, shared by all models.
- Full protocol: the true item ranked against every item not in the user's input history.
- Ties in score count as half a rank. Hit@10 is rank < 10; NDCG@10 is 1 / log2(rank + 2) when rank < 10, else 0.

## Control

PopRec, item counts over training plus validation items, as in the paper's Table III. Secondary control (stronger and equally informed, since it sees the same histories and needs no training): a first-order transition count model scoring each item by how often it followed the user's last item in other users' histories, with popularity as a tie-breaker.

## Primary endpoint

D = G_full minus G_sampled, where G = mean NDCG@10 of SASRec divided by mean NDCG@10 of PopRec, minus 1, over the 27,000 cohort users. Numerical target: D > 0.20 with the 95% interval above 0.20. The development slice gave D = 0.436 (interval minus 0.029 to 1.110 at 3,000 users), which is a pre-seal estimate, not a result.

## Analysis plan

- Independent unit: the user. One test item per user, so no clustering below the user. Items recur across users; this is not modelled.
- Interval: paired bootstrap over users, 2,000 resamples, seed 13, percentile 95% interval for G_full, G_sampled and D.
- Equivalence margin: 0.20 on D. Supported if the interval lies above 0.20; reversed if below minus 0.20; tie if inside minus 0.20 to 0.20; inconclusive otherwise.
- Minimum detectable effect: with half-width about 0.20, a true D of about 0.40 is the smallest that lands fully above the margin with typical draws.
- Discordant-pair floor: the full-ranking ratio rests on few hits (about 2% of users for PopRec on the slice). If fewer than 200 cohort users have a full-ranking hit for SASRec or for PopRec, the result is reported as inconclusive regardless of the interval.
- Seeds: training 1, cohort 11, negatives 12, bootstrap 13, development slice 0 and 100. One training run.
- Mechanism check: the share of sampled negatives among the 10% most popular items, against the share of test targets among them. The mechanism is supported only if the negatives' share is lower.

## Secondary measures

- Absolute sampled and full Hit@10 and NDCG@10 for all three models.
- PopRec sampled Hit@10 on test items against the paper's 0.4724 (the development slice was 0.0463 above it).
- The same D for SASRec against the transition model.

## Costs

One training run of 40 epochs at 20 to 49 s per epoch measured with a shared CPU (13 to 33 minutes), plus scoring 27,000 users with three models. Run through `prt heavy`. Runner timeout 3,600 s.

## Rerun tolerance

A clean rerun with the same seeds uses the same sampled negatives and cohort, but multi-threaded CPU training is not guaranteed to be bit-identical, so ranks may differ slightly. If ranks differ, the rerun passes when G_full, G_sampled and D each fall within 0.05 of the first run and the verdict label is the same.

## Failure handling

- The runner refuses to start if the seal check fails or `results/primary/` exists. A failed run keeps its directory and receipt; a fix is written as `AMENDMENT-1.md` and runs into a new directory.
- If SASRec's sampled NDCG@10 on the cohort is below PopRec's, the run is reported as a failure to reproduce the paper's ordering and the endpoint is not interpreted.
- Timeout: reported as unrun with the receipt, not retried with changed settings without an amendment.

## Validation scope

This tests one dataset (Amazon Games), one trained SASRec with a 40-epoch budget rather than the paper's early stopping, and one reference model. It says nothing about the other three datasets in Table III, about other baselines, or about full convergence. The PopRec discrepancy seen on the development slice limits how closely our PopRec matches the paper's.

## Unrun

- The primary run: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_primary.py`
- Training to the paper's early-stopping rule (about 53 minutes or more at the measured speed); not planned.
- Popularity-matched negatives and the pre-norm versus post-norm comparison (IDEAS.md candidates 2 and 4); not planned.
