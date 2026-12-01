# Claims ledger: study-002

Every sentence and number that may appear on the site or in the email, with its evidence. `claims.json` holds the same entries in machine form; later stages show these sentences as written or add a new entry here first. Evidence paths are relative to the package root; `#/...` is a JSON pointer.

C1 always follows the setup sentence C0 and sits beside the control C2. C18 belongs in methods and limits only and stays out of the email. C10 states a difference from Figure 7(b) at n = 100, C23 one from Figure 7(a) and C24 one from Figure 5(b); all three also stay out of the email.

## C0

The paper's Gaussian experiments search the GDP family, which contains the Gaussian mechanism; this study asks what a one-run audit reports when the searched family does not contain the mechanism.

- Label: `authored diagnostic`
- Placement: site and email
- Evidence: `GAP.md`; `PROTOCOL.md`
- Display values: none

## C1

In 1,000 simulated one-run audits of a Laplace mechanism whose true eps is 0.79998 at delta = 1e-5 (1,000 canaries, 200 released guesses, 95 percent confidence), the audit that searched the Gaussian (GDP) null family reported an eps above the true eps in 878 of 1,000 (Wilson 95 percent interval 0.856 to 0.897).

- Label: `separately implemented local validation`
- Placement: site and email; always after C0
- Evidence: `results/runs/eval-1/primary.json#/exceed_family`; `results/runs/eval-1/primary.json#/wilson95_family`; `results/runs/eval-1.report.json#/cells/0/true_eps`; `results/runs/eval-1.report.json#/cells/0/r`; `results/eval-1-validation.json#/recomputed/primary/exceed_family`; `results/rerun.json#/matched`
- Display values: 1,000, 0.79998, 1e-5, 200, 95, 878, 0.856, 0.897

## C2

On the same 1,000 audits, the family-free (eps, delta) null, which assumes nothing about the mechanism's trade-off curve, reported an eps above the true eps in 41 (Wilson 95 percent interval 0.030 to 0.055; exact prediction 0.037).

- Label: `separately implemented local validation`
- Placement: site and email; always beside C1
- Evidence: `results/runs/eval-1/primary.json#/exceed_control`; `results/runs/eval-1/primary.json#/wilson95_control`; `results/runs/eval-1.report.json#/primary_control_prediction/predicted`; `results/eval-1-validation.json#/recomputed/primary/exceed_control`
- Display values: 1,000, 41, 95, 0.030, 0.055, 0.037

## C3

In 837 of those audits only the GDP-family audit exceeded the true eps, and in 0 only the family-free one did (exact McNemar p = 2.2e-252; the sealed floor was 20 discordant audits).

- Label: `separately implemented local validation`
- Placement: site only
- Evidence: `results/runs/eval-1/primary.json#/discordant_family_only`; `results/runs/eval-1/primary.json#/discordant_control_only`; `results/runs/eval-1/primary.json#/mcnemar_exact_p`; `PROTOCOL.md`
- Display values: 837, 0, 2.2e-252, 20

## C4

Theorem 2 predicted a GDP-family rate of 0.874 for this setting; the simulated 878 fell inside the 99 percent interval of 846 to 900.

- Label: `separately implemented local validation`
- Placement: site only
- Evidence: `results/runs/eval-1/primary.json#/predicted_rate_family`; `results/runs/eval-1/primary.json#/predicted_99_interval_counts`; `results/eval-1-validation.json#/recomputed/primary/predicted_99_interval_counts`
- Display values: 2, 0.874, 878, 99, 846, 900

## C5

All three support conditions in the protocol, sealed before any evaluation seed was used, were met: GDP Wilson lower bound 0.856 against 0.05, McNemar p below 0.01, and control Clopper-Pearson upper bound 0.0552 against a ceiling of 0.075.

- Label: `separately implemented local validation`
- Placement: site only
- Evidence: `results/runs/eval-1/primary.json#/decision`; `results/runs/eval-1/primary.json#/clopper_pearson95_control`; `results/eval-1-validation.json#/recomputed/primary/decision`; `results/freeze.json`; `PROTOCOL.md`
- Display values: 0.856, 0.05, 0.01, 0.0552, 0.075

## C6

When the searched family contained the mechanism, as in the paper's Gaussian experiments, exceedance stayed near the nominal 5 percent: the GDP family on the Gaussian mechanism exceeded in 49, 41 and 53 of 1,000 audits at n = 1,000, 10,000 and 100,000 (exact predictions 0.049, 0.044 and 0.050).

