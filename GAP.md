# GAP: Tight Privacy Audit in One Run (Xiang, Wang, Xiao, Tian, Wang; arXiv 2509.08704v2)

## Demonstrated

- Method. One run of a mechanism on n canaries whose inclusion bits are Bernoulli(1/2). A decoder guesses every bit with a score, and only the r highest-scoring guesses are released. Theorem 1 (under Assumption 1, p. 16) says the real audit's chance of at most u errors is no larger than that of n independent f-DP channels with the likelihood-ratio guess and the same top-r release. Theorem 2 gives that chance as a Beta(n - r, r + 1) mixture of binomial CDFs. Appendix A turns this into a test of the null "M is f-DP", searches a null family for the strongest rejected member, and converts that member to (eps, delta) with Algorithm 2.
- Data. No datasets for the mechanism audits: synthetic canary bits through the Gaussian, Laplace, sub-sampled Gaussian and randomized-response mechanisms, n from 10^2 to 10^6, r = n/5, 95 percent confidence, 5 runs per point. One white-box DP-SGD audit on CIFAR-10 with n = 10^4.
- Results. Bounds approach the true eps as n grows for the Gaussian mechanism (Figures 3 and 5) and stay above Steinke et al. and Mahloujifar et al. in every reported setting; at delta = 1e-2 Steinke et al. give no bound while this method stays near eps = 3.2 (Figure 7).
- Assumptions the paper states: Assumption 1 (knowing other guesses' correctness never helps beyond the f-DP channel), uniform inclusion, and a decoder that is only as good as the membership inference behind it. Which null family each experiment searched is given for the sub-sampled Gaussian (its own base pair, Figure 8) and implied for the Gaussian mechanism (GDP); it is not stated for the DP-SGD audit.

## Reproducible here

- Every mechanism experiment is a CPU computation. Our reimplementation (`src/famaudit/`) matches the authors' code to 1.4e-9 in eps on 9 shared GDP inputs and reproduces the repository's printed values (4.3013 and Steinke et al.'s 1.7377) exactly (BASELINE_FIDELITY.md, T1 and T2). The dev baseline ran in 8 s.
- The paper's ordering (ours above Steinke et al.) held in 30 of 30 dev audits of the Gaussian mechanism at n = 10^3 and 10^4 (20 in the power check, 10 in the baseline) and in 10 of 10 randomized-response audits, and Figure 7's behaviour reproduced (Steinke et al. at 0, ours 2.96 at n = 10^4).
- Figure 3(b) did not reproduce at its captioned delta = 1e-5; its large-n bars and dashed line fit delta = 1e-6 (T3).
- Not reproducible here: the DP-SGD audit (Figure 6, Tables 2 and 3) needs a GPU.

## Weakness

1. The eps statement depends on the null family, and the paper does not say so. Rejecting "M is mu-GDP" shows M is not mu-GDP. It does not show M is not (eps(mu), delta)-DP, because many (eps(mu), delta)-DP mechanisms are not mu-GDP. The authors' repository states the condition (docs/IMPLEMENTATION.md, section 9); the paper's Appendix A does not. Dev numbers (exact, Theorem 2 equality, `results/dev/predictions-dev1.txt`): auditing the paper's own Laplace mechanism Lap(0, 1) vs Lap(0.8, 1), true eps 0.80, with the GDP family at n = 10^3 and r = 200 reports an eps above 0.80 with probability 0.874; at the rounded expected error count it reports 1.15 at n = 10^3 and 1.71 at n = 10^5. The paper's Figure 7 randomized response, true eps 3.2 at delta = 1e-2, gets probability 0.671 at n = 10^3 and 1.000 at n = 10^4 (typical report 4.0). In the other direction, a sub-sampled Gaussian (mu = 0.8, q = 0.5, true eps 2.60 at delta = 1e-5) gets 1.46 at n = 10^5 from the GDP family, an underestimate.
2. At small delta the gain over Steinke et al. comes from the family, not the new tail bound. On the Gaussian mechanism (mu = 1, delta = 1e-5, n = 10^4) the family-free (eps, delta) null with the paper's Theorem 2 gives 1.0013 to 1.0014 times Steinke et al.'s bound in 20 of 20 dev audits, while the GDP family gives 4.15 on average against Steinke et al.'s 1.79. The new tail bound's own advantage shows at large delta (Figure 7), where Steinke et al.'s 2 m delta term dominates.
3. No coverage experiment: the paper reports means and spreads over 5 runs, never how often a bound exceeds the true eps over many audits.
4. Figure 3(b) appears to be drawn at delta = 1e-6 rather than the captioned 1e-5 (T3).
5. Two small code issues in the authors' repository (not the paper): the Steinke et al. port sums a pmf window shifted by one count against the published listing (at most 3.1e-4 in eps in our baseline), and `eps_from_delta` returns its cap of 200 for 2 of 7 four-atom inputs through a 1.7e-18 rounding excess.

## Prior work

- The paper itself: Appendix A describes the family search and the conversion with no condition on the family. Its earlier companion, Xiang, Wang and Wang (arXiv 2501.17750, the paper's ref [31]), frames one-run audits as bit transmission; its abstract does not discuss families.
- Mahloujifar, Melis and Chaudhuri, "Auditing f-Differential Privacy in One Run" (arXiv 2410.22235v1), define empirical privacy relative to a chosen family F (Definition 7) and say F "should be chosen based on" the curve one expects, for example Gaussian curves for DP-SGD. They treat the family as a modelling choice. In the parts we read (Definition 7 and its discussion, Section 3.1, the experiment setup) they do not measure how often a wrong family produces an eps above the truth.
- Agrawal et al., "Let's Ask Gauss" (arXiv 2606.12733v3), argue from central limit theorems that canary signals in composed mechanisms such as DP-SGD are asymptotically Gaussian; that supports a Gaussian family for many-step training, not for a single Laplace or randomized-response step. Abstract read only.
- Keinan, Shenfeld and Ligett (arXiv 2503.07199v4) and Dagreou et al. (arXiv 2605.27292v3) study interference between canaries, a different limit of one-run audits. Kutta et al. (arXiv 2602.06518v2) give sequential f-DP auditors. Abstracts read only.
- Nothing found measures the exceedance rate of family-based one-run audits under a mismatched family, or splits the reported gain over Steinke et al. into a tail-bound part and a family part. The search is listed in IDEAS.md; it covered arXiv only, in about 10 minutes.

## Outcomes

- Useful: with 1,000 independent audits of the Laplace mechanism (m = 0.8, n = 10^3, r = 200, delta = 1e-5), the GDP-family audit exceeds the true eps in more than 5 percent of audits (Wilson 95 percent lower bound above 0.05) while the family-free (eps, delta) null on the same audits stays under a Clopper-Pearson upper bound of 0.075; secondary cells show where the direction flips (sub-sampled Gaussian) and what the family-free null costs on the Gaussian mechanism.
- Tie: the two exceedance rates differ by 2.5 percentage points or less. That would mean the family choice does not change soundness at this scale, which refutes the hypothesis.
- Failure: the simulated exceedance falls outside the 99 percent binomial interval of the exact prediction (the pipeline or the analysis is wrong), the control exceeds its ceiling, or the run does not finish. Each is reported as such, with no claim.
