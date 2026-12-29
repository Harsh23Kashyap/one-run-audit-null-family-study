# One-run privacy audits when the null family does not contain the mechanism

An independent study of "Tight Privacy Audit in One Run" (Xiang, Wang, Xiao, Tian and Wang, arXiv 2509.08704v2). It reimplements the paper's Theorem 2 tail bound from the paper, checks it against the authors' code, runs one sealed extension, and ships a static website that lets a reader inspect every simulated audit.

**[Open the study website](https://harsh23kashyap.github.io/one-run-audit-null-family-study/)** · [Paper](https://arxiv.org/abs/2509.08704) · [Findings and limits](FINDINGS.md) · [Website build guide](website/README.md)

The website is public and needs no account. Choose a setting, compare the same saved audit under two null families, and download its record. The checker below can compare that download with both the website projection and the original saved run.

## The question

The paper's Gaussian experiments search the GDP family, which contains the Gaussian mechanism; this study asks what a one-run audit reports when the searched family does not contain the mechanism.

## The finding, with the control beside it

- In 1,000 simulated one-run audits of a Laplace mechanism whose true eps is 0.79998 at delta = 1e-5 (1,000 canaries, 200 released guesses, 95 percent confidence), the audit that searched the Gaussian (GDP) null family reported an eps above the true eps in 878 of 1,000 (Wilson 95 percent interval 0.856 to 0.897).
- On the same 1,000 audits, the family-free (eps, delta) null, which assumes nothing about the mechanism's trade-off curve, reported an eps above the true eps in 41 (Wilson 95 percent interval 0.030 to 0.055; exact prediction 0.037).
- Limit next to the control: the family-free null exceeded in more than 50 of 1,000 audits in 4 of 24 settings (51 to 56), each inside the 99 percent interval of its own exact prediction (at most 0.049).
- Where the searched family contains the mechanism, as in the paper's Gaussian experiments, the results agree with the paper: the GDP family on the Gaussian mechanism exceeded in 49, 41 and 53 of 1,000 audits at n = 1,000, 10,000 and 100,000.
- One sealed secondary prediction failed (balanced against score guessing rule: 51 and 54 against 49 and 41 of 1,000); it is reported as inconclusive in `FINDINGS.md`.

## What was reproduced, extended and built

- Reproduced: the tail bound and eps search, written from the paper (no code from the authors' repository, which has no license). On 9 shared inputs our eps matched the authors' code to within 1.4e-9. Figure 3(b) did not reproduce at its captioned delta (`BASELINE_FIDELITY.md`, T3). On randomized response the study's values differ from the paper's Figure 7(b) (delta = 1e-2) at n = 100 and agree with it from n = 1,000 on. They differ from Figure 7(a) (delta = 1e-4): at n = 100 both bounds sit below its bars, and from n = 1,000 on Steinke et al.'s bound sits 0.46 to 0.75 above its bars. On the Gaussian mechanism at delta = 1e-5 they differ from Figure 5(b): Steinke et al.'s bound sits within 0.12 of its bars from n = 1,000 on, while the GDP family sits 0.36 to 0.69 below the bars for the paper's method. Bar readings are in `results/figure5b-readings.json`, `results/figure7a-readings.json` and `results/figure7b-readings.json`; the cause of these differences was not checked (`FINDINGS.md`, Secondary results).
- Extended and measured: 24 settings x 1,000 audits (five mechanisms with known true eps, n from 100 to 100,000, three null families plus Steinke et al.'s bound), under a protocol sealed before any evaluation seed was used (`PROTOCOL.public.md`, `results/freeze.json`).
- Application: `website/` is a static page. Pick a setting and an audit, see the readings of all 1,000 audits, compare the GDP family with the family-free or Laplace family, and download the record with provenance; `website/tools/check_export.py` checks a downloaded record.

## Layout

| Folder | Contents |
|---|---|
| `src/famaudit/` | the reimplementation (pairs, tail bound, family search, simulation, statistics) |
| `scripts/` | baseline, development check, the sealed runner and the report writer |
| `tests/` | 34 pytest tests |
| `validate/` | the separate validator and the rerun comparer (import nothing from `src/` or `scripts/`) |
| `results/` | first outputs, validation and rerun records |
| `website/` | site source and the built `website/dist/` |
| `environment/` | `pyproject.toml` and `uv.lock` |

## How to run

```
cd environment && uv sync --frozen --no-install-project && cd ..
environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests
environment/.venv/bin/python -B validate/validate_eval.py --run results/runs/eval-1
environment/.venv/bin/python -B validate/compare_rerun.py --a results/runs/eval-1 --b results/runs/rerun-1
```

Expected: `34 passed`; `936 of 936 checks ok; corruption tests rejected 11 of 11`; the comparer prints 0 differences. Both validator commands only print.

Rerun the evaluation into a new folder (5 min 47 s and 5 min 51 s of wall time for the two runs on the study laptop):

```
environment/.venv/bin/python -B scripts/run_extension.py --out results/runs/rerun-2
environment/.venv/bin/python -B validate/compare_rerun.py --a results/runs/eval-1 --b results/runs/rerun-2
```

The runner refuses to start if a sealed file changed or the output folder exists. The protocol's own command adds a network-denied sandbox and an empty environment; see `PROTOCOL.public.md` (Methods).

Build and preview the site:

```
cd website && npm ci && npx tsc --noEmit && npx vite build && npm run check && npm run preview
```

`SITE_BASE` sets the base path (default `./`). The preview binds 127.0.0.1. In this public tree the data step of `npm run build` stops, because two of the files it hash-checks (the sealed protocol and the run receipt) are kept private (`PUBLIC_REDACTIONS.md`); `npx tsc && npx vite build` skips that step and uses the committed `website/public/data.json`.

## Evidence labels

- Primary, control and every exceedance count: `separately implemented local validation` (`results/eval-1-validation.json`) and `clean rerun` (`results/rerun.public.json`).
- Ratios to Steinke et al.: `clean rerun`.
- Baseline and Figure 3(b): `actual local execution`.
- Protocol and cohort: `locally frozen`.
- Website: original supplied QA record, `locally QA checked` (44 of 44 checks). The [live website](https://harsh23kashyap.github.io/one-run-audit-null-family-study/) and [publication workflow](https://github.com/Harsh23Kashyap/one-run-audit-null-family-study/actions/workflows/pages.yml) track the hosted presentation; website revisions do not imply a new scientific rerun.

## Limits

- Simulations of single mechanisms with known true eps; no DP-SGD or real training run, and no check of whether any published audit searched a family that did not contain its mechanism.
- The clean rerun used the same laptop; a second machine is untested.
- Two guessing rules, five mechanisms, one confidence level, r = n/5 throughout.
- The validator did not recompute Steinke et al.'s values; ratios rest on stored values that the rerun reproduced exactly.
- Public copies: `PUBLIC_REDACTIONS.md` lists four files published with a local path prefix replaced, two receipts kept private, and `SELECTION.public.md` and `SOURCES.public.md`, published without private working records.

## Licenses and credits

Our code is MIT (`LICENSE`). Fonts are under the SIL Open Font License 1.1; build tools and Python packages keep their own licenses (`THIRD_PARTY_NOTICES.md`, `DATA_AND_LICENSES.md`). The paper is cited, not redistributed. The design review used "unslop by Damir Sokolovsky (@heydamir), CC BY 4.0".

Built by Harsh Kashyap.

An independent study of "Tight Privacy Audit in One Run"; not affiliated with or endorsed by its authors.
