# FEASIBILITY: study-002

Checked 2026-12-01 on the laptop that will run the study.

## Tools

| Tool | Version | Source |
|---|---|---|
| macOS | 26.7.3, Apple M4 Pro | `sw_vers`, `sysctl` |
| uv | 0.11.31 (Homebrew) | `uv --version` |
| CPython | 3.13.14 (Homebrew) | `environment/.python-version` pins 3.13 |
| numpy | 2.5.5 | `environment/uv.lock` |
| scipy | 1.18.1 | `environment/uv.lock` |
| pytest | 9.2.0 (with iniconfig 2.3.1, packaging 26.4, pluggy 1.7.0, pygments 2.21.0) | `environment/uv.lock` |

No GPU, no model files, no datasets, no paid service. Every audit uses synthetic canary bits.

## Install commands used

```
cd projects/study-002/environment
UV_CACHE_DIR=<root>/cache/uv uv lock --offline      # resolved 9 packages from the shared cache
UV_CACHE_DIR=<root>/cache/uv uv sync --offline --frozen   # 7 packages installed in 0.8 s; .venv is 106 MB
```

## Lockfiles and pinned inputs

| Item | Pin |
|---|---|
| `environment/uv.lock` | sha256 5fd58202a4621a80c993afe48e47824a68d8651c42d401d125da9321521e953c |
| `environment/pyproject.toml` | sha256 75d26fddcdbbbdf5f0a6750da850e7d65980e630f890b988c5328adaed21237c |
| Paper PDF, arXiv 2509.08704v2 (private copy) | sha256 1a8e116e5ed714c7255b0af39a976e6d4bada60f70072148405823131bc46f3b |
| Authors' repository (private, no license) | commit 4d0a20a22163d8653b4331b1aa310900a8bb1768 |
| Steinke et al. arXiv 2305.08846v1 source (private, for the baseline listing) | sha256 415dbb2dd090e8e47e2dccdcd1d21563ed6e7cdb897ad57b3edaa04ce8538b58 |
| Mahloujifar et al. arXiv 2410.22235v1 PDF (private, novelty check) | sha256 3679b5b4b23073578af1e0fa7f384691bb144c127e987338ba5e751b58c6cccc |

Public code (`src/famaudit/`, `scripts/`, `tests/`) is written from the papers and imports nothing from the authors' repository. Only `private/crosscheck/crosscheck_authors.py` imports it.

## Preflight results

- Unit tests: 28 passed in 5.15 s (`environment/.venv/bin/python -m pytest -q tests`).
- A test found a leak in our first Laplace simulator: computing the score as |y| - |y - m| rounds differently for the two values of the secret bit, so the top-r release sorted on rounding errors and the released error rate fell from 0.31 to 0.28. The score is now clip(2y - m, -m, m), which is the same function in exact arithmetic and exact at the atoms; `tests/test_tail_and_search.py` checks it.
- Baseline dev slice: 8.0 s wall, exit 0 (`results/baseline/run-1.receipt.json.gz`).
- Discriminating-power check: 17.7 s wall (`results/dev/power-1.log`). Measured cost: 200 audits at n = 10^3 with 3 families and 2 Steinke variants took 5.3 s; 10 audits at n = 10^5 took 3.4 s, almost all in the bound for each distinct error count.
- Evaluation cost estimate (not measured): 24 cells of 1,000 audits. The five n = 10^5 cells should see about 300 to 450 distinct error counts each at about 0.33 s per count, so about 2 to 3 minutes per cell; the whole run should take roughly 20 to 30 minutes of one CPU core. It goes through `prt heavy`.
- Disk: package working data under 120 MB (mostly the virtual environment); the evaluation run should add under 50 MB.
