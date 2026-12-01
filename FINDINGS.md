# Findings: study-002

Paper: Xiang, Wang, Xiao, Tian, Wang, "Tight Privacy Audit in One Run", arXiv 2509.08704v2. Run of record: `results/runs/eval-1` (24 settings, 1,000 audits each, sealed protocol `PROTOCOL.md`). Every count below was recomputed by the separate validator (`results/eval-1-validation.json`, 936 of 936 checks passed) and reproduced by a clean rerun on the same machine (`results/rerun.json`, 0 differences).

Setup difference from the paper: in the paper's Gaussian and sub-sampled Gaussian experiments the searched null family contains the mechanism (stated for the sub-sampled Gaussian, implied for the Gaussian mechanism, not stated for the DP-SGD audit). The primary result below uses a different setup on purpose: the GDP family is searched for a mechanism that is not in it. Where our setup matches the paper's and the comparison was made, our numbers agree with the paper (section "Secondary results"), with four exceptions. Figure 3(b) differs at its captioned delta (section "What failed"). Figure 7(b) differs at n = 100. In Figure 7(a) (randomized response at delta = 1e-4) both bounds sit below its bars at n = 100, and Steinke et al.'s sits above its bars from n = 1,000 on. In Figure 5(b) (the Gaussian mechanism at delta = 1e-5) Steinke et al.'s bound sits within 0.12 of its bars from n = 1,000 on, while the GDP family sits 0.36 to 0.69 below the bars for the paper's method. The last three are in section "Secondary results". Nothing here should be headlined as an error in the paper.

## Primary result

Setting: the Laplace mechanism Lap(0, 1) against Lap(0.8, 1), true eps 0.79998 at delta = 1e-5, n = 1,000 canaries, r = 200 released guesses, 95 percent confidence, 1,000 independent audits (cell `P-laplace0.8-n1000`).

- The audit that searched the GDP family reported an eps above the true eps in 878 of 1,000 audits: rate 0.878, Wilson 95 percent interval 0.856 to 0.897.
- Theorem 2 (an equality for independent channels with the likelihood-ratio guess) predicted 0.874. The 99 percent binomial interval for the count was 846 to 900; 878 is inside it.
- Mean GDP-family eps 1.1775 (sd 0.3408), 1.472 times the true eps.
- Decision under the sealed rule (`famaudit.analysis.primary_decision`): supported. The three conditions were a GDP Wilson lower bound above 0.05 (0.856), an exact McNemar p below 0.01 with more GDP-only exceedances (next section), and a control Clopper-Pearson upper bound at most 0.075 (0.0552).

## Control, on the same 1,000 audits

- The family-free four-atom (eps, delta) null, which assumes nothing about the mechanism's trade-off curve, exceeded in 41 of 1,000: rate 0.041, Wilson 95 percent interval 0.030 to 0.055, Clopper-Pearson upper bound 0.0552 against the ceiling of 0.075.
- Its exact prediction was 0.037 (99 percent interval 23 to 54 counts); 41 is inside it.
- Paired: 837 audits exceeded with the GDP family only and 0 with the control only; exact two-sided McNemar p = 2.2e-252. The protocol's floor was 20 discordant audits.
- Its mean eps was 0.5484 (0.685 of the true eps). Steinke et al.'s bound (published listing) on the same audits averaged 0.5472 (0.684).

## What failed

- One sealed secondary prediction failed. We predicted that Steinke et al.'s balanced guessing rule would make the GDP family exceed no more often than the score rule on the Gaussian mechanism. It exceeded in 51 against 49 of 1,000 audits at n = 1,000 and 54 against 41 at n = 10,000 (balanced against score). The two rules ran on different audits, no test was planned, and the Wilson intervals overlap (51: 0.039 to 0.066 against 49: 0.037 to 0.064; 54: 0.042 to 0.070 against 41: 0.030 to 0.055). Whether the rules differ is inconclusive at 1,000 audits per setting.
- Baseline, before the extension: Figure 3(b) did not reproduce at its captioned delta = 1e-5. Our 5-audit means on the development slice were 1.59, 2.50 and 3.24 at n = 100, 1,000 and 10,000, against plot readings of about 1.45, 3.3 and 3.65. At delta = 1e-6 the n = 10,000 mean (3.63) matched and the n = 1,000 mean (2.82) still did not (`BASELINE_FIDELITY.md`, T3). The method itself agreed: on 9 shared inputs our eps matched the authors' code to 1.4e-9.
- No cell failed and no amendment was needed.

## Secondary results (descriptive; comparisons Holm-adjusted)

