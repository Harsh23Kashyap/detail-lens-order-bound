# Unslop review

Method: the signs list from Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), applied to the QA screenshots. Three screenshots were opened as images: `desktop-home.png` from the first QA run, and `tablet-text-200.png` and `phone-text-250.png` from the second.

## Direction

- Product: a study page for the 2010 detail-lens layout search, what was reproduced, and a tested order-aware bound, with one route application.
- Character: exact, legible, way-marked.
- World: a printed road atlas plate, ink on paper, insets around the map border.
- Moment: the route plate (route line in amber, lens tabs, leader lines).
- Signature: the 16-slot border ring with numbered lens tabs in route order.

## Signs found and fixed

- Accent spread over the first screen (Surfaces and color: "every element highlighted"). Desktop showed amber in four places: the route line, the order-aware bar, the left rule of the first finding and the export button. Fixed: the finding rule is ink like its siblings and the export button is an ink outline, so amber marks only the route and the order-aware result (plus the 8-lens point in the chart).
- Headline squeezed at 250 percent text on a phone (QA run 2: `h1` narrower than 4 of its own font sizes). Fixed: the heading size scales with viewport width between 1.5 and 2.25 rem.
- Page too tall for one capture at 250 percent text on a phone. The 250 percent screenshot was 22,679 px tall; past Chromium's 16,384 px capture limit its lower part repeated the top of the page, so it did not read cleanly. Fixed: shorter copy (the timing note moved into its own disclosure, the masthead lost the repeated title, shorter lede and cards), 15 px base text and tighter section gaps under 40 rem width. Measured height after the fix: 15,962 px at 390 px width and 250 percent text, 7,960 px at 768 px width and 200 percent.

## Signs checked and not present

No gradients, glows, gradient text, glass cards or colored shadows. No emoji, sparkle icons, badges or pills. No uppercase tracked labels, no italic emphasis, no negative letter spacing. Copy has no exclamation marks, hype words or greetings, and buttons have no trailing periods. The chart has one series with one highlight colour, muted axis lines and mono labels. Motion is user-started only; the press state is a 0.98 scale, with no hover scaling or transition-all. Spacing values sit on the 4 px grid.

## Kept on purpose

- On desktop the left column ends above the right one, leaving space under "Inspect a route". A sticky text column would use that space, but at large zoom a sticky block taller than the window hides its own end, so the column stays static.
- At 200 percent text the chart is wider than a tablet screen and scrolls inside its labelled region; the value labels are reached by scrolling.

## Not seen as an image

The third QA run, after the fixes above, was not opened as screenshots because the review allows three images. Its layout is covered by the automated checks in `qa/qa-report.json` (overflow and narrow-column checks at 200 and 250 percent text) and by the measured heights above.
