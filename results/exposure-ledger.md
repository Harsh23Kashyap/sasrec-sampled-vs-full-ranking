# Exposure ledger

Every time a held-out target was scored before the seal.

| Date | Stage | Split scored | Users | What was looked at |
|---|---|---|---|---|
| 2026-12-01 | Timing (1 epoch, no scoring) | none | 0 | Training loss and seconds per epoch only |
| 2026-12-01 | Baseline, development slice | validation item (second to last action) | 3,000 of 30,629 eligible | Sampled and full-ranking Hit@10 and NDCG@10 for SASRec and PopRec; per-user NDCG differences for the power check |

The test item (last action) of any user was not scored before the seal. The data loader reads test items into memory to build the split; no code path before the seal ranks them.
