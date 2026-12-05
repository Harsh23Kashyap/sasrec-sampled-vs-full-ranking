# Feasibility

Checked 2026-12-01 on an Apple M4 Pro laptop (14 cores, CPU only).

## Tools

- uv 0.11.31 (Homebrew), Python 3.12.13 (uv managed).
- torch 2.15.0, numpy 2.3.5, pytest 8.3.3, pinned in `environment/pyproject.toml` and locked in `environment/uv.lock`.
- Install command used: `cd environment && uv sync` (3.1 s, wheels from the local uv cache).

## Inputs

| Input | Pin | sha256 |
|---|---|---|
| pmixer/SASRec.pytorch | commit 26a8fa880f312c3700f8dcca5512d5854b257f4e, Apache 2.0 | n/a (git commit) |
| `python/data/Video.txt` (Amazon Games) | same commit | b7376fe24430743f411dc7f567285657b2adb3f74361cc7ba0aee94f3024b651 |
| `src/sasrec_model.py` | copy of `python/model.py` at that commit plus a 3-line notice | hashed in the seal |

## Preflight

- `pytest -q tests`: 8 of 8 passed, including a check that the split has 31,013 users, 23,715 items and 287,107 actions (Table II).
- Timing (actual local execution, one epoch, batch 128, n = 50, d = 50): 50.2 s with NNPACK on and the default 10 threads. With NNPACK off, timed over 10 steps and scaled to 243 steps: 20.9 s at 1 thread, 16.0 s at 4 threads, 24.7 s at 8 threads. The profiler put about 64% of step time in NNPACK's kernel-1 convolution.
- The selection stage estimated "a few seconds per epoch". The measured 16 s per epoch means 200 epochs would take about 53 minutes, which does not fit the package budget. Training is capped at 20 epochs on the development slice and 40 epochs in the primary run (about 11 minutes plus scoring), selected by validation.
- Full-catalogue scoring is one matrix product of users by 23,716 item embeddings; ranking all items for 3,000 users is part of the baseline run time recorded in BASELINE_FIDELITY.md.

## Risks

- 40 epochs may stop before SASRec converges, which would lower its absolute score. The study's endpoint is a relative gain between two protocols on the same trained model, so an undertrained model changes the magnitude being compared, and the fidelity check records how far it sits from Table III.
- The heavy-job queue is shared across packages, so wall-clock start time can be delayed.
