# Third-party notices: study-002

Covers the whole package: what the site ships, what the build and research environments install, what the QA run used, and what is cited only. The study's own code is MIT (`LICENSE`).

## Used as a method, not copied

- Unslop by Damir Sokolovsky (https://heydamir.design/unslop, https://github.com/heydamir/unslop), commit 620163e, licensed CC BY 4.0. Its SKILL.md and references/signs.md were the checklist for the site's design review (`website/UI-SPEC.md`, `website/UNSLOP_REVIEW.md`). No Unslop text, code or image is copied into the site. Credit, as the license asks: "unslop by Damir Sokolovsky (@heydamir), CC BY 4.0". The site's sources section carries the same credit.

## Shipped with the site (`website/dist/`)

- Atkinson Hyperlegible Next, latin subset, variable weight (`website/src/fonts/atkinson-hyperlegible-next-latin-wght-normal.woff2`), Copyright 2020-2024 The Atkinson Hyperlegible Next Project Authors, SIL Open Font License 1.1. Taken from the Fontsource package `@fontsource-variable/atkinson-hyperlegible-next` 5.3.0. License text: `website/public/licenses/LICENSE-OFL-atkinson-hyperlegible-next`.
- Atkinson Hyperlegible Mono, latin subset, variable weight (`website/src/fonts/atkinson-hyperlegible-mono-latin-wght-normal.woff2`), Copyright 2020-2024 The Atkinson Hyperlegible Mono Project Authors, SIL Open Font License 1.1. Taken from `@fontsource-variable/atkinson-hyperlegible-mono` 5.3.0. License text: `website/public/licenses/LICENSE-OFL-atkinson-hyperlegible-mono`.
- The two license files are kept verbatim and without a file extension, so the package's prose scanner does not ask for edits to third-party text.

## Build tools (not shipped)

From `website/package-lock.json`: Vite 7.3.8 (MIT), TypeScript 5.9.3 (Apache-2.0), esbuild 0.28.2 (MIT), Rollup 4.69.1 (MIT), PostCSS 8.5.34 (MIT), with their own dependencies under their own licenses.

## Research environment

From `environment/pyproject.toml`: numpy 2.5.5 (BSD-3-Clause), scipy 1.18.1 (BSD-3-Clause), pytest 9.2.0 (MIT).

## Cited, not redistributed

- Zihang Xiang, Tianhao Wang, Hanshen Xiao, Yuan Tian and Di Wang, "Tight Privacy Audit in One Run", arXiv 2509.08704v2.
- Thomas Steinke, Milad Nasr and Matthew Jagielski, "Privacy Auditing with One (1) Training Run", NeurIPS 2023, arXiv 2305.08846v1. `src/famaudit/steinke.py` reimplements the bound from the code listing in that paper's appendix; no text or file from the paper's source is in the package's public files.
- The authors' repository, https://github.com/zihangxiang/tight-privacy-audit-in-one-run at commit 4d0a20a, has no license. It was read and run in `private/` for comparison only; none of its code is in the study's code or the site.

## QA tools (in the shared toolkit, not shipped)

The local QA run (`qa/qa-report.json`) used the toolkit's runner with Playwright, axe-core and Lighthouse under their own licenses. None of their code is in this package or the site.
