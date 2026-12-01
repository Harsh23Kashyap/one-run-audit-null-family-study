# src/famaudit

The study's reimplementation, written from the paper (no code from the authors' unlicensed repository).

- `pairs.py`: mechanism and null-family pairs (closed-form GDP and Laplace, exact four-atom, grid sub-sampled Gaussian)
- `tail.py`: Theorem 2 tail bound by Gauss-Legendre quadrature in log space
- `search.py`: largest rejected family parameter, its (eps, delta) conversion, and the direct exceedance test
- `simulate.py`, `cells.py`: one-run audits and the 24 evaluation settings
- `steinke.py`: Steinke et al.'s bound (published listing and the repository's window)
- `stats.py`: Wilson and Clopper-Pearson intervals, exact McNemar and one-sided binomial tests
- `analysis.py`: paired exceedance indicators and the sealed primary decision
- `runio.py`: seal check, write-once run folders and files, gzip receipts, progress log

Every file here except this README is sealed in `results/freeze.json`; do not edit them. Tests: `environment/.venv/bin/python -B -m pytest -q tests` from the package folder.
