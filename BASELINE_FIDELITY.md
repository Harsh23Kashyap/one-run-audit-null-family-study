# Baseline fidelity: Tight Privacy Audit in One Run (arXiv 2509.08704v2)

The Reported, Ours and Tolerance sections were written on 2026-12-01 before `scripts/run_baseline.py` ran. One implementation check ran earlier and is listed in `results/exposure-ledger.md` (entry D1): the GDP-family bound for the repository's printed input (u = 3,641, r = 25,000, n = 10^5, delta = 1e-5).

## Reported

What the paper and the authors' repository report for the settings this baseline covers:

- B1, repository `compare/RESULTS.txt` (commit 4d0a20a), Gaussian mechanism mu = 1, n = 10^5, r = 25,000, u = 3,641 (the rounded expected error count, not a simulated audit), delta = 1e-5: "ours" 4.3013, Steinke et al. 1.7377, true eps 4.3772.
- B2, Figure 3(b), page 10: special case, Gaussian mechanism 0.8-GDP, r = n/5, caption delta = 1e-5, 95 percent confidence, mean of 5 runs. Read off the plot at 300 dpi (about plus or minus 0.07): "ours" 1.45, 3.3, 3.65 at n = 10^2, 10^3, 10^4; Steinke et al. 0.2, 1.1, 1.4; dashed true-eps line about 3.74.
- B3, Figure 7, page 11, and its text: randomized response with eps = 3.2 and delta = 1e-2, r = n/5. The text says "our method can still give a tight audit result" and that Steinke et al. "can not give any meaningful result for n > 10^2". No numbers are printed; the plot was read only qualitatively in the reading stage.

## Ours

- Code: `src/famaudit/` is a reimplementation written from the paper (Theorem 2, Algorithm 2, Section 6 setups). It shares no code with the authors' unlicensed repository. Differences in numerics: the GDP and Laplace pairs use closed forms instead of 400,000-point grids, and the outer integral over the cut quantile uses 400 Gauss-Legendre nodes on the Beta mean plus or minus 12 standard deviations instead of a 20,001-point trapezoid on plus or minus 18.
- Steinke et al.: `src/famaudit/steinke.py`, written from the listing in their arXiv 2305.08846v1 source (`code.tex`). The authors' repository port differs from that listing (see Verdict); the run computes both windows.
- Dev slice only: B2 and B3 at n = 10^2, 10^3, 10^4, 5 audits per n (the paper's 5 runs), dev seed base 7. n = 10^5 and 10^6 are not run here.
- Audits are simulated end to end: secret bits, mechanism outputs, likelihood-ratio guesses, release of the r highest scores with random tie-breaking.
- B2 is reported at the captioned delta = 1e-5 and also at delta = 1e-6 to test the open question about the dashed lines.
- Cross-check: the authors' `onerun` code is run privately (`private/crosscheck_authors.py`) on the same (u, r, n, delta) inputs as our runs. Its output stays in `private/`.
- Hardware: Apple laptop CPU, Python 3.13.14, numpy 2.5.5, scipy 1.18.1.

## Tolerance

Fixed before the run:

- T1, implementation: on identical inputs, our GDP-family and four-atom-family eps within 0.01 (absolute) of the authors' `onerun` code, and B1 within 0.01 of 4.3013.
- T2, Steinke et al.: our published-window bound reproduces the repository's B1 value 1.7377 within 0.01 only if the window difference does not matter at that input; any larger gap is attributed to the window and reported, not tuned away.
- T3, Figure 3(b) magnitudes: the mean of our 5 dev audits within 0.30 of the plot reading at n = 10^3 and 10^4, and within 0.50 at n = 10^2, at the captioned delta = 1e-5. If this fails at 1e-5 but holds at 1e-6, the discrepancy is recorded as consistent with the figure using a smaller delta than its caption, not as a failure of the method.
- T4, ordering: our bound above Steinke et al.'s in every dev audit at n = 10^3 and 10^4 (B2 and B3).
- T5, Figure 7 behaviour: B3 four-atom-family mean at n = 10^4 between 2.8 and 3.2; Steinke et al. mean at most 0.5 for n = 10^3 and 10^4.

## Verdict

Filled on 2026-12-01 after `results/baseline/run-1` (receipt `results/baseline/run-1.receipt.json.gz`, 8.0 s, exit 0) and the private cross-check (`private/crosscheck/`, 16 inputs).

- T1, implementation: within tolerance. On 9 GDP-family inputs (B1 and the 8 distinct u values of B2 at n = 10^3 and 10^4) our eps matches the authors' `onerun` code to at most 1.4e-9, at delta = 1e-5 and at 1e-6. On 7 four-atom inputs (B3), the rejected parameter matches to 1e-6 in all 7 and the reported eps matches in 5. In the other 2 the authors' `eps_from_delta` returns its cap of 200, because their computed delta(theta) is above delta by 1.7e-18 (rounding) when the reporting delta equals the null's own delta. Ours returns theta exactly. B1: 4.3013 against the printed 4.3013.
- T2, Steinke et al.: within tolerance. B1 gives 1.73766 (published window) and 1.73767 (shifted window) against the printed 1.7377. The repository port is not a faithful copy of the published listing: its alpha term sums the binomial pmf at v, ..., v-i+1 where the listing sums v-1, ..., v-i. Across every dev audit and B1 the two windows differ by at most 3.1e-4 in eps, because the delta term is small (B1, B2) or the bound is 0 either way (B3). The extension computes both.
- T3, Figure 3(b) magnitudes: outside tolerance at the captioned delta. Our 5-audit means at delta = 1e-5 are 1.59, 2.50, 3.24 at n = 10^2, 10^3, 10^4, against plot readings 1.45, 3.3, 3.65 (gaps 0.14, 0.80, 0.41). At delta = 1e-6 they are 1.80, 2.82, 3.63: n = 10^4 then matches (gap 0.02) and n = 10^3 still does not (gap 0.48). With the rounded expected error count as input, the bound at delta = 1e-6 is 3.77 at n = 10^6 against a plotted bar of about 3.72 and a dashed line of about 3.74; at delta = 1e-5 it is 3.36. Our true eps is 3.387 (delta = 1e-5) and 3.797 (delta = 1e-6). Decision: the large-n bars and the dashed line in Figure 3(b) are consistent with delta = 1e-6, not the captioned 1e-5; the n = 10^3 bar (3.3) is not reproduced at either delta. This is recorded as a discrepancy with the figure, not with the method: the method's numbers agree with the authors' own code to 1e-9. The extension states its delta for every number and does not use plot readings.
- T4, ordering: within tolerance. Our bound is above Steinke et al.'s in 5 of 5 dev audits in each of B2 n = 10^3, B2 n = 10^4, B3 n = 10^3 and B3 n = 10^4.
- T5, Figure 7 behaviour: within tolerance. B3 four-atom mean at n = 10^4 is 2.96; Steinke et al. return 0 in all 10 dev audits at n = 10^3 and 10^4, matching the paper's statement that their bound is not meaningful there.

Overall: the reimplementation reproduces the authors' method exactly where inputs are shared, and the paper's qualitative claims (ordering, Figure 7). It does not reproduce Figure 3(b) at its captioned delta. Labels: B1 and the cross-check are `actual local execution` with `separately implemented local validation` against the authors' code; B2 and B3 are `actual local execution` on the development slice.

Note added 2026-12-01 at the final verification: T5 covered n = 10^3 and 10^4 only. At n = 10^2, which T5 did not test, the extension's randomized-response setting differs from Figure 7(b) (claim C10; bar readings in `results/figure7b-readings.json`).
