# UI spec: route plate for the detail-lens layout study

## Audience and job

A reader who knows the 2010 detail-lens paper, or a visualization researcher meeting it for the first time. In one screen they should learn the question, the measured answer with its denominator and the control, then pick a real route from the cohort, see where every lens went, compare the two searches on that route and export the record.

## Direction

- Product: a study page that shows what the paper's layout search does, what was reproduced, and whether an order-aware bound cuts the search on 268 synthetic routes.
- Character: exact, legible, way-marked.
- World: a printed road atlas plate. A square page of 5 x 5 tiles, the route drawn in the middle, inset boxes around the border, each tied to its spot by a thin leader line. The paper's own figures look like this.
- Moment: the route plate. It is the only place with colour and detail; everything around it uses ink on paper.
- Signature: the 16-slot border ring with numbered lens tabs and leader lines drawn from the route. Lens numbers follow route order, so the order constraint the extension uses is visible.

## Type pairing

- Headings and figures: DIN Alternate (macOS), falling back to Bahnschrift, then Arial Narrow and the system sans. DIN 1451 is road-sign lettering, which fits the atlas world, and its figures are tabular.
- Text: Charter, falling back to Cambria and Georgia. A reading serif for the paper and study prose.
- Data: Menlo, falling back to Consolas and the system mono, for seeds, node counts and slot numbers.
- Sizes: 0.875, 1, 1.125, 1.5 and 2.25 rem. Headings at the font's one weight; text at 400.

## Palette and contrast

Declared in `palette.json`, checked by `python3 -m prt contrast`. Light: ink #1f2421 on paper #fbfaf6, muted #555a53, route amber #b45309 (the route line, the order-aware series, the registered 8-lens result in the chart, and links), control border #6f746b. Dark (prefers-color-scheme): ink #ebe7dc on #171a18, muted #b4b4a8, amber #eb9a4f, control border #8f938a. The Equation 6 series is a neutral grey in both schemes so the accent marks only the measured change. Text pairs meet 4.5:1, controls and chart lines 3:1.

## Spacing

A 4 px grid: 4, 8, 12, 16, 24, 32, 48 and 64 px. Sections are 48 px apart, groups inside a section 16 px, label to value 4 px. Content width tops out at 72 rem; prose lines at 40 rem.

## Layout archetype

Road-atlas plate split. On wide screens the first screen has the question, the finding, the control and one action on the left and the route plate with its controls on the right. Below it run the paper half (what it set out to do, the method in plain words, what was reproduced and how close it came) and our half (the extension, the measured chart, what failed), then disclosures for methods and limits, evidence, sources and licenses, and what was not run. Under 60 rem everything stacks into one column with the plate after the finding.

## Signature visualisation

The plate draws the selected route's 8 points of interest joined in route order, the 16 border slots as tiles, and one lens tab per point on the slot the search chose, with a leader line from point to tab. The layout drawn is the one both searches and the exact dynamic program returned. Beside it, two bars compare nodes processed by the Equation 6 search and the order-aware search on that route, and one line places the route's ratio among the 268.

## Control states

Buttons and the select are at least 44 px tall with a 3 px focus ring in the text colour. Pressed quick-pick buttons carry `aria-pressed="true"` and a filled ink background. Disabled states are not used: controls appear only after the data has loaded. Loading shows a status line with `aria-busy`; a failed load shows an explanation and a Retry button.

## Motion

One user-started playback places the lenses one at a time in route order, 8 steps at 600 ms, then stops. Pause is always offered while it plays and a hidden tab pauses it. Under reduced motion the Play button is not shown and every lens is drawn at once.

## Copy tone

Plain statements with denominators. Every number in the static page comes from `claims.json`; per-route numbers in the application come from `results/extension/primary-n8.jsonl` through `build/project_data.py`, and `build/check_projection.py` compares each one back. Headings name the setting their claims hold for.

## References used

1. The paper's lens-layout figures (Karnick et al., IEEE TVCG 2010): the plate copies their structure, a border ring of insets joined by leader lines, rather than inventing a chart.
2. DIN 1451 road-sign lettering: chose the heading and figure face, so numbers read like way-markers.
3. WCAG 2.2 success criteria 1.4.3 and 1.4.11: set the 4.5:1 text and 3:1 control and chart-line floors in the palette.
4. Unslop signs list (Damir Sokolovsky, CC BY 4.0, commit 620163e): kept the chrome to ink on paper, one accent, no gradients, glows or tracked uppercase labels, and one chart with a single highlight series.