- Label: `separately implemented local validation`
- Placement: site and email
- Evidence: `results/runs/eval-1.report.json#/cells/13/families/gdp/exceed_count`; `results/runs/eval-1.report.json#/cells/14/families/gdp/exceed_count`; `results/runs/eval-1.report.json#/cells/15/families/gdp/exceed_count`; `results/runs/eval-1.report.json#/cells/13/families/gdp/predicted_exceedance`; `results/runs/eval-1.report.json#/cells/14/families/gdp/predicted_exceedance`; `results/runs/eval-1.report.json#/cells/15/families/gdp/predicted_exceedance`
- Display values: 5, 49, 41, 53, 1,000, 10,000, 100,000, 0.049, 0.044, 0.050

## C7

On the paper's randomized-response mechanism (eps = 3.2, delta = 1e-2), the GDP family exceeded the true eps in 653 of 1,000 audits at n = 1,000 and in 1,000 of 1,000 at n = 10,000 and 100,000; the family-free null exceeded in 16, 56 and 53.

- Label: `separately implemented local validation`
- Placement: site only
- Evidence: `results/runs/eval-1.report.json#/cells/5/families/gdp/exceed_count`; `results/runs/eval-1.report.json#/cells/6/families/gdp/exceed_count`; `results/runs/eval-1.report.json#/cells/7/families/gdp/exceed_count`; `results/runs/eval-1.report.json#/cells/5/families/four_atom/exceed_count`; `results/runs/eval-1.report.json#/cells/6/families/four_atom/exceed_count`; `results/runs/eval-1.report.json#/cells/7/families/four_atom/exceed_count`
- Display values: 3.2, 1e-2, 653, 1,000, 10,000, 100,000, 16, 56, 53

## C8

On a sub-sampled Gaussian mechanism (true eps 2.59881 at delta = 1e-5) the error ran the other way: the GDP family exceeded in 0 of 1,000 audits at each of n = 1,000, 10,000 and 100,000, and its mean was 0.359 to 0.560 of the true eps.

- Label: `separately implemented local validation`
- Placement: site only
- Evidence: `results/runs/eval-1.report.json#/cells/17/true_eps`; `results/runs/eval-1.report.json#/cells/17/families/gdp/exceed_count`; `results/runs/eval-1.report.json#/cells/18/families/gdp/exceed_count`; `results/runs/eval-1.report.json#/cells/19/families/gdp/exceed_count`; `results/runs/eval-1.report.json#/cells/17/families/gdp/mean_over_true`; `results/runs/eval-1.report.json#/cells/19/families/gdp/mean_over_true`
- Display values: 2.59881, 1e-5, 0, 1,000, 10,000, 100,000, 0.359, 0.560

## C9

On the Gaussian mechanism at delta = 1e-5, the family-free null with the paper's tail bound gave an eps within 1 percent of Steinke et al.'s on 5,959 of 5,959 audits where both were positive, while the GDP family gave 1.97 to 2.32 times Steinke et al.'s.

- Label: `clean rerun`
- Placement: site only; framed as a difference in setup
- Evidence: `results/runs/eval-1.report.json#/cells/12/gain_decomposition`; `results/runs/eval-1.report.json#/cells/13/gain_decomposition`; `results/runs/eval-1.report.json#/cells/14/gain_decomposition`; `results/runs/eval-1.report.json#/cells/15/gain_decomposition`; `results/runs/eval-1.report.json#/cells/20/gain_decomposition`; `results/runs/eval-1.report.json#/cells/22/gain_decomposition`; `results/rerun.json#/matched`
- Display values: 1e-5, 1, 5,959, 1.97, 2.32

## C10

At delta = 1e-2 on randomized response, Steinke et al.'s bound was 0 on 3,000 of 3,000 audits at n = 1,000, 10,000 and 100,000, as in the paper's Figure 7, while the family-free null averaged 0.940 and 0.981 of the true eps at n = 10,000 and 100,000. At n = 100 this study does not match the figure, which shows Steinke et al. at about 0.5 and the paper's method at about 2.4; here Steinke et al.'s bound was 0 on 1,000 of 1,000 audits and the family-free null averaged 1.423 (true eps 3.2). We did not check why.

