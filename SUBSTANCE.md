# Substance: study-002

## What an expert learns

With the paper's tail bound, a one-run audit's eps is only as sound as the null family it searches: on a Laplace mechanism (n = 1,000, delta = 1e-5) the GDP family reported an eps above the true eps in 878 of 1,000 audits against 41 of 1,000 for the family-free null on the same audits, and on the Gaussian mechanism at delta = 1e-5 the family-free null was within 1 percent of Steinke et al.'s bound on 5,959 of 5,959 audits, so at that delta the gain over Steinke et al. comes from the family assumption.

## Strongest objection

The mismatch is the auditor's choice, not a flaw in the method. The paper's Gaussian experiments search the GDP family, which contains the Gaussian mechanism, and the authors' repository documentation states that the bound assumes the mechanism's curve is in the searched family. On that reading the primary cell tests a use the authors never recommend, and the GDP family may be justified where it matters most, in many-step DP-SGD, by central limit arguments (Agrawal et al., arXiv 2606.12733, abstract read only).

What the study can say in reply, and what it cannot:

- The paper's Appendix A states no condition on the family (GAP.md, Weakness 1). An auditor of a real system does not know its trade-off curve, which is the reason to audit it, so the cost of a wrong family is worth measuring where the truth is known.
- Where the family contains the mechanism, the exceedance agrees with the paper's 95 percent guarantee: the GDP family on the Gaussian mechanism exceeded in 49, 41 and 53 of 1,000 audits at n = 1,000, 10,000 and 100,000 (predictions 0.049, 0.044 and 0.050), and its eps was 1.97 to 2.32 times Steinke et al.'s. The level differs from the paper's Figure 5(b), whose bars for the paper's method sit 0.36 to 0.69 above this study's GDP-family means in the same setting and are 2.57 to 6.63 times its Steinke et al. bars (cause not checked; `results/figure5b-readings.json`).
- A wrong family does not always overstate: on the sub-sampled Gaussian the GDP family underestimated (0 of 1,000 exceedances at n = 1,000, 10,000 and 100,000).
- Not answered here: whether any published audit, including the paper's DP-SGD audit, searched a family that did not contain its mechanism. Composed mechanisms and DP-SGD were not run.

## Auditor verdict

Accept, not thin (sixth audit pass, 2026-12-01, 10:55 to about 11:25 IST). The primary result is a sealed, pre-registered comparison with a control on the same 1,000 audits: the GDP family exceeded the true eps in 878 of 1,000 and the family-free null in 41 of 1,000, both counts recomputed by the separate validator and reproduced exactly by the clean rerun. All 25 claim sentences hold as worded, and 122 of 122 evidence pointers resolve. C24, the Figure 5(b) difference, was audited for the first time: re-running the bar reader gave the readings in `results/figure5b-readings.json`, and every difference in the sentence follows from the stored means. With Figures 3(b), 7(a) and 7(b), the package now states four differences from the paper's figures, each beside the reproduction method, as a difference from a published figure with its cause unchecked. The objection above stands as the limit of the study: it shows what a mismatched family costs where the truth is known, and it does not show that any published audit used one.
