# Third-party notices

- Unslop by Damir Sokolovsky (https://heydamir.design/unslop), CC BY 4.0, commit 620163e. Its signs list guided the design review in `website/UNSLOP_REVIEW.md` and the direction in `website/UI-SPEC.md`. No Unslop code or text is copied into the site.
- Vite and TypeScript (MIT and Apache 2.0) build the site; they are development dependencies and are not shipped in `website/dist/` beyond the bundled output Vite writes.
- pytest 8.4.2 (MIT) with iniconfig (MIT), packaging (Apache-2.0 OR BSD-2-Clause), pluggy (MIT) and Pygments (BSD-2-Clause) run the tests; none of them is shipped.
- The method follows Karnick, Cline, Jeschke, Razdan and Wonka, "Route Visualization using Detail Lenses", IEEE TVCG 16(2), 2010, https://doi.org/10.1109/TVCG.2009.65. It was reimplemented from the paper's text; no code from the authors was released or used.
