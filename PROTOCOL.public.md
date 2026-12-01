# PROTOCOL: does the null family decide whether a one-run audit's eps is sound?

Package study-002. Paper: Xiang, Wang, Xiao, Tian, Wang, "Tight Privacy Audit in One Run", arXiv 2509.08704v2.

## Status at registration

UNRUN; locally frozen. Written and sealed on 2026-12-01 before any evaluation seed was used. The development computations that came before the seal are listed in `results/exposure-ledger.md` (D1 to D7). The seal (`results/freeze.json`) covers this file, the runner, its configuration, the code it imports, the tests and the lockfiles.

## Question

When a one-run audit converts its strongest rejected null to (eps, delta) through the null family's own trade-off curve (the paper's Appendix A), how often is the reported eps above the audited mechanism's true eps when the mechanism is not in that family, and how does that compare with the family-free (eps, delta) null on the same audits?

## Hypothesis

The GDP conversion extrapolates the released guesses' error rate along a Gaussian trade-off curve, whose privacy loss is unbounded. For a mechanism with bounded privacy loss, the Laplace mechanism Lap(0, 1) vs Lap(0.8, 1) (|L| <= 0.8), that extrapolation at delta = 1e-5 lands above the true eps. Prediction for n = 1,000 canaries and r = 200 released guesses at 95 percent confidence: the GDP-family audit reports an eps above the true eps (0.79998) in more than 5 percent of independent audits, with an exact prediction of 0.874; the family-free four-atom null on the same audits does so in at most about 5 percent, with an exact prediction of 0.037. Both predictions come from Theorem 2, which is an equality for independent channels with the likelihood-ratio guess (`results/dev/predictions-dev1.txt`).

## Data

No external data. Every audit is simulated: n secret bits b_i ~ Bernoulli(1/2), one output per canary from the mechanism, and the auditor's guesses. Mechanisms and their true eps at the reporting delta (computed by `famaudit.pairs`):

