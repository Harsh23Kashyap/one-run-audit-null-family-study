# Study site

Static site for the study of "Tight Privacy Audit in One Run". It shows the paper's method, what was reproduced, the extension's result, and an inspector for every simulated audit, with a downloadable record and a checker.

[Open the public website](https://harsh23kashyap.github.io/one-run-audit-null-family-study/) · [Repository guide](../README.md) · [Publication workflow](https://github.com/Harsh23Kashyap/one-run-audit-null-family-study/actions/workflows/pages.yml)

Build the public website from this folder (Node 24 and Python 3 were used):

```
npm ci
npx tsc --noEmit
npx vite build
npm run check
```

This uses the committed public projection and checks every saved setting and claim against the published records. Its rerun reference points to the existing sanitized `results/rerun.public.json`; numerical results are unchanged.

Full data regeneration via `npm run build` requires the original private protocol and execution receipt. Its strict input-hash gate remains in place and intentionally stops in this public derivative. See `PUBLIC_REDACTIONS.md`; no private input or scientific result is reconstructed by the website build. Set `SITE_BASE` to the path served by the host (default `./`).

Files:

- `build/project_data.py` writes `public/data.json` from `claims.json` and the validated run records in `results/runs/eval-1/`, and copies `tools/check_export.py` next to it.
- `build/check_projection.py` compares every field of `dist/data.json` and every claim sentence in `dist/index.html` back to the sources, and fails if a claim is missing from the page or shown twice. Exponents such as 1e-5 sit in no-wrap spans, so it compares each sentence with its tags removed.
- `src/base.css` holds the layout and accessibility defaults from the site starter; `src/styles.css` is this site's design on top of it.
- `tools/check_export.py` checks a downloaded audit record against `data.json`, and against the raw run records with `--run`.
- `vite.config.ts` binds the built page to the exact public `data.json` bytes. The browser checks this release digest before displaying saved readings; it is separate from the canonical data hash carried in exports. It detects a mismatched or altered data response, not an independently compromised page and data bundle.
- `UI-SPEC.md` is the design spec, `palette.json` the declared colour pairs, `design-entry.json` the design registry entry, `qa.config.json` the QA runner's configuration, `UNSLOP_REVIEW.md` the screenshot review.
- `claims-allow.txt` lists the numbers on the page that are identifiers or version labels rather than results.

Fonts: Atkinson Hyperlegible Next and Atkinson Hyperlegible Mono (latin subsets, SIL Open Font License 1.1, from the Fontsource packages at version 5.3.0). Their licenses ship in `public/licenses/`.

Replay starts only when requested, stops after the saved sequence, and pauses when the tab is hidden, focus leaves its controls or the chart leaves the viewport. Reduced motion shows the complete static comparison. At large text sizes, the chart keeps its labels readable in a named horizontal scrolling region.
