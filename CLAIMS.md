# Claims

Every sentence and number intended for the site or the email, with its evidence. Numbers come from results/primary/summary.json unless noted.

## C1

Over 27,000 users on Amazon Games, SASRec's relative NDCG@10 gain over PopRec was 1.219 under full-catalogue ranking (95% interval 1.027 to 1.439) and 0.645 under the paper's 100-negative protocol (0.624 to 0.664).

- Label: actual local execution
- Evidence: results/primary/summary.json#/primary/full_rel_gain, results/primary/summary.json#/primary/sampled_rel_gain, results/primary/summary.json#/primary/ci95_low, results/primary/summary.json#/primary/ci95_high, results/receipts/primary.json.gz
- Display values: 27,000, 10, 1.219, 95%, 1.027, 1.439, 0.645, 100, 0.624, 0.664

## C2

The difference D is 0.574 (95% interval 0.383 to 0.792), wholly above the pre-registered margin of 0.20, so the sealed protocol's verdict is supported.

- Label: locally frozen
- Evidence: results/primary/summary.json#/primary/difference, results/primary/summary.json#/verdict, PROTOCOL.md
- Display values: 0.574, 95%, 0.383, 0.792, 0.20

## C3

Under full ranking SASRec hit the true item in the top 10 for 1,440 of 27,000 users and PopRec for 554 of 27,000.

- Label: actual local execution
- Evidence: results/primary/summary.json#/full_hits
- Display values: 10, 1,440, 27,000, 554

## C4

Under the sampled protocol SASRec scored Hit@10 0.7050 and NDCG@10 0.4845 against PopRec's 0.5010 and 0.2945; the paper reports 0.7410 and 0.5360 against 0.4724 and 0.2779.

- Label: actual local execution
- Evidence: results/primary/summary.json#/sasrec_sampled_hit10, results/primary/summary.json#/poprec_sampled_hit10, BASELINE_FIDELITY.md
- Display values: 10, 0.7050, 0.4845, 0.5010, 0.2945, 0.7410, 0.5360, 0.4724, 0.2779

## C5

A first-order transition count model beat SASRec under full ranking (NDCG@10 0.0499 against 0.0262) but lost to it under sampling (0.3463 against 0.4845).

- Label: actual local execution
- Evidence: results/primary/summary.json#/transition_full_ndcg10, results/primary/summary.json#/sasrec_full_ndcg10, results/primary/summary.json#/transition_sampled_ndcg10
- Display values: 10, 0.0499, 0.0262, 0.3463, 0.4845

## C6

9.9% of sampled negatives were among the 10% most popular items, against 50.9% of test targets.

- Label: actual local execution
- Evidence: results/primary/summary.json#/mechanism_check
- Display values: 9.9%, 10%, 50.9%

## C7

An independent validator recomputed 38 of 38 quantities and rejected 5 of 5 planted corruptions.

- Label: separately implemented local validation
- Evidence: results/primary-validation.json#/checks, results/primary-validation.json#/corruption_tests
- Display values: 38, 5

## C8

A clean rerun gave identical gains, D and verdict, with per-user ranks equal for 27,000 of 27,000 users.

- Label: clean rerun
- Evidence: results/rerun.json#/matched, results/rerun.json#/values
- Display values: 27,000

## C9

Validation picked the last of four checkpoints, epoch 40, so training had not plateaued; SASRec's sampled Hit@10 is 0.0360 below the paper's.

- Label: actual local execution
- Evidence: results/primary/summary.json#/selected_epoch_by_validation, results/primary/summary.json#/history
- Display values: 40, 0.0360