| Mechanism | Parameters | Reporting delta | True eps |
|---|---|---|---|
| Laplace, P = Lap(0, 1), Q = Lap(m, 1) | m = 0.8 | 1e-5 | 0.79998 (closed form m + 2 log(1 - delta)) |
| Randomized response with a delta leak (paper's Figure 7) | eps = 3.2, delta = 1e-2 | 1e-2 | 3.2 |
| Randomized response with a delta leak | eps = 3.2, delta = 1e-4 | 1e-4 | 3.2 |
| Gaussian, P = N(0, 1), Q = N(mu, 1) | mu = 1 | 1e-5 | 4.37718 (closed form) |
| Sub-sampled Gaussian, Q = (1 - q) N(0, 1) + q N(mu, 1) | mu = 0.8, q = 0.5 | 1e-5 | 2.59881 (400,000-point grid) |

## Evaluation cohort

Fixed now: the 24 cells in `scripts/extension_config.json`, in file order, with 1,000 audits each. Audit i of cell k uses `numpy.random.default_rng(SeedSequence([20261201, k, i]))`. Cell 0 is the primary cell `P-laplace0.8-n1000`. Cells cover the five mechanisms at n = 10^2, 10^3, 10^4, 10^5 with r = n/5 and the score rule, plus the balanced rule for the Gaussian and sub-sampled Gaussian mechanisms at n = 10^3 and 10^4. No cell, seed or audit is dropped after the run.

Development slice used before the seal: dev seed base 7 (ledger D4 and D5, at most 200 audits per setting, including 200 audits of the primary cell's setting) and test seed base 99 (unit tests). None of these audits enter the evaluation.

## Methods

- Audit, score rule (the paper's special case): guess each bit by the sign of log dQ/dP, release the r guesses with the largest |log dQ/dP|, ties broken by an independent uniform key. u = wrong guesses among the released r.
- Audit, balanced rule (the paper's general case, after Steinke et al.): guess 0 for the r/2 smallest raw outputs and 1 for the r/2 largest. Gaussian and sub-sampled Gaussian only.
- Tail bound: Theorem 2, P[T <= u] = integral of Beta(n - r, r + 1)(w) BinCDF(u; r, gammabar(w)) dw, by 400-node Gauss-Legendre quadrature on the Beta mean plus or minus 12 standard deviations, in log space (`famaudit.tail`).
- Null families: GDP (closed-form gammabar and delta(eps)), four-atom (eps, delta) at the reporting delta (exact atoms), Laplace (closed form). Reported eps: bisection (50 steps) for the largest family parameter with p-value below 0.05, converted to (eps, delta) at the reporting delta by the family's own curve (Algorithm 2 in closed form).
- Exceedance: the reported eps is above the true eps exactly when the null at the parameter whose conversion equals the true eps is rejected; this is computed directly with one p-value (`famaudit.search.exceeds`), so it carries no bisection error.
- Exact prediction per cell and family (score rule only): P[T <= u_crit] under the true mechanism, with u_crit the largest u that exceeds.
- Steinke et al. on the same audits: their published listing (pmf window v-1, ..., v-i) and the authors' repository variant (window v, ..., v-i+1), m = n, v = r - u.
- Runner: `scripts/run_extension.py` refuses to start if any sealed file changed, if the seal does not cover the code it runs, or if the output directory exists. It writes one JSON record and one gzip receipt per cell, progress in JSONL, `primary.json` and `summary.json`.
- Command, through the shared heavy-job lock, no network, no credentials:

```
cd <research-root>/toolkit && python3 -m prt heavy -- /usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)' /usr/bin/env -i HOME=/tmp PATH=/usr/bin:/bin PYTHONDONTWRITEBYTECODE=1 <research-root>/projects/study-002/environment/.venv/bin/python <research-root>/projects/study-002/scripts/run_extension.py --out results/runs/eval-1
```

## Control

The family-free four-atom (eps, delta) null at the reporting delta, evaluated on the same audits with the same (u, r, n, delta) and the same Theorem 2. It needs no assumption about the mechanism's curve, so it is the strongest equally informed alternative. Steinke et al.'s bound (published listing) on the same audits is the prior-method reference.

## Primary endpoint

In cell `P-laplace0.8-n1000`: the GDP-family exceedance rate, k_GDP / 1,000, paired with the control's rate k_4 / 1,000 on the same audits. Numerical target: Wilson 95 percent lower bound of the GDP rate above 0.05. Exact predictions: 0.874 (99 percent binomial interval for the count: 846 to 900) and 0.037 for the control (23 to 54).

## Analysis plan

- Independent unit: one audit (one draw of n bits, one mechanism run, one release). Families and Steinke variants are scored on the same audits, so comparisons are paired.
- Clustering: none. Audits within a cell are independent by construction; cells use disjoint seed streams.
- Minimum detectable effect and sample size: with 1,000 audits, a one-sided exact binomial test against 0.05 at level 0.05 has power 0.8 for a true rate of 0.0695 (critical count 63); the Wilson half-width at a rate of 0.87 is 0.021. The predicted effect (0.874 against 0.037) is far beyond both.
- Discordant-pair floor: 20 audits in which exactly one of the two families exceeds.
- Equivalence margin for a tie: 2.5 percentage points between the two rates.
- Method: Wilson 95 percent intervals for rates; Clopper-Pearson 95 percent for the control's ceiling; exact two-sided McNemar test on the discordant pairs; exact binomial test of the GDP rate against 0.05; agreement of the simulated count with the 99 percent binomial interval of the exact prediction.
- Decision (implemented in `famaudit.analysis.primary_decision`): supported if the GDP Wilson lower bound is above 0.05, McNemar p is below 0.01 with more GDP-only exceedances, and the control's Clopper-Pearson upper bound is at most 0.075. A tie (rates within 2.5 points) or a GDP Wilson upper bound at or below 0.05 refutes.
- Inconclusive: fewer discordant pairs than the floor with rates more than 2.5 points apart, the control above its 0.075 ceiling, or a simulated GDP count outside 846 to 900 (reported as a discrepancy between the simulation and Theorem 2, with no claim made until it is explained in an amendment).
- Seeds: evaluation base 20261201; development base 7; tests base 99.
- Secondary cells are descriptive. Any claim about a secondary cell uses Holm's correction across the 24 cells' McNemar tests (GDP against the control).

## Secondary measures

1. Every cell: exceedance count and Wilson interval for the GDP, four-atom and Laplace families; exact prediction and simulation agreement (score rule).
2. Mean, standard deviation and range of each family's reported eps and of both Steinke et al. variants; ratio of the mean to the true eps.
3. Gain decomposition on the Gaussian cells: per-audit ratios four-atom / Steinke et al. and GDP / Steinke et al. Prediction: the first within 1 percent of 1 at every n where both are positive.
4. Direction per mechanism: sign of the mean GDP eps minus the true eps. Predictions: above for Laplace from n = 10^3 and for both randomized-response mechanisms from n = 10^3; below for the sub-sampled Gaussian at every n.
5. Balanced rule against score rule (Gaussian and sub-sampled Gaussian, n = 10^3 and 10^4): exceedance and mean eps. Prediction: no more exceedance than the score rule for the GDP family on the Gaussian mechanism.
6. Steinke et al. window difference: largest absolute difference in eps per cell.

## Costs

Measured on the development slice: 200 audits at n = 10^3 took 5.3 s; 10 audits at n = 10^5 took 3.4 s. Estimated for the evaluation: 20 to 30 minutes on one CPU core, under 50 MB written. No GPU, network or paid service.

## Rerun tolerance

A clean rerun of the sealed files with the same seeds on this machine must reproduce every u exactly and every reported eps to 1e-9. On another machine with the same lockfile, every u and every exceedance count must match exactly and eps values may differ by at most 1e-6.

## Failure handling

A cell that raises is logged as `cell_failed` in `progress.jsonl`, the run stops, and the run directory is kept with its log and receipts. Fixes go in `AMENDMENT-<n>.md` with a new run directory (`results/runs/eval-2`, and so on); the failed directory is never edited or deleted. A wait for the heavy-job lock is not a failure: wait for it. A primary simulation outside the predicted interval is reported, not rerun with new seeds.

## Validation scope

A separate validator (later stage, `validate/`) recomputes every cell's exceedance counts from the stored error counts with independent numerics (grid-based GDP and Laplace pairs and trapezoid quadrature instead of closed forms and Gauss-Legendre) and recomputes each true eps by a second route. It must reject corrupted inputs (a changed error count, a changed seed, a swapped family label). Out of scope: Assumption 1 for real training systems, the DP-SGD audit, guessing rules other than the two above, and whether any real audit in the literature used a mismatched family.

## Unrun

- The evaluation run itself (command in Methods). Not run in this stage by design.
- Validation, clean rerun and findings (later stages).
- The DP-SGD audit of the paper (GPU), composed sub-sampled Gaussian mechanisms, the r-selection idea, and a tighter family-free null (IDEAS.md candidates 5 to 7).
- A rerun of Figures 3(a), 3(c) and 5 with the authors' code at delta = 1e-5 and 1e-6 (only Figure 3(b) was checked in the baseline).
