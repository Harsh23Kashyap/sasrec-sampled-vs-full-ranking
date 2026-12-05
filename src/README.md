# src

- `recsys.py`: data split, the evaluation cohort, PopRec, the transition count control, sampled and full-catalogue ranking, Hit@10 and NDCG@10. Written for this study.
- `sasrec_model.py`: the SASRec model class copied from https://github.com/pmixer/SASRec.pytorch at commit 26a8fa880f312c3700f8dcca5512d5854b257f4e, Apache License 2.0 (`LICENSE-SASRec.pytorch`). Unmodified except for a header.

Both files are sealed in `results/freeze.json`; `prt check-seal` fails if either changes.
