# Unslop review: study-002 site

Method: Unslop by Damir Sokolovsky (CC BY 4.0, `toolkit/references/unslop-src`, commit 620163e), SKILL.md and references/signs.md. The screenshots were opened as images, not judged from the code. Direction (product, character, world, moments, signature) is in `UI-SPEC.md`.

## Runs

| QA run (UTC, 2026-11-30) | Result | What changed before it |
| --- | --- | --- |
| 21:49 | 41 passed, 1 failed: phone 250% text overflow (source list items and the repository link) | first build |
| 21:50 | 42 passed | long links and list items may wrap; grid children may shrink |
| 21:54 | 42 passed | Unslop fixes 1 to 9 below |
| 21:57 | 42 passed | Unslop fix 10 and the copy edits |
| 00:54 (2026-12-01) | 42 passed, 2 failed: text squeezed into a narrow column at 200% (tablet) and 250% (phone) text, a check the runner gained after the 21:57 run | narrowed C10; skip link and focus ring (review of 2026-12-01, below) |
| 00:59 (2026-12-01) | 44 passed | fix 11, the ink radio dot (fix 12) and the status-box change below |
| 01:49 (2026-12-01) | 44 passed | amber accent (fix 14), setting headings (fix 15), stacked readings table (fix 16), whole exponents (fix 17), the starter's `src/base.css` |
| 01:54 (2026-12-01) | 44 passed | command flags kept whole (fix 17), study-wide disclosures under both halves (fix 18), legend alignment (fix 19) |
| 01:56 (2026-12-01) | 44 passed | heading wording from the copy review (fix 20) |
| 02:02 (2026-12-01) | 44 passed | reproduction disclosure open by default (fix 18) |
| 02:05 (2026-12-01) | 44 passed | DP-SGD, CIFAR-10 and f-DP kept whole (fix 17) |
| 03:08 (2026-12-01) | 44 passed | plum accent and the 404 page's ink focus ring (fix 21); C23 under its own Figure 7(a) heading |
| 04:33 (2026-12-01) | 44 passed | violet accent (fix 22); C24 under its own Figure 5(b) heading; the halves' disclosures open only when the halves sit side by side (fix 23); distinct link text for the two font licenses (fix 24) |
| 04:49 (2026-12-01) | 44 passed | petrol teal accent (fix 25) |

