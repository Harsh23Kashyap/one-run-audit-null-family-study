# UI spec: study-002 site

Written before any markup or styles. The direction comes from the research object: a one-run privacy audit is a measuring instrument, and this study calibrates it against mechanisms whose true eps is known.

## Audience and job

- Primary reader: the paper's authors and people who audit differentially private systems. They know f-DP and one-run auditing; they want to see the setup, the numbers with their denominators, and how to check them, in a few minutes.
- Secondary reader: a reader who is not a privacy specialist. They need the question in one sentence and the result in one more.
- The page's single job: show what the one-run audit reports when its null family does not contain the mechanism, beside the control on the same audits, and let a reader open any one of the 24,000 simulated audits and check it.

## Direction (Unslop five lines)

- Product: an independent study of "Tight Privacy Audit in One Run" that measures the audit against known truths and lets a reader inspect each simulated audit.
- Character: exact, unhurried, plain-spoken.
- World: a calibration bench. Readings, a reference value, and the mark a technician makes when a reading falls outside it.
- Moments: the calibration mirror chart (below), and the two readings of the saved example set large in mono.
- Signature: the true-eps reference line. It appears in the chart, as a thin rule under the reference value in the evidence table, and nowhere else.

## Type pairing

- Atkinson Hyperlegible Next (variable, weights 400 to 600) for text, headings and controls.
- Atkinson Hyperlegible Mono (variable, 400 and 500) for readings, counts and the audit number only. Its digits are drawn to stay distinct (0 from O, 1 from l), which matters when a reader compares 0.903 with 0.79998.
- Both are OFL 1.1, self-hosted as latin subsets (34 KB and 18 KB). No CDN.
- Scale (rem, base 16 px): 0.8125, 0.875, 1, 1.25, 1.5625, 2.25. Line height 1.6 for body, 1.2 for headings. Weights 400 and 500, 600 only for the H1. Sentence case everywhere, no tracking on small text, no italic. Body measure capped at 68ch.
- Numbers use `font-variant-numeric: tabular-nums` and keep the precision of the claim they come from. Exponent figures (1e-5, 2.2e-252) never break at their hyphen: the build wraps them in a no-wrap span, and the sentence's text stays the claim's text.

## Palette (measured with `python3 -m prt contrast website/palette.json`)

