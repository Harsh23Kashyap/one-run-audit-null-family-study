# tests

34 pytest tests for `src/famaudit` and the runner: pairs against closed forms, the tail bound, the family search, Steinke et al.'s bound, and the runner's refusal rules. All files are sealed in `results/freeze.json`.

From the package folder: `environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests` (expected `34 passed`).
