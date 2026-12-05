# Baseline fidelity

Written 2026-12-01 before the baseline ran. The Verdict section is appended after the run.

## Reported

Kang and McAuley, arXiv 1808.09781v1, Table III, Amazon Games row (Hit@10 / NDCG@10, true item ranked among itself plus 100 uniformly sampled unrated items, last action held out per user):

- SASRec: 0.7410 / 0.5360
- PopRec: 0.4724 / 0.2779
- Ordering: SASRec above PopRec on both metrics, a gap of 0.2686 Hit@10 and 0.2581 NDCG@10.

The authors release code and the preprocessed data file, but no trained checkpoint, run log or per-user output for Games. So there is no released output to replay; this baseline is a short training run on a development slice.

## Ours

- Code: the model class from pmixer/SASRec.pytorch at commit 26a8fa8 (`src/sasrec_model.py`, unmodified), run with `norm_first=True` (pre-norm, as in the paper's Section III). Training loop, sampler and evaluation are rewritten in `src/recsys.py` with one seeded generator; the port's loop evaluates on test every 20 epochs, which this study does not do.
- Data: `Video.txt`, sha256 b7376fe2...4651, 31,013 users, 23,715 items, 287,107 actions; same leave-two-out split as the port.
- Settings: d = 50, n = 50, 2 blocks, 1 head, dropout 0.5, lr 0.001, batch 128, BCE with one negative per step. These match the paper's Games settings except d, which the paper tuned over {10, ..., 50}; d = 50 is the value its ablation uses.
- Development slice: 3,000 users drawn with seed 0 from the 30,629 users with at least 4 actions, scored on their validation item (second to last action). The test item is never scored at this stage.
- Training length: 20 epochs, scored on the slice after epochs 10 and 20. One epoch timed at about 16 s on this CPU (4 threads, NNPACK off), so the paper's training to convergence (early stop after 20 epochs without validation gain) does not fit the 2 hour package budget. 20 epochs is a budget cut, not a setting from the paper.
- PopRec: item counts over the training split.
- Validation targets differ from test targets, and the history is one item shorter, so validation numbers are expected to sit near, not on, the paper's test numbers.

## Tolerance

Set before the run:

1. Pass condition (ordering): SASRec above PopRec on both sampled Hit@10 and sampled NDCG@10 on the slice, with the paired bootstrap 95% interval of the per-user NDCG@10 difference above 0.
2. PopRec magnitude: sampled Hit@10 within 0.03 of 0.4724. PopRec has no training, so a larger gap points at a protocol mismatch.
3. SASRec magnitude: sampled Hit@10 within 0.06 of 0.7410. A shortfall beyond this, with the ordering intact, is recorded as a discrepancy caused by the 20-epoch budget and does not block the study, because the study's question is about the evaluation protocol, not the absolute score.

## Verdict

Filled 2026-12-01 after the run (actual local execution). Command: `cd toolkit && python3 -m prt heavy -- environment/.venv/bin/python scripts/baseline_dev.py` (absolute paths). Outputs in `results/baseline-dev/` (history, progress, per-user ranks, summary) and the console log `results/baseline-dev.log`. This run was not wrapped in a gzip receipt; the primary runner is.

Training took 596 s for 20 epochs (19.7 to 48.6 s per epoch; other packages shared the CPU). Validation selected epoch 20 over epoch 10.

| Measure (3,000 users, validation item) | SASRec | PopRec | Paper (test item) |
|---|---|---|---|
| Sampled Hit@10 | 0.7030 | 0.5187 | 0.7410 / 0.4724 |
| Sampled NDCG@10 | 0.4639 | 0.3066 | 0.5360 / 0.2779 |
| Full-ranking Hit@10 | 0.0423 | 0.0200 | not reported |
| Full-ranking NDCG@10 | 0.0189 | 0.0097 | not reported |

1. Ordering: pass. SASRec is above PopRec on both sampled metrics; paired per-user sampled NDCG@10 difference 0.1573, bootstrap 95% interval 0.1456 to 0.1694 (2,000 resamples).
2. PopRec magnitude: outside tolerance. Sampled Hit@10 0.5187 is 0.0463 above 0.4724, beyond the 0.03 set beforehand. Not resolved at this stage. Two candidate causes, neither tested: validation targets may be more popular than test targets, and the paper's PopRec counts may be taken over a different span of the data. The primary run reports PopRec's sampled Hit@10 on test items so the gap can be rechecked there.
3. SASRec magnitude: within tolerance. Sampled Hit@10 0.7030 is 0.0380 below 0.7410; NDCG@10 is 0.0721 below 0.5360, which fits a 20-epoch run.

Decision: the paper's ordering is reproduced on the development slice, so the study proceeds. The PopRec discrepancy is carried into PROTOCOL.md as a stated limitation, because the primary endpoint uses PopRec as its reference.
