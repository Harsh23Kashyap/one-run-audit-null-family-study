# IDEAS: study-002

## Candidates

1. Family mismatch and soundness (chosen). Audit mechanisms whose true eps is known with the GDP family, the family-free (eps, delta) four-atom null and the Laplace family, on the same simulated audits, and count how often each reported eps exceeds the truth. Cost: CPU minutes. Risk: low on whether an effect exists, since the exact predictions already show it; the open parts are the size, the n at which it starts, and the direction for each mechanism.
2. Gain decomposition. On the paper's own Gaussian, Laplace and randomized-response settings, split the reported gain over Steinke et al. into the part the new tail bound gives with a family-free null and the part the GDP family adds. Dev data already show the first part near zero at delta = 1e-5 (1.0013 to 1.0014 times Steinke et al.). Folded into idea 1 as a secondary measure.
3. Coverage over repeated audits. For matched families, check that exceedance stays at or under 5 percent in the special case (where Theorem 2 is an equality) and in the general case with Steinke et al.'s balanced guessing rule (where Theorem 1 makes it conservative). A validation, not new knowledge. Folded into idea 1 as cells with the Gaussian mechanism.
4. Figure 3 and 5 delta check. Rerun the figure grid with the authors' code at delta = 1e-5 and 1e-6 and state which one the figures use. A reproduction note; the baseline already gives the answer for Figure 3(b) at large n.
5. Choosing r after seeing the scores. The paper says choosing r "requires more assumptions". Taking the best eps over a grid of r values is a multiple-testing problem; measure the exceedance inflation and the cost of a Bonferroni correction over the grid. New and cheap, but a second question; kept for later.
6. Composed sub-sampled Gaussian. Audit T-step compositions (DP-SGD without training) with the GDP family and measure when the central limit argument makes the GDP family accurate. Needs privacy-loss-distribution composition code; does not fit the time box.
7. A tighter family-free null. Test the four-atom null at several delta values with a union bound to recover part of the GDP family's tightness without its assumption. Needs a design for which deltas to test; kept for later.

## Novelty check

Searched on 2026-12-01, arXiv API only, about 10 minutes. Queries: title "one run" and "audit"; abstract "one run", "audit" and "f-DP"; abstract "Gaussian differential privacy" and "auditing"; title "auditing" and "f-differential privacy"; abstract "privacy auditing", "trade-off" and "lower bound"; abstract "privacy audit" and "Gaussian assumption" (no results); abstract "auditing", "differential privacy" and "misspecif" (no results); title "tight auditing" and "differentially private".

Closest five:

| Paper | Link | What it does | Does it do idea 1? |
|---|---|---|---|
| Mahloujifar, Melis, Chaudhuri, Auditing f-Differential Privacy in One Run (2024) | https://arxiv.org/abs/2410.22235v1 | One-run f-DP audit; empirical privacy defined relative to a chosen family (Definition 7); recommends picking the family from the expected curve | No. States the dependence as a definition; the sections read do not measure exceedance under a wrong family |
| Xiang, Wang, Wang, Privacy Audit as Bits Transmission (2025) | https://arxiv.org/abs/2501.17750v1 | The paper's ref [31]; bit-transmission view of one-run audits | Not in its abstract |
| Agrawal, Wei, Singh, Magdon-Ismail, Zikas, Let's Ask Gauss: Improved One-Run Privacy Auditing (2026) | https://arxiv.org/abs/2606.12733v3 | Gaussian limit of canary signals for composed mechanisms | No; it argues when a Gaussian model is justified, which is the complement of idea 1 |
| Keinan, Shenfeld, Ligett, How Well Can Differential Privacy Be Audited in One Run? (2025) | https://arxiv.org/abs/2503.07199v4 | Limits of one-run audits from interference between canaries | No |
| Kutta, Dunsche, Wei, Zikas, Sequential Auditing for f-Differential Privacy (2026) | https://arxiv.org/abs/2602.06518v2 | Sequential f-DP auditors with significance guarantees | No; abstract read only |

Also seen: Dagreou et al., canary design for one-run audits (https://arxiv.org/abs/2605.27292v3); Nasr et al., Tight Auditing of Differentially Private Machine Learning (https://arxiv.org/abs/2302.07956v1, title only); Ganev et al., Tight Auditing of Differential Privacy in MST and AIM (https://arxiv.org/abs/2604.18352v1, title only). Limits of this check: arXiv only, abstracts for most, full text only for the chosen paper and the Mahloujifar et al. sections listed. Work outside arXiv (for example in the DBLP or ACM libraries, which block scripts) was not searched.

## Chosen hypothesis

Mechanism. Appendix A converts the rejected null to (eps, delta) through the null's own trade-off curve. A Gaussian curve has an unbounded privacy loss, so the GDP conversion reads a small delta far into a tail that the released guesses never observe: it extrapolates the error rate of the top r guesses along the Gaussian curve. When the audited mechanism's privacy loss is bounded (Laplace: |L| <= m; randomized response: |L| = eps outside a delta-mass leak), that extrapolation runs past the true eps. When the mechanism's privacy-loss tail is heavier than the Gaussian fitted to its bulk (the sub-sampled Gaussian), the same extrapolation falls short. The family-free four-atom null asks only "is M (eps, delta)-DP", so the tail theorem keeps it at or under the nominal 5 percent for every mechanism.

Hypothesis (primary). For the Laplace mechanism Lap(0, 1) vs Lap(0.8, 1) (true eps 0.79998 at delta = 1e-5) audited in one run with n = 1,000 canaries and r = 200 released guesses, the GDP-family audit at 95 percent confidence reports an eps above the true eps in more than 5 percent of 1,000 independent audits (exact prediction 0.874), and in more audits than the family-free four-atom null on the same audits (exact prediction 0.037).

Outcomes that can be told apart:

- Supported: GDP-family Wilson 95 percent lower bound above 0.05, exact McNemar p below 0.01 with more GDP-only exceedances, and the control's Clopper-Pearson upper bound at most 0.075.
- Refuted: GDP-family Wilson upper bound at or below 0.05, or a tie (rates within 2.5 percentage points).
- Inconclusive: fewer than 20 discordant audits with rates more than 2.5 points apart, the control above its ceiling, or the simulated count outside the 99 percent binomial interval of the exact prediction.

Secondary predictions, fixed now: the GDP family exceeds on randomized response at both deltas from n = 10^3 on; it does not exceed on the sub-sampled Gaussian at any n (underestimates); matched families (GDP on the Gaussian mechanism, four-atom on randomized response, Laplace on Laplace) stay at or under about 5 percent; the four-atom bound on the Gaussian mechanism stays within 1 percent of Steinke et al.'s bound at delta = 1e-5.
