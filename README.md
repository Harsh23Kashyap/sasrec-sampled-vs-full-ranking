# SASRec under sampled and full-catalogue ranking

[Study website](https://harsh23kashyap.github.io/sasrec-sampled-vs-full-ranking/)

An independent study of Kang and McAuley, "Self-Attentive Sequential Recommendation" (ICDM 2018, arXiv 1808.09781v1), on the Amazon Games data from its Table III.

## Question

Does SASRec's relative NDCG@10 gain over PopRec stay the same when the true next item is ranked against the whole catalogue instead of against 100 sampled items, as in the paper?

## Finding

Over 27,000 users, SASRec's relative NDCG@10 gain over PopRec was 1.219 under full ranking (95% interval 1.027 to 1.439) and 0.645 under the 100-negative protocol (0.624 to 0.664). The difference D is 0.574 (0.383 to 0.792), wholly above the pre-registered margin of 0.20, so the sealed protocol's verdict is supported. Full-ranking hits are few: SASRec placed the true item in the top 10 for 1,440 of 27,000 users and PopRec for 554 of 27,000.

Control: under the sampled protocol SASRec scored Hit@10 0.7050 and NDCG@10 0.4845 against PopRec's 0.5010 and 0.2945 (paper: 0.7410 and 0.5360 against 0.4724 and 0.2779). A first-order transition count model beat SASRec under full ranking (NDCG@10 0.0499 against 0.0262) but lost under sampling (0.3463 against 0.4845). The paper did not test that model, and our SASRec was trained for 40 epochs, so this is a difference in setup.

## Reproduced, extended, applied

- Reproduced: the paper's sampled ordering on Amazon Games (SASRec above PopRec). SASRec's sampled Hit@10 is 0.0360 below the paper's.
- Extended and measured: the same models scored under full-catalogue ranking, a transition count control, and a check that 9.9% of sampled negatives fall in the 10% most popular items against 50.9% of test targets.
- Application: the site's case bench shows 12 saved users with both rankings side by side and exports a case card that a checker verifies.

## Run it

From this folder, with uv and Node installed:

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -B -m pytest -q tests
```

The data is not included. Clone https://github.com/pmixer/SASRec.pytorch into `private/code/SASRec.pytorch` at commit 26a8fa880f312c3700f8dcca5512d5854b257f4e and check the sha256 of `python/data/Video.txt` (see `environment/README.md`).

- Primary run (about 11 to 14 minutes on CPU; refuses to start if `results/primary` exists): `environment/.venv/bin/python scripts/run_primary.py`
- Validator: `validate/validate_primary.py` (writes `results/primary-validation.json` once; see `validate/README.md`)
- Rerun comparison: `environment/.venv/bin/python -B validate/compare_rerun.py results/primary <rerun>/results/primary <out.json>`
- Site: `cd website && npm ci && npm run build && npm run check && npm run preview`

## Evidence labels

Primary numbers: actual local execution under a locally frozen protocol. Recomputation: separately implemented local validation (38 of 38 checks, 5 of 5 corruptions rejected). Repeat: clean rerun (identical gains, D and verdict; per-user ranks equal for 27,000 of 27,000 users). Site: locally QA checked (39 of 39). Hosting: awaiting deployment.

## Limits

One dataset, one SASRec trained for 40 epochs (validation picked the last of four checkpoints, so training had not plateaued), one training seed, CPU only. PopRec's sampled Hit@10 on the development slice was 0.0463 above the paper, outside the 0.03 tolerance, for a reason not found. The realised half-width of the D interval is 0.204 against a 0.20 sizing target. The bootstrap treats users as independent and does not model shared items. Not run: training to the paper's early-stopping rule, popularity-matched negatives, the other three Table III datasets, other seeds.

## Licenses and credits

Our code is MIT (`LICENSE`). `src/sasrec_model.py` is Apache License 2.0 from pmixer/SASRec.pytorch. See `THIRD_PARTY_NOTICES.md` and `DATA_AND_LICENSES.md`.

Built by Harsh Kashyap. An independent study of "Self-Attentive Sequential Recommendation"; not affiliated with or endorsed by its authors.