- Label: `clean rerun`
- Placement: site only; the n = 100 difference stays in the same entry; not in the email (a difference from the paper's figure, like C18)
- Evidence: `results/runs/eval-1.report.json#/cells/5/families/steinke/eps_max`; `results/runs/eval-1.report.json#/cells/6/families/steinke/eps_max`; `results/runs/eval-1.report.json#/cells/7/families/steinke/eps_max`; `results/runs/eval-1.report.json#/audits_per_cell`; `results/runs/eval-1.report.json#/cells/6/families/four_atom/mean_over_true`; `results/runs/eval-1.report.json#/cells/7/families/four_atom/mean_over_true`; `results/runs/eval-1.report.json#/cells/4/families/steinke/eps_max`; `results/runs/eval-1.report.json#/cells/4/families/four_atom/eps_mean`; `results/runs/eval-1.report.json#/cells/4/true_eps`; `results/figure7b-readings.json#/figure_7b/steinke/n_100`; `results/figure7b-readings.json#/figure_7b/ours/n_100`; `results/rerun.json#/matched`
- Display values: 1e-2, 0, 3,000, 1,000, 10,000, 100,000, 7, 0.940, 0.981, 100, 0.5, 2.4, 1.423, 3.2
- Revised 2026-12-01 after the second audit: the earlier wording counted the n = 100 setting in "as in the paper's Figure 7". Bar readings and how they were taken: `results/figure7b-readings.json`.

## C11

The family-free null exceeded in more than 50 of 1,000 audits in 4 of 24 settings (51 to 56), each inside the 99 percent interval of its own exact prediction (at most 0.049).

- Label: `separately implemented local validation`
- Placement: site only; next to C2
- Evidence: `results/runs/eval-1.report.json#/cells/3/families/four_atom`; `results/runs/eval-1.report.json#/cells/6/families/four_atom`; `results/runs/eval-1.report.json#/cells/7/families/four_atom`; `results/runs/eval-1.report.json#/cells/11/families/four_atom`; `results/eval-1-validation.json#/checks`
- Display values: 50, 1,000, 4, 24, 51, 56, 99, 0.049

## C12

One sealed prediction failed: with Steinke et al.'s balanced guessing rule the GDP family exceeded in 51 and 54 of 1,000 audits on the Gaussian mechanism at n = 1,000 and 10,000, against 49 and 41 with the score rule, where we predicted no increase; no test was planned and the intervals overlap, so this is inconclusive.

- Label: `separately implemented local validation`
- Placement: site and email
- Evidence: `results/runs/eval-1.report.json#/balanced_vs_score/0/families/gdp`; `results/runs/eval-1.report.json#/balanced_vs_score/1/families/gdp`; `results/runs/eval-1.report.json#/cells/20/families/gdp/wilson95`; `results/runs/eval-1.report.json#/cells/22/families/gdp/wilson95`; `results/runs/eval-1.report.json#/cells/13/families/gdp/wilson95`; `results/runs/eval-1.report.json#/cells/14/families/gdp/wilson95`
- Display values: 51, 54, 1,000, 10,000, 49, 41

## C13

Holm-adjusted McNemar p was below 0.01 in 16 of 24 settings; the other 8 had 0 or 2 discordant audits, below the floor of 20, so the family comparison there is inconclusive.

- Label: `separately implemented local validation`
- Placement: site only
- Evidence: `results/runs/eval-1.report.json#/cells`; `PROTOCOL.md`
- Display values: 0.01, 16, 24, 8, 0, 2, 20

## C14

Every simulated exceedance count fell inside the 99 percent interval of its exact prediction, in 60 of 60 setting and family pairs with a prediction.

- Label: `separately implemented local validation`
- Placement: site only
- Evidence: `results/eval-1-validation.json#/checks`; `results/runs/eval-1.report.json#/cells`
- Display values: 99, 60

## C15

A separately written validator that imports none of the study's code recomputed every count from the stored error counts with its own numerics, passed 936 of 936 checks and rejected 11 of 11 planted corruptions.

- Label: `separately implemented local validation`
- Placement: site and email
- Evidence: `results/eval-1-validation.json#/passed`; `results/eval-1-validation.json#/checks`; `results/eval-1-validation.json#/corruption_tests`
- Display values: 936, 11

## C16

A clean rerun from a fresh environment with bytecode caches off reproduced all 24,000 audits' error counts exactly, with a largest float difference of 0, on the same laptop.

- Label: `clean rerun`
- Placement: site and email
- Evidence: `results/rerun.json#/matched`; `results/rerun.json#/counts/largest_float_difference`; `results/rerun.json#/same_machine`
- Display values: 24,000, 0

## C17

Our reimplementation, written from the paper, matched the authors' code to within 1.4e-9 in eps on 9 shared inputs and reproduced the repository's printed values 4.3013 and 1.7377.

- Label: `actual local execution`
- Placement: site and email
- Evidence: `BASELINE_FIDELITY.md`; `results/baseline/run-1.receipt.json.gz`
- Display values: 1.4e-9, 9, 4.3013, 1.7377

## C18

Figure 3(b) did not reproduce at its captioned delta = 1e-5: our 5-audit means were 1.59, 2.50 and 3.24 at n = 100, 1,000 and 10,000 against plot readings of about 1.45, 3.3 and 3.65; at delta = 1e-6 the n = 10,000 mean (3.63) matched and the n = 1,000 mean (2.82) did not.

- Label: `actual local execution`
- Placement: site methods and limits only; not in the email
- Evidence: `BASELINE_FIDELITY.md`; `results/baseline/run-1.receipt.json.gz`
- Display values: 3, 5, 1e-5, 1.59, 2.50, 3.24, 100, 1,000, 10,000, 1.45, 3.3, 3.65, 1e-6, 3.63, 2.82

## C19

We simulated 24 settings with 1,000 independent audits each (24,000 audits): five mechanisms with known true eps, n from 100 to 100,000 canaries and r = n/5 released guesses, each audit scored with three null families and Steinke et al.'s bound.

- Label: `locally frozen`
- Placement: site and email
- Evidence: `PROTOCOL.md`; `scripts/extension_config.json`; `results/freeze.json`
- Display values: 24, 1,000, 24,000, 100, 100,000, 5

## C20

The paper's Appendix A turns the strongest rejected null into (eps, delta) through that null family's own trade-off curve; the authors' repository documentation states that the bound assumes the mechanism's curve is in the searched family.

- Label: `authored diagnostic`
- Placement: site and email
- Evidence: `GAP.md`; `READ_COVERAGE.json`
- Display values: none

## C21

Not run: the paper's DP-SGD audit on CIFAR-10 (it needs a GPU), composed mechanisms, any check of whether a published audit searched a family that did not contain its mechanism, and a rerun on a second machine.

- Label: `unrun`
- Placement: site and email
- Evidence: `PROTOCOL.md`; `results/rerun.json#/same_machine`
- Display values: none

## C22

The first of those 1,000 audits got 67 of its 200 released guesses wrong; from that one count the GDP-family audit reported eps 0.903, above the true 0.79998, and the family-free audit reported 0.431.

- Label: `separately implemented local validation`
- Placement: site only; the saved example on the first screen, after C1 and C2 (added in the site stage)
- Evidence: `results/runs/eval-1/P-laplace0.8-n1000.json#/audits/0/u`; `results/runs/eval-1/P-laplace0.8-n1000.json#/per_u/67/gdp/eps`; `results/runs/eval-1/P-laplace0.8-n1000.json#/per_u/67/gdp/exceeds`; `results/runs/eval-1/P-laplace0.8-n1000.json#/per_u/67/four_atom/eps`; `results/runs/eval-1/P-laplace0.8-n1000.json#/per_u/67/four_atom/exceeds`; `results/eval-1-validation.json#/checks`; `results/rerun.json#/matched`
- Display values: 1,000, 67, 200, 0.903, 0.79998, 0.431

## C23

At delta = 1e-4 on randomized response, this study does not match the paper's Figure 7(a). At n = 100 Steinke et al.'s bound averaged 1.436 over 1,000 audits against a bar at about 2.40, and the family-free null 1.460 against about 2.61 for the paper's method. From n = 1,000 to 100,000 Steinke et al.'s bound averaged 2.555 to 2.901, 0.46 to 0.75 above its bars, while the family-free null averaged 2.613 to 3.140, within 0.28 of the bars for the paper's method (true eps 3.2). Its lead over Steinke et al. is smaller here than in the figure. This is a difference from a published figure; cause not checked.

- Label: `clean rerun`
- Placement: site only, under "Reproduction method and limits" beside C10; not in the email (a difference from the paper's figure, like C10 and C18)
- Evidence: `results/runs/eval-1.report.json#/cells/8/delta`; `results/runs/eval-1.report.json#/cells/8/n`; `results/runs/eval-1.report.json#/cells/8/families/steinke/eps_mean`; `results/runs/eval-1.report.json#/audits_per_cell`; `results/figure7a-readings.json#/figure_7a/steinke/n_100`; `results/runs/eval-1.report.json#/cells/8/families/four_atom/eps_mean`; `results/figure7a-readings.json#/figure_7a/ours/n_100`; `results/runs/eval-1.report.json#/cells/9/n`; `results/runs/eval-1.report.json#/cells/11/n`; `results/runs/eval-1.report.json#/cells/9/families/steinke/eps_mean`; `results/runs/eval-1.report.json#/cells/10/families/steinke/eps_mean`; `results/runs/eval-1.report.json#/cells/11/families/steinke/eps_mean`; `results/figure7a-readings.json#/differences/steinke_minus_bar/n_10000`; `results/figure7a-readings.json#/differences/steinke_minus_bar/n_1000`; `results/runs/eval-1.report.json#/cells/9/families/four_atom/eps_mean`; `results/runs/eval-1.report.json#/cells/11/families/four_atom/eps_mean`; `results/figure7a-readings.json#/differences/four_atom_minus_ours_bar/n_1000`; `results/runs/eval-1.report.json#/cells/8/true_eps`; `results/figure7a-readings.json#/differences/lead_over_steinke`; `results/rerun.json#/matched`
- Display values: 1e-4, 7, 100, 1.436, 1,000, 2.40, 1.460, 2.61, 100,000, 2.555, 2.901, 0.46, 0.75, 2.613, 3.140, 0.28, 3.2
- Added 2026-12-01 after the fourth audit, which found that Figure 7(a) had not been compared. Bar readings and how they were taken: `results/figure7a-readings.json`.

## C24

On the Gaussian mechanism at delta = 1e-5 with r = n/5, this study does not match the paper's Figure 5(b). With the balanced guessing rule the figure uses, the GDP family averaged 3.567 and 4.123 over 1,000 audits at n = 1,000 and 10,000, 0.69 and 0.50 below the bars for the paper's method (about 4.26 and 4.62), while Steinke et al.'s bound averaged 1.550 and 1.782, within 0.11 of its bars. With the score rule the GDP family sat 0.36 to 0.67 below the bars at n = 100 to 100,000. The figure's true-eps line reads about 4.77; the closed form at delta = 1e-5, used here, is 4.377. This is a difference from a published figure; cause not checked.

- Label: `clean rerun`
- Placement: site only, under "Reproduction method and limits" beside C18 (the setting of C9); not in the email (a difference from the paper's figure, like C10, C18 and C23)
- Evidence: `results/runs/eval-1.report.json#/cells/20/delta`; `results/runs/eval-1.report.json#/cells/20/r`; `results/runs/eval-1.report.json#/cells/20/rule`; `results/runs/eval-1.report.json#/cells/20/families/gdp/eps_mean`; `results/runs/eval-1.report.json#/cells/22/families/gdp/eps_mean`; `results/runs/eval-1.report.json#/audits_per_cell`; `results/figure5b-readings.json#/differences/gdp_minus_ours_bar/balanced_rule`; `results/figure5b-readings.json#/figure_5b/ours/n_1000/seen_through_legend`; `results/figure5b-readings.json#/figure_5b/ours/n_10000/seen_through_legend`; `results/runs/eval-1.report.json#/cells/20/families/steinke/eps_mean`; `results/runs/eval-1.report.json#/cells/22/families/steinke/eps_mean`; `results/figure5b-readings.json#/differences/steinke_minus_bar/balanced_rule`; `results/figure5b-readings.json#/differences/gdp_minus_ours_bar/score_rule`; `results/runs/eval-1.report.json#/cells/12/n`; `results/runs/eval-1.report.json#/cells/15/n`; `results/figure5b-readings.json#/figure_5b/true_eps_line`; `results/runs/eval-1.report.json#/cells/12/true_eps`; `results/rerun.json#/matched`
- Display values: 1e-5, 5, 3.567, 4.123, 1,000, 10,000, 0.69, 0.50, 4.26, 4.62, 1.550, 1.782, 0.11, 0.36, 0.67, 100, 100,000, 4.77, 4.377
- Added 2026-12-01 after the fifth audit, which found that Figure 5(b) had not been compared. Bar readings and how they were taken: `results/figure5b-readings.json`. The score-rule cells (12 to 15) cover n = 100 to 100,000; the balanced-rule cells (20 and 22), the figure's own rule, exist only at n = 1,000 and 10,000.