Every earlier report is in `qa/history/`; the last is `qa/qa-report.json`. Lighthouse (localhost lab run, not hosted PageSpeed) on the last run: performance 100 and accessibility 100 on mobile and desktop; CLS 0 on both (0.011 on desktop in the 21:57 run; the runner's limit is 0.05). The SEO score of 60 comes from the deliberate `noindex`.

## Screenshots reviewed

From `qa/screenshots/` after the 21:50 run: `desktop-home.png`, `desktop-expanded.png`, `desktop-dark.png`, `phone-home.png`, `phone-404-250.png`, with crops of the first and second screens in `qa/review/`. After the fixes: the same files from the 21:54 and 21:57 runs (`qa/review/*-pass2.png`, `*-pass3.png`, `*-final.png`).

## Signs found and fixes

| # | Sign (signs.md group) | Where | Fix | Status |
| --- | --- | --- | --- | --- |
| 1 | First screen not composed as a whole (Layout) | Desktop 1440 by 900: the saved example and its action sat below the fold, and an empty band ran down the left column beside the chart | Claim column and chart share the width equally; the saved example (C22) and "Inspect this audit" moved under the control in the claim column; the first screen now holds the question, finding, control and its limit, saved example, action and the chart | fixed |
| 2 | Every element highlighted (Surfaces and color) | Legend counts and the setting summary counts were all in the accent | Counts are ink; the accent is kept for readings above the true eps (chart stems, the table's reading and verdict) and, until the review of 2026-12-01, the focus ring | fixed |
| 3 | Numbers in mixed formats (Type) | Legend set "878 of 1,000" entirely in large mono, so "of" was a figure | Only the count is a large mono figure; "of 1,000 above the true eps" is body text | fixed |
| 4 | Rows with different heights (Spacing) | Controls: the Next button wrapped under Previous and the setting name was cut at "(pr" | Setting select spans the panel; audit stepper and family choice share the second row | fixed |
| 5 | Chart label collision (Components) | "true eps 0.79998" sat on the tallest stems | Bands start lower; the label sits above the stems | fixed |
| 6 | Chart text under 11 px (Layout, small screens) | On a 390 px phone the chart's labels scaled down to about 6 px | The viewBox follows the rendered width, so labels draw at 12 to 13 px on every screen; the chart redraws on resize | fixed |
| 7 | Capitalised label mid-sentence (Copy) | "and the Family-free null in 41" | Lower-case family names inside sentences | fixed |
| 8 | Heavy weight in a table (Type) | Row headers rendered at the browser's bold | Table headers at 500 | fixed |
| 9 | Big empty area (Layout) | Below the fold, the paper and our work ran as one 72-character column with the right half of the page empty | "What the paper does" and "What we measured" sit side by side, the two halves of the study; they stack on tablets and phones | fixed |
| 10 | Label-colon hinges (Copy) | Run-in labels "What we found:", "Limit of the control:", "One saved audit:" | Small sentence-case headings; the limit is set off by a rule, not a label | fixed |

Checked and not found: purple or blue gradients, gradient text, glows, coloured shadows, blobs, neon borders, emoji, sparkles, pill badges, uppercase tracked labels, italic emphasis, exclamation marks, hype words, greeting headline, fake-looking data, looping or bouncy motion, `transition-all`, hover scaling.

## Passes

- Spacing: 4 px grid; panels 24 (16 on phones), control height 40, gaps 8 to 16 inside groups and 24 to 64 between them.
- Color: one graphite ramp with three text roles; petrol teal only for readings above the truth and the rejected-input border (oxide red until fix 14, amber until fix 21, plum until fix 22, violet until fix 25); focus rings and the radio dot are ink; contrast for 34 declared pairs in `palette.json`, all passing.
- Icons: none are used; every control has a text label.
- Copy: headings name their content; labels and buttons carry no trailing periods; counts carry denominators; the mismatch is framed as a difference in setup, with C0 first.
- Type: Atkinson Hyperlegible Next for text, Atkinson Hyperlegible Mono for readings; weights 400, 500 and 600 (H1 only); tabular figures.
- Layout: split first screen, inspector evidence below it, the two halves side by side, then methods, evidence and sources under both.
- Details: radius 8 for controls and 12 for panels; the true-eps rule is the one signature, in the chart and as the ink rule above the true-eps row of the table.
- Visuals: the calibration mirror is the only visual; no generated images.
- Motion: one user-started, finite replay; hidden under reduced motion; colour and a 1 px press step only.

## Template check

With another paper's name in place, the page would not fit: the chart is drawn from this study's own object (error counts read by two null families against a known true eps), the copy uses its nouns, and the saved example is a real audit from its run.

## Review of 2026-12-01: skip link, focus and the 250% phone page

The second verification pass found the skip link showing at large text (a dark bar about 15 px tall at 250% on the phone, a 3 px sliver at 200% on the tablet), the focus ring in the reading accent, and no review of the 250% phone page below about 16,384 px, where Chromium's full-page capture repeats the top of the page. That is still true of the runner's `phone-text-250.png` (31,563 px tall; checked at y = 16,300, where the study line and H1 start again), so `qa/capture_segments.mjs` captures the same page (390 px wide, 250% text) as 1,600 px viewport segments.

Opened as images: all 21 segments of the first capture (made with fix 13 and the ink focus ring in place, before fix 11, the ink radio dot and the status-box change; kept in `qa/history/phone-text-250-segments-1/`), segments 1, 5, 7, 8, 9 and 20 of the final capture (`qa/screenshots/phone-text-250-segments/`, 20 segments over 31,563 px, index in `index.json`), the top of `tablet-text-200.png`, and the desktop expanded view around C10.

| # | Sign (signs.md group) | Where | Fix | Status |
| --- | --- | --- | --- | --- |
| 11 | Text squeezed into a narrow column (Layout); figures overlapping labels | 250% phone, "This setting, all audits": each label shrank to one word per line and "878 of 1,000" and "41 of 1,000" were drawn over "GDP", "Laplace" and "Family" (first capture, segments 7 to 10) | The count list wraps: the label keeps at least 12em and the count drops under it, right-aligned | fixed |
| 12 | Accent where it means nothing (Surfaces and color) | The focus ring (a valid audit number wore the same red ring as the rejected 1001) and the checked radio dot | Both ink (`--focus`, `accent-color`); the rejected input keeps its accent border. Measured on the audit input: a 2 px rgb(26, 34, 40) outline when valid and when rejected | fixed |
| 13 | Hidden element showing (Details) | Skip link at 200% and 250% text: `top: -64px` was shorter than the link | Moved up by its own height plus 16 px (`translateY(calc(-100% - 16px))`) until focused. Measured: bottom edge at -8 px when not focused at both sizes; when focused, top at 8 px and right edge at 243 px (tablet) and 295 px (phone) | fixed |

The loaded-status line ("Saved results loaded") was a 1 px visually hidden box, which the runner's new check counted as squeezed text; it is now clipped to nothing at full size, so the live region still reads it. No bar shows above the study line in the final capture's first segment or at the top of `tablet-text-200.png`.

## Review of 2026-12-01, third pass: accent, setting headings, phone table

The third verification pass found C10 (randomized response at delta = 1e-2) under a heading about the Gaussian setup, and `prt registry-check` failing on the accent. Opened as images in this pass: after the 01:49 run, the desktop and dark first screens, `phone-home.png`, `phone-expanded.png`, `tablet-text-200.png`, `desktop-expanded.png` and all 21 segments of the 250 percent phone capture (`qa/history/phone-text-250-segments-3/`); after the 01:54 and 01:56 runs, the desktop expanded and default views of the two halves, `tablet-text-200.png`, the rejected-input step and segments 6 to 10 and 16 to 20; after the 02:02 run, the default desktop halves and segments 13 to 18; after the 02:05 run, all 24 segments of the final capture (`qa/screenshots/phone-text-250-segments/`, 38,133 px) and `tablet-text-200.png`. Sheets and crops are in `qa/review/stage14-16c/`.

| # | Sign (signs.md group) | Where | Fix | Status |
| --- | --- | --- | --- | --- |
| 14 | Same palette as another product (Template look) | `prt registry-check`: oxide red #a5341e at CIEDE2000 3.6 from an accent in the design registry, under the minimum of 15 | Amber: #b07200 for stems and the rejected-input border, #8a5a00 for accent text, #e0a64a in dark mode; 39.4 and 29.2 from the two registry entries; 34 declared pairs pass `prt contrast` | fixed |
| 15 | Heading that does not name what it holds (Copy) | C10 under "Where the gain over Steinke et al. comes from, in the paper's own Gaussian setup"; claims about one setting under headings that named none ("What we found", "What failed", "A wrong family can also read low", "Replicated") | Every heading over a claim names that claim's setting. C10 sits beside C18 in "Reproduction method and limits" under "Figure 7(b), randomized response at eps 3.2 and delta = 1e-2", C18 under "Figure 3(b), a Gaussian mechanism at its captioned delta = 1e-5", C9 under "The gain over Steinke et al. on the Gaussian mechanism at delta = 1e-5", C7 under "Randomized response at eps 3.2 and delta = 1e-2", C13 and C14 under "Across all 24 settings", C11 under "The control, on the same audits and in all 24 settings" | fixed |
| 16 | A dense view zoomed down instead of simplified (Layout, small screens) | Phone at 100 percent text: the readings table cut its fourth column; at 250 percent it cut the eps column, with nothing on screen saying the region scrolls | Below 40rem of width (a container query, so it follows text size) each family is one block: family and reading on one line, verdict and search status under them; table roles in the markup | fixed |
| 17 | Figures broken mid-token (Type) | "1e-" and "5" on two lines at 200 and 250 percent; at 250 percent "record.json --" with "data" on the next line, and "DP-" with "SGD" | The build wraps exponents, DP-SGD, CIFAR-10 and f-DP in no-wrap spans; the flags --data, --run and -B are wrapped in the markup. The text of every claim sentence is unchanged | fixed |
| 18 | Big empty area (Layout) | Desktop: the four study-wide disclosures sat in our half, so with every disclosure open the paper's half ended about 2,300 px above ours (read from a 0.62 scale crop of the 01:49 run), and 642 px above it with every disclosure closed (01:56 run) | Methods and limits, the inspector, evidence, and sources and licenses moved to a two-column section under both halves; the reproduction disclosure (C18, C10), which is the paper half's account of how close the reproduction came, is open by default. Now 574 px open and 152 px closed | fixed |
| 19 | Things off the line (Spacing) | "Below the axis" sat 2 px right of the "Audit" label (the browser's legend padding) | Legend padding 0 | fixed |
| 20 | One sentence frame repeated (Copy) | Three headings in the form "X, where Y" | Reworded, for example "The GDP family read low on a sub-sampled Gaussian mechanism" | fixed |

`build/check_projection.py` now also fails if a claim is missing from the page or shown twice, and compares each sentence with its tags removed, since claim sentences may hold no-wrap spans; it printed 23 claim sentences, PASS, after every build in this pass. `qa/capture_segments.mjs` compares the focus ring with the current `--accent` instead of the old red: the ring on the audit input is a 2 px rgb(26, 34, 40) outline when valid and when rejected, and the rejected border is rgb(176, 114, 0).

## Review of 2026-12-01, after the fourth verification pass: accent and Figure 7(a)

The fourth verification pass found `prt gate site` failing on the accent after a registry entry was added at 08:01 IST, and the auditor asked for the Figure 7(a) difference beside C10. C23 went in under its own heading, "Figure 7(a), randomized response at eps 3.2 and delta = 1e-4", between the Figure 3(b) and Figure 7(b) entries in "Reproduction method and limits", following fix 15. Opened as images after the 03:08 run: the desktop first screen in light and dark (0 to 900 px), `desktop-expanded.png` from 1,600 px to its end, the rejected-input step, all 26 segments of the 250 percent phone capture (`qa/screenshots/phone-text-250-segments/`, 40,769 px), `tablet-text-200.png` at 0, 6,000, 7,400 and 8,800 px, `phone-404-250.png`, the top 1,500 px of `phone-home.png` and all of `phone-expanded.png`. Crops and sheets are in `qa/review/stage14-16d/`. No new sign beyond the one below; the items under "Left as is" still apply.

| # | Sign (signs.md group) | Where | Fix | Status |
| --- | --- | --- | --- | --- |
| 21 | Same palette as another product (Template look) | `prt gate site`: amber #b07200 at CIEDE2000 10.4 from a registry entry, under the minimum of 15; the 404 page still drew its focus ring in the first accent, oxide red | Plum #9a3a8f for stems, the rejected-input border and accent text, #d68fcb in dark mode; 30.7 to 45.1 from the four registry entries; 34 of 34 pairs pass `prt contrast`; the 404 page's focus ring is ink, as on the main page | fixed |

`build/check_projection.py` printed 24 claim sentences, PASS; `qa/capture_segments.mjs` found the focus ring ink on the valid and the rejected audit input, with the rejected border in plum, rgb(154, 58, 143).

## Review of 2026-12-01, after the fifth verification pass: accent, Figure 5(b) and page length

The fifth verification pass found `prt gate site` failing on the accent after a registry entry was added at 09:07 IST, and the writer added C24 (Figure 5(b)) for the site. C24 went in under its own heading, "Figure 5(b), a Gaussian mechanism at delta = 1e-5 with r = n/5", right after the Figure 3(b) entry (C18) in "Reproduction method and limits", following fix 15. Opened as images after the 04:33 run: the whole of `desktop-home.png` in four pieces, the first two screens of `desktop-dark.png`, all of `tablet-text-200.png` (13,155 px, as two sheets of four 1,650 px columns), all 21 segments of the 250 percent phone capture (`qa/screenshots/phone-text-250-segments/`, 33,208 px, three sheets), all of `phone-expanded.png`, the top 1,300 px of `phone-home.png`, `phone-404-250.png` and the rejected-input step. Sheets and crops are in `qa/review/stage14-16e/`.

| # | Sign (signs.md group) | Where | Fix | Status |
| --- | --- | --- | --- | --- |
| 22 | Same palette as another product (Template look) | `prt gate site`: plum #9a3a8f at CIEDE2000 13.0 from a registry entry added at 09:07 IST, under the minimum of 15 | Violet #6a2bb5 for stems, the rejected-input border and accent text, #b598e8 in dark mode, one value in each scheme (text selection uses it at 22 percent); claimed in the registry at 09:57 IST with `prt registry-claim`, 22.1 to 52.3 from the five other entries; 34 of 34 pairs pass `prt contrast` | fixed, then replaced by fix 25 |
| 23 | Big empty area (Layout), and a page too long to capture | With C24 in the reproduction disclosure and only that disclosure open by default, the paper's half ended 326 px below ours on desktop, and the tablet page at 200 percent text grew to 16,427 px, past the 16,384 px a full-page capture holds, so `tablet-text-200.png` would have repeated its top | Both halves' disclosures (reproduction, and the extension's other settings) start open when the halves sit side by side (above 1024 px) and closed when they stack. Desktop: the paper's half now ends 96 px above ours, with the default disclosures and with every one open; tablet at 200 percent text: 13,155 px | fixed |
| 24 | Links with the same text (not a signs.md sign; found by the fifth verification pass) | "Sources and licenses": the two font links both read "license" | "license text for Next" and "license text for Mono" | fixed |
| 25 | AI-default palette (Surfaces and color; the builder's design checklist bans electric purple and indigo) | The violet of fix 22, #6a2bb5, is a saturated electric purple; on the 04:33 screenshots the GDP stems formed one large block of it | Petrol teal #0c616e (dark #74b8c2), a muted blue-green that sits with the cool graphite ramp; claimed in the registry at 10:18 IST, 18.1 to 55.0 from the six other entries; lightness 37 against the neutral stems' 54 in light mode and 71 against 57 in dark mode, so the stems stay apart without relying on hue; 34 of 34 pairs pass `prt contrast` | fixed |

After the 04:49 run, `build/check_projection.py` printed 25 claim sentences, PASS; `qa/capture_segments.mjs` found the skip link above the viewport until focused at 200 and 250 percent text (bottom edge at -8 px), and the focus ring ink on the valid and the rejected audit input, with the rejected border in teal, rgb(12, 97, 110). Opened as images after the 04:49 run: the desktop first screen in light and dark, the light readings table and the dark one, all of `tablet-text-200.png`, the 250 percent phone segments 1 to 7 and 15 to 21, the top of `phone-home.png`, `phone-404-250.png`, the rejected-input step and the other seven step images, `tablet-home.png`, `tablet-expanded.png` and `desktop-expanded.png` from 3,500 px to its end (sheets in `qa/review/stage14-16e/teal/`); the layout and page heights match the 04:33 run. `step-inspect-the-saved-audit.png` shows the top of the page because the runner captures right after the click, while the smooth scroll is starting; a probe on the served build found the selected-audit section at the top of the viewport (scrollY 1,039) and the focus on its heading 1.5 s after the click. The teal is the only saturated colour on the page; it sits on readings above the truth (stems right of the true-eps rule, "0.903" and "above the true eps"), and in the chrome only on the border of a rejected audit number and in the text-selection highlight. No new sign beyond the four above; the items under "Left as is" still apply.

## Left as is

- Atkinson Hyperlegible draws its zero with a slash, in prose as well as figures. It is the family's legibility feature and fits the reason it was chosen.
- On desktop the paper's half ends 96 px above ours (fix 23), measured on the built page at 1440 px with the default disclosures and with every one open. At 1024 px wide or less the halves stack and their two disclosures start closed, so a reader on a phone or tablet opens them to see the figure comparisons and the extension's other settings.
- The runner's `phone-text-250.png` is 33,208 px tall, past the 16,384 px a full-page capture holds, so it repeats the top of the page below that height; `qa/screenshots/phone-text-250-segments/` covers the whole page in 21 segments. `tablet-text-200.png` (13,155 px) is under the limit.
- The chart's tick and band labels are SVG text at 12 to 13 px and do not grow with the page's text size; the summary sentence under the chart carries the same counts as text.
- The setting picker is a native select. At 200 and 250 percent text its closed state cuts long setting names ("Laplace shift 0.8, n = 1,000, delta = 1e-5 (prim" on the tablet, "Laplace shift 0.8," on the phone). The full name is in the line under "Selected audit" and in the open list.
- On a 390 by 844 phone at 100 percent text, "Inspect this audit" sits at 1,153 to 1,192 px (measured on `phone-home.png` from the 04:33 run), below the first screen, with the saved example just above it. Fitting both on the first screen would mean cutting claim text or moving C11 away from C2, which its placement forbids. The desktop first screen holds the question, finding, control, limit, saved example, action and chart.
- At 200 and 250 percent text, hyphenated words such as "family-free" and "sub-sampled" may break at their own hyphen; figures, DP-SGD, CIFAR-10, f-DP and command flags do not.

## Not verified

A spoken screen-reader session (VoiceOver or NVDA) and a usability session with people were not run; the QA runner lists both as unverified. The Lighthouse numbers are a localhost lab run.
