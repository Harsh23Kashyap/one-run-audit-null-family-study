# Exposure ledger: study-002

Every computation that saw simulated audits or model outputs before the seal, in order. Evaluation seeds (base 20261201) were not used by any entry.

| Id | When (IST, 2026-12-01) | What ran | Seeds or inputs seen | What it informed |
|---|---|---|---|---|
| D1 | 00:51 to 00:53 | Implementation check: GDP and four-atom bounds for the repository's printed input u = 3,641, r = 25,000, n = 10^5, delta = 1e-5; closed-form GDP eps values; GDP and Laplace closed forms against grids | printed input only, no simulation | code correctness; ran before BASELINE_FIDELITY.md Tolerance was written |
| D2 | 00:53 | Exact predictions (`results/dev/predictions-dev1.txt`): exceedance probability and the bound at the rounded expected error count for 5 mechanisms x 3 families x 4 values of n | none (analytic, Theorem 2 equality) | choice of mechanisms, families, n grid and the primary cell |
| D3 | 01:05 to 01:10 | Unit-test Monte Carlo (`tests/`), n = 200, r = 40 | test seed base 99 | found and fixed the floating-point leak in the Laplace score (FEASIBILITY.md) |
| D4 | 01:11 | Discriminating-power check (`scripts/dev_power_check.py`, `results/dev/power-1/`) | dev seed base 7, cell indices 100 to 103: 200 audits of Laplace m = 0.8 at n = 10^3 (the primary cell's setting), 200 of RR (3.2, 1e-2) at n = 10^3, 20 of the Gaussian mechanism mu = 1 at n = 10^4, 10 of Laplace m = 0.8 at n = 10^5 | showed the design resolves the primary endpoint and the paper's ordering; cost per cell |
| D5 | 01:12 | Baseline dev slice (`scripts/run_baseline.py`, `results/baseline/run-1/`) | dev seed base 7, cell indices 0 to 12: 5 audits per cell of 0.8-GDP and RR (3.2, 1e-2) at n = 10^2, 10^3, 10^4 | BASELINE_FIDELITY.md Verdict |
| D6 | 01:13 | Private cross-check of D5 inputs with the authors' code (`private/crosscheck/`) | the u values of D5 | T1 and T2 |
| D7 | 01:14 | Expected-u bounds for 0.8-GDP at n = 10^2 to 10^6 (`results/dev/baseline-verdict-checks.txt`) | none (analytic) | T3 discussion |

Queue note: D5 was first submitted through `prt heavy` at 00:55:44 and waited behind other packages' jobs for 16 minutes without starting. It was cancelled at 01:12:01 before it ran and run directly at 01:12, because its measured class of work (D4: 17.7 s wall time) is far below the heavy threshold. The evaluation run is heavier and must go through `prt heavy`.

Code note: after D4 and D5, two unused constants (`FAMILIES` in `src/famaudit/pairs.py`, `MECHANISMS` in `src/famaudit/simulate.py`) were deleted, and `primary_decision` gained the rule that a simulated count outside the predicted 99 percent interval is inconclusive (D4's printed decisions predate that rule; both D4 counts were inside their intervals). No other function used by D4 or D5 changed. The receipts of D4 and D5 therefore describe the earlier versions of those files.

After the seal, any new look at simulated audits goes in this file with the run directory it produced.

## After the seal

| Id | When (IST, 2026-12-01) | What ran | Seeds or inputs seen | What it produced |
|---|---|---|---|---|
| E1 | queued 01:24:19, ran 01:28:46 to 01:34:33, exit 0 | Evaluation run, the exact command in PROTOCOL.md (Methods), through `prt heavy`; console captured with noclobber to `results/runs/eval-1.console.log` | evaluation seed base 20261201, cell indices 0 to 23, 1,000 audits each (24,000 audits) | `results/runs/eval-1/` (24 cell records, 24 receipts, `progress.jsonl`, `primary.json`, `summary.json`) |
| E1r | 01:35 | `scripts/report_eval.py --run results/runs/eval-1` (written after the seal, not sealed); reads E1's files, the sealed config, PROTOCOL.md and the seal | E1's stored error counts and records; no new audits | `results/runs/eval-1.report.md`, `eval-1.report.json`, run-level receipt `eval-1.receipt.json.gz` |
| V1 | about 01:50 to 01:55 | `validate/validate_eval.py --run results/runs/eval-1 --out results/eval-1-validation.json` (separate validator, imports no producer code), run directly: about 62 s of CPU | E1's stored records and receipts; no new audits | `results/eval-1-validation.json` |
| E2 | queued 01:43:58, ran 02:42:39 to 02:48:30, exit 0 | Clean rerun of the sealed runner with a fresh venv (`environment/clean/.venv`, `uv sync --frozen --no-cache`) and bytecode caches off, through `prt heavy`; console in `results/runs/rerun-1.console.log` | the same evaluation seeds as E1 (base 20261201, cells 0 to 23, 24,000 audits) | `results/runs/rerun-1/` (51 files), compared with E1 by `validate/compare_rerun.py` into `results/rerun.json`: 0 differences |

No sealed file changed: `prt check-seal` passed before E1 and after E1r. No cell failed, so there is no amendment and no second run directory.

E2 is a clean rerun of the unchanged sealed command with the same seeds, not a correction: it is not an amendment, and `results/runs/eval-1/` stays the run of record.
