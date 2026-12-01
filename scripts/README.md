# scripts

- `run_baseline.py`: baseline checks against the paper and the authors' code (`BASELINE_FIDELITY.md`)
- `dev_power_check.py`: discriminating-power check on development seeds
- `run_extension.py` with `extension_config.json`: the sealed evaluation runner; refuses to start if a sealed file changed or the output folder exists
- `report_eval.py`: writes `results/runs/eval-1.report.md` and the run receipt from the run's files (written after the seal, not sealed)

Run from the package folder, for example `environment/.venv/bin/python -B scripts/run_extension.py --out results/runs/<new name>`. `--check-only` checks the seal without running.