A graphite ramp with a slight cool tint, and one accent: petrol teal, a deep muted blue-green, the mark on a reading that falls outside the reference. It marks readings above the true eps (chart stems, the table's reading and its verdict) and the border of a rejected audit number. A reading above the true eps means the audit overstated eps in that run; the copy frames the mismatch as a difference in setup, never an error in the paper, so the accent is not an alarm colour. The teal reaches 4.5 to 1 as text, so stems, the border and accent text share one value in each scheme; its only other use is the text-selection highlight, that value at 22 percent. Buttons, the focus ring and the radio dot are ink, not accent, so the teal keeps one meaning (focus and the radio dot were accent until the review of 2026-12-01 in `UNSLOP_REVIEW.md`).

Changed four times on 2026-12-01: three times because the design registry gained an entry near the accent while this site had none, and once because the replacement fell in a banned palette. The first accent, oxide red #a5341e, sat at CIEDE2000 3.6 from an entry added after the first design stage, under the registry check's minimum of 15, and amber #b07200 replaced it. An entry added at 08:01 IST sat at 10.4 from amber, so plum #9a3a8f replaced amber. An entry added at 09:07 IST sat at 13.0 from plum, so violet #6a2bb5 replaced plum and was claimed at 09:57 IST with `python3 -m prt registry-claim website/design-entry.json`, which checks and records the entry in one locked step. The violet was a saturated electric purple, one of the saturated palettes that the design checklist in reference 3 bans, so petrol teal #0c616e replaced it and was claimed the same way at 10:18 IST. It is 18.1 to 55.0 from the six other entries. The teal is also darker than the neutral stems in light mode (lightness 37 against 54) and lighter in dark mode (71 against 57), so the two stay apart without relying on hue.

| Role | Light | Dark | Contrast on page / panel |
| --- | --- | --- | --- |
| Page | #f4f6f6 | #121719 | |
| Panel | #ffffff | #1a2023 | |
| Body text | #1a2228 | #e5e9eb | 14.85 / 16.11 light; 14.79 / 13.48 dark |
| Secondary text | #48535b | #b3bcc1 | 7.27 / 7.88; 9.36 / 8.53 |
| Muted text | #56616a | #98a2a8 | 5.84 / 6.34; 6.94 / 6.33 |
| Accent stems, rejected-input border | #0c616e | #74b8c2 | 6.56 / 7.12; 8.07 / 7.36 (3:1 needed) |
| Accent text | #0c616e | #74b8c2 | 6.56 / 7.12; 8.07 / 7.36 |
| Focus ring (ink) | #1a2228 | #e5e9eb | 14.85 / 16.11; 14.79 / 13.48 (3:1 needed) |
| Neutral stems, control borders | #77828a | #7f8a91 | 3.62 / 3.93; 5.12 / 4.66 (3:1 needed) |
| Button | #1a2228 with #ffffff | #e5e9eb with #121719 | 16.11; 14.79 |

Hairlines between sections are the body text color at 10 percent opacity; they are decoration and carry no meaning. No gradients, glows or coloured shadows. Shadows are not used.

## Spacing

4 px grid. Steps: 4, 8, 12, 16, 24, 32, 48, 64. Inside a group 8 to 16, between groups 24 to 32, between page sections 64. Panels pad 24 (16 on phones). Controls are 40 px tall with 12 px horizontal padding. Radius: controls 8, panels 12, nothing is a pill.

## Layout archetype

Split first screen. Left column (half the width at desktop): study line, H1 that states the question, the finding (C1) with its control (C2) and the control's limit (C11) beside it, the saved example (C22) and one action. Right column (the other half): the calibration mirror for the primary setting with the saved example selected. Below: the audit inspector at full width (setting picker, audit stepper, family comparison, evidence table, export), then the paper and our work side by side (the reproduction disclosure in the paper's half, the extension's other settings in ours; both start open when the halves sit side by side and closed when they stack, so the columns end close together on desktop and the stacked page stays short at large text), then methods and limits, the inspector, evidence, and sources and licenses as disclosures at full width under both halves, since they apply to both. Tablet and phone stack in reading order; the chart follows the text and drops to 260 px tall. The readings table turns into one block per family (family and reading on one line, the verdict and search status under them) when its box is narrower than 40rem, which covers phones and tablets at 200 percent text; a container query measures the box, so the switch follows text size. The table roles are set in the markup, so the stacked rows still read as a table to screen readers.

```
+------------------------------------------------------------+
| study line                                                 |
| H1 question          |  calibration mirror (primary)        |
| finding C1           |   GDP readings   |  ref line         |
| control C2 + C11     |   -------------- + -------------     |
| saved example C22    |   family-free    |                   |
| [Inspect this audit] |                                      |
+------------------------------------------------------------+
| inspector: setting  audit  compare  | evidence table | export |
+------------------------------------------------------------+
| the paper + reproduction  |  our work + extension          |
+------------------------------------------------------------+
| methods | inspector | evidence | sources (two columns)      |
+------------------------------------------------------------+
```

## Signature visualisation: the calibration mirror

Drawn from the research object itself. For one setting, each audit's error count u (wrong guesses among the r released guesses) becomes one eps reading per null family. The chart draws one stem per distinct u at the eps that family reports for it, with stem height proportional to how many of the 1,000 audits had that u. Family A rises above a shared horizontal axis, family B hangs below it, so the same audits are read twice. A vertical rule marks the true eps of the mechanism. Stems to its right are readings above the truth and take the accent; stems to its left stay neutral. The selected audit's two stems are outlined in ink and joined by a thin connector, which shows that one count gives two different readings depending on the family searched. Axis labels are muted, ticks are eps values, the axis title says "eps reported by the audit". A text summary under the chart states the same counts for screen readers and for anyone who does not read charts.

Every number in the chart and inspector is a field of `data.json`, which `build/project_data.py` projects from the validated run records (`results/runs/eval-1/`, validation `results/eval-1-validation.json`) and `build/check_projection.py` compares back field by field. Every number in the page's sentences is a claim sentence from `claims.json`, inserted at build time so the two cannot drift.

## Control states

- Setting select, audit number input, Previous and Next buttons, family radio group, Replay, Pause, Reset, Export.
- States: default, hover (surface step, 120 ms colour change), focus-visible (2 px ink ring, 2 px offset), active (surface step down), disabled (muted text, no pointer; Previous at audit 1, Next at audit 1,000, Pause when not playing), invalid input (message under the field, the previous audit stays selected).
- Loading: the inspector region shows "Loading saved results" with `aria-busy="true"` and keeps its height. Error: a sentence that says the saved results could not be loaded, and a Retry button. Storage denied or corrupt: preferences fall back to the primary setting and the saved example.
- Hover is a bonus: everything works by keyboard; chart stems are not the only way to pick an audit.

## Motion

One motion, user-started: "Replay the 1,000 audits" adds the audits to the mirror in run order, 40 batches of 25 at 150 ms (6 s), with a live count of readings above the truth for each family. It can be paused and reset, stops at the end, and pauses when the tab is hidden. Under `prefers-reduced-motion: reduce` the Replay controls are hidden and the full chart is shown. No entrance motion, no looping, no parallax. Hover and press use colour and a 1 px surface step only, ease-out, 120 ms.

## Copy tone

Plain and specific. Claim sentences are used as written. Headings name what the section holds ("What the paper does", "What we measured"), and a heading over a claim names that claim's own setting (mechanism, delta or figure), so no claim sits under a heading about another condition. The mismatch is a difference in setup, never "an error in the paper"; the page leads with the setup (C0). Labels and buttons have no trailing periods and no exclamation marks. Every count carries its denominator. Limits sit next to the claim they limit (C11 beside C2).

## References used and the decision each informed

1. The paper's Figures 3 and 5, which draw the true eps as a dashed line over the audited values (noted in the reading stage): the true-eps reference line is the anchor of the chart and the site's signature.
2. Unslop by Damir Sokolovsky (`toolkit/references/unslop-src`, commit 620163e, CC BY 4.0), SKILL.md and references/signs.md: quiet chrome with one accent used for one meaning, a mirrored comparison as the one main chart, weights 400 and 500, sentence case, numbers in one format with tabular figures, no entrance motion.
3. A private frontend design checklist kept by the site's builder: its banned palettes and five default looks ruled out cream with a serif and terracotta, which this subject drifted toward in a first sketch, so the page uses a cool graphite ramp and a sans, and later ruled out the electric violet tried on 2026-12-01 in favour of a muted teal; its self-check rows set the reading measure, the focus ring and hover as a bonus.
4. The package standard's website section (`toolkit/templates/PACKAGE_STANDARD.md`): first-screen contents, the disclosure list, provenance on exports and the checker.
5. The toolkit QA runner (`toolkit/qa/qa.mjs`): it tests 200 and 250 percent text, a one-shot 503 and Retry, denied storage and a hidden tab, so the layout uses relative units, the inspector keeps its height while loading, and playback listens for `visibilitychange`.

## Not in scope

That checklist's floating toolbar, edit bar and print widget are for self-contained theme files and are not used on a public study page. No images are generated; the chart is the visual.

## Presentation refinement, 29 December 2026

This amendment records changes to the original specification above rather than rewriting its baseline. The calibration-bench direction, mirrored readings, sources, fixed claims and study scope remain.

- Buttons, setting select and the audit input now have a 44 px minimum height, replacing the original 40 px minimum. Button colour changes do not interpolate through low-contrast intermediate states.
- Chart labels use 14 px SVG units at the default text size. The viewBox follows container width and root text size; the SVG has a relative minimum width and height. At enlarged text sizes it scrolls within a named keyboard-focusable region, keeping the full axis and its last tick visible without widening the page.
- Replay also pauses when focus leaves its controls or the chart leaves the viewport. Its rapidly changing legend is not a polite live region while playing. The summary explicitly distinguishes the selected audit's saved table from the subset of audits currently drawn.
- A raw data digest in the built HTML identifies this release's data response. The browser refuses a mismatch and offers Retry. Export provenance continues to use the original canonical data hash; these are two distinct identifiers.
- The evidence link points to the sanitized public rerun receipt, and the source link belongs in the footer. Scientific records, private-input gates, claim sentences and required third-party notices are unchanged.
