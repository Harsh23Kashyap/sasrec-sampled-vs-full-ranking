# validate

Neither script imports `src/` or `scripts/`.

- `validate_primary.py`: recomputes every metric, gain and D from `results/primary/per_user.jsonl` and `Video.txt`, checks hashes and the verdict rule, and runs 5 planted corruptions. It writes `results/primary-validation.json` in exclusive mode, so to run it again use a copy of the package (see `codex-tasks.json`).
- `compare_rerun.py <first> <rerun> <out>`: applies the rerun tolerance in PROTOCOL.md to two result folders and prints the record; it also checks that 2 planted changes are rejected.
