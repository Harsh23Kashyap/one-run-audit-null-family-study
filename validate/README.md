# validate

Separate checks that import nothing from `src/` or `scripts/`.

- `validate_eval.py`: recomputes every count, true eps and prediction of a run from its raw records with its own numerics, and rejects 11 planted corruptions. `--run results/runs/eval-1` prints `936 of 936 checks ok; corruption tests rejected 11 of 11`. Its record is `results/eval-1-validation.json`; `--out` writes a new record and never overwrites one.
- `compare_rerun.py`: compares two run folders (every u exact, every float within 1e-9, timings excluded). `--a results/runs/eval-1 --b results/runs/rerun-1` prints the comparison; `--out` writes a new record.

Run with the study environment: `environment/.venv/bin/python -B validate/<script> ...` from the package folder.