- Paper's setup, family contains the mechanism. Exceedance stayed near the nominal 5 percent. GDP family on the Gaussian mechanism (mu = 1, score rule): 49, 41 and 53 of 1,000 at n = 1,000, 10,000 and 100,000 (exact predictions 0.049, 0.044 and 0.050), 0 at n = 100. Laplace family on the Laplace mechanism: 30, 41, 45 and 55 of 1,000 at n = 100 to 100,000. Four-atom null on randomized response: 0, 16, 56 and 53 (delta = 1e-2) and 0, 43, 44 and 51 (delta = 1e-4).
- Paper's ordering held: on the Gaussian mechanism the GDP-family eps was 1.97 to 2.32 times Steinke et al.'s on every audit where both were positive, and its mean rose from 0.820 to 0.981 of the true eps between n = 1,000 and 100,000. At delta = 1e-2 on randomized response, Steinke et al. reported 0 on 3,000 of 3,000 audits at n = 1,000, 10,000 and 100,000, as in the paper's Figure 7(b), and the four-atom null averaged 2.595, 3.010 and 3.141 (0.811, 0.940 and 0.981 of the true eps 3.2), close to the figure's bars for the paper's method, which we read as 2.66, 2.91 to 2.98 and 3.13 (`results/figure7b-readings.json`). At n = 100 this study does not match the figure: it shows Steinke et al. at about 0.5 and the paper's method at about 2.4, while here Steinke et al. reported 0 on 1,000 of 1,000 audits and the four-atom null averaged 1.423. We did not check why; the baseline compared Figure 7 only at n = 1,000 and 10,000 (`BASELINE_FIDELITY.md`, T5).
- Figure 7(a) (randomized response, eps = 3.2, delta = 1e-4, r = n/5) is the setup of 4 of our settings and does not match this study. Its bars, read by pixel measurement (`results/figure7a-readings.json`), are 2.40, 1.80, 2.44 and 2.34 for Steinke et al. and 2.61, 2.33, 2.91 to 2.98 and 3.15 for the paper's method at n = 100, 1,000, 10,000 and 100,000. Here the means over 1,000 audits were 1.436, 2.555, 2.901 and 2.834 for Steinke et al. and 1.460, 2.613, 3.016 and 3.140 for the four-atom null. At n = 100 both sit below the bars, by 0.96 and 1.15. From n = 1,000 on, Steinke et al. sits 0.46 to 0.75 above its bars, and the four-atom null is within 0.28 of the bars for the paper's method. The four-atom null stays above Steinke et al. at every n, as the paper's method does in the figure, but by 0.02 to 0.31 here against 0.21 to 0.81 there. We did not check why; the baseline compared Figure 7 at delta = 1e-2 only (`BASELINE_FIDELITY.md`, B3 and T5).
- Where the gain comes from. On the Gaussian mechanism at delta = 1e-5, the family-free null with Theorem 2 gave 1.0013 to 1.0063 times Steinke et al.'s bound, within 1 percent on 5,959 of 5,959 audits where both were positive. The GDP family gave 1.97 to 2.32 times. At this delta nearly all of the gain over Steinke et al. comes from searching the GDP family. The tail bound's own advantage shows at delta = 1e-2, where Steinke et al. return 0 from n = 1,000 on, here and in the paper's Figure 7(b).
- Figure 5(b) (the Gaussian mechanism, mu = 1, delta = 1e-5, r = n/5, Steinke et al.'s balanced guessing rule) is the setup of our 2 balanced-rule Gaussian settings (n = 1,000 and 10,000) and, apart from the guessing rule, of our 4 score-rule ones (n = 100 to 100,000). For the paper's method it does not match this study. Its bars, read by pixel measurement (`results/figure5b-readings.json`), are 0.32, 1.44, 1.76 and 1.81 for Steinke et al. and 2.12, 4.26, 4.62 and 4.65 for the paper's method at n = 100, 1,000, 10,000 and 100,000; the 1,000 and 10,000 bars for the paper's method end under the legend box and were read through it. With the balanced rule the means over 1,000 audits were 1.550 and 1.782 for Steinke et al. (0.11 and 0.02 above its bars) and 3.567 and 4.123 for the GDP family (0.69 and 0.50 below the bars for the paper's method). With the score rule Steinke et al. sat 0.46 above its bar at n = 100 and within 0.12 of its bars from n = 1,000 on, and the GDP family sat 0.36 to 0.67 below the bars at every n. In the figure the paper's method is 2.96 and 2.63 times Steinke et al. at n = 1,000 and 10,000; here the GDP-family mean is 2.30 and 2.31 times the Steinke et al. mean. The figure's dashed true-eps line reads 4.77, against the closed-form 4.377 at delta = 1e-5 used here; Figure 3(b) also did not reproduce at that captioned delta (section "What failed"). We did not check why; the baseline did not compare Figure 5 (section "Unrun").
- Other mismatched families. Randomized response (eps = 3.2, delta = 1e-2) with the GDP family: 653 of 1,000 at n = 1,000 (prediction 0.671) and 1,000 of 1,000 at n = 10,000 and 100,000; at delta = 1e-4: 488 of 1,000 at n = 100 and 1,000 of 1,000 from n = 1,000. The Laplace family, which also does not contain this mechanism, exceeded in 55, 81 and 250 of 1,000 at delta = 1e-2 and n = 1,000, 10,000 and 100,000. Laplace with the GDP family: 213 of 1,000 at n = 100 and 1,000 of 1,000 at n = 10,000 and 100,000.
- The direction flips for the sub-sampled Gaussian (mu = 0.8, q = 0.5, true eps 2.59881). The GDP family underestimated: 0 of 1,000 exceedances at n = 1,000, 10,000 and 100,000 (2 at n = 100), mean eps 0.359 to 0.560 of the true eps. The sign of the mean GDP error matched the sealed prediction in 15 of 15 settings that had one.
- Simulation against Theorem 2: every simulated count sat inside the 99 percent interval of its exact prediction in 60 of 60 setting and family pairs with a prediction.
- Holm-adjusted McNemar (GDP against four-atom) was below 0.01 in 16 of 24 settings. The other 8 had 0 discordant audits (7 settings) or 2 (1 setting), below the floor of 20, so the family comparison there is inconclusive.

## Limits

- The control exceeded in more than 50 of 1,000 audits in 4 of 24 settings (51, 53, 55 and 56). Each count is inside the 99 percent interval of its own exact prediction (at most 0.049). The control claim is therefore "near the nominal 5 percent": in those 4 settings it sat above 5 percent.
- All audits are simulations of single mechanisms with known true eps. Nothing here measures DP-SGD or any real training run, and nothing says whether any published audit searched a family that did not contain its mechanism.
- Two guessing rules only (score and balanced), five mechanisms, one confidence level (95 percent), r = n/5 throughout.
- The exact predictions use Theorem 2 as an equality, which holds for independent channels with the likelihood-ratio guess (the score rule here). The balanced-rule settings have no prediction.
- The validator did not recompute Steinke et al.'s eps values; claims about the ratio to Steinke et al. rest on the run's stored values, which the clean rerun reproduced exactly.
- The clean rerun used the same laptop. No second machine was tried, so cross-machine agreement (tolerance 1e-6 in PROTOCOL.md) is untested.
- The novelty check covered arXiv only, for about 10 minutes (IDEAS.md).
- Two issues in the authors' repository, not the paper: its Steinke et al. port sums a pmf window shifted by one count (largest eps difference in this run 0.047, randomized response at delta = 1e-4 and n = 1,000), and its `eps_from_delta` returned its cap of 200 on 2 of 7 four-atom baseline inputs.

## Unrun

- The paper's DP-SGD audit on CIFAR-10 (Figure 6, Tables 2 and 3): needs a GPU.
- Composed sub-sampled Gaussian mechanisms, choosing r after seeing the scores, and a tighter family-free null (IDEAS.md candidates 5 to 7).
- A rerun of Figures 3(a), 3(c) and 5 with the authors' code at delta = 1e-5 and 1e-6 (only Figure 3(b) was checked).
- A planned test of balanced against score rule on shared audits.
- A check of why this study differs from Figure 7(a) (at n = 100 for both bounds, and for Steinke et al. from n = 1,000 on), from Figure 7(b) at n = 100 (the figure: Steinke et al. about 0.5, the paper's method about 2.4; here: 0 and 1.423), and from Figure 5(b) (the GDP family 0.36 to 0.69 below the bars for the paper's method at every n; the figure's true-eps line at 4.77 against 4.377).
- A rerun on a second machine with the same lockfile, from the package folder: `cd environment && UV_PROJECT_ENVIRONMENT=<new venv path> uv sync --frozen --no-cache --no-install-project`, then the PROTOCOL.md (Methods) command with that interpreter and `--out results/runs/rerun-2`, then `python -B validate/compare_rerun.py --a results/runs/eval-1 --b results/runs/rerun-2 --out <new file>`.

## Evidence labels

- Primary, control and every exceedance count: `separately implemented local validation` (`results/eval-1-validation.json`), also `clean rerun` (`results/rerun.json`).
- Ratios to Steinke et al.: `clean rerun` (stored values reproduced exactly; not recomputed by the validator).
- Baseline and Figure 3(b): `actual local execution` on the development slice (`BASELINE_FIDELITY.md`).
- Figure 5(b), 7(a) and 7(b) bar heights: read from the paper's figures by pixel measurement (`results/figure5b-readings.json`, `results/figure7a-readings.json`, `results/figure7b-readings.json`); readings, not run outputs.
- Protocol and cohort: `locally frozen` (`results/freeze.json`, 2026-12-01T01:20:58+0530).
