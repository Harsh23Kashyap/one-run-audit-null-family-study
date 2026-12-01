# Data and licenses: study-002

## Data

- No external dataset. Every audit is a simulation of a mechanism with a known true eps (Laplace, Gaussian, sub-sampled Gaussian, randomized response), seeded from base 20261201 as sealed in `scripts/extension_config.json`.
- `results/runs/eval-1/`: the run of record, 24 settings x 1,000 audits, one JSON record and one gzip receipt per setting. `results/runs/rerun-1/`: the clean rerun. `results/baseline/` and `results/dev/`: baseline and development checks.
- `website/public/data.json` and `website/dist/data.json` (409,695 bytes, identical; sha256 6b5beaf2de70226b494288fef0729154a0a660dc144b16a9efbf68a7674d55c3) are projected only from records listed in `results/eval-1-validation.json` by `website/build/project_data.py`.
- `results/figure5b-readings.json`, `results/figure7a-readings.json` and `results/figure7b-readings.json`: bar heights read from Figures 5(b), 7(a) and 7(b) of the paper (pages 10 and 11 rendered at 400 dpi), next to this study's values for the same settings. They are readings of a published figure, not run outputs. The rendered page images, and the scripts in `private/notes/` that read Figures 5(b) and 7(a), are not published.
- These outputs are released under the same MIT license as the code.

## Licenses

| Item | License | Where |
|---|---|---|
| Study code, tests, validators, site code, text | MIT | `LICENSE` |
| Atkinson Hyperlegible Next and Mono font files | SIL Open Font License 1.1 | `website/public/licenses/` |
| numpy 2.5.5, scipy 1.18.1 | BSD-3-Clause | installed from `environment/uv.lock`, not redistributed |
| pytest 9.2.0 | MIT | installed from `environment/uv.lock`, not redistributed |
| Vite, TypeScript, esbuild, Rollup, PostCSS | MIT or Apache-2.0 | installed from `website/package-lock.json`, not shipped |
| The paper, arXiv 2509.08704v2 | arXiv distribution license | cited only; the PDF is not in the public release |
| The authors' repository at commit 4d0a20a | no license file | read and run privately for comparison; nothing copied into the study or the site |

Full notices: `THIRD_PARTY_NOTICES.md`.
