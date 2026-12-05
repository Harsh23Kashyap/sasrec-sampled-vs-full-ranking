# scripts

- `baseline_dev.py`: the pre-seal baseline on the 3,000-user development slice (validation items only).
- `run_primary.py`: the sealed primary run. It checks the seal, refuses to start if `results/primary` exists, trains SASRec for 40 epochs on CPU, selects the checkpoint on the development slice and scores the 27,000-user cohort under both protocols. It took 684 s here inside the runner.

Run either through `prt heavy` from the toolkit, with the locked Python in `environment/.venv`.
