# Site: an order-aware bound for the detail-lens layout search

Static site for this study. `npm ci && npm run build` writes `dist/` (`index.html`, `404.html`, `data.json`); `npm run check` compares every projected field in `dist/data.json` back to `claims.json` and `results/extension/`. The base path comes from `SITE_BASE` (default `./`).

- `build/project_data.py` writes `public/data.json` from validated results only: it checks that `results/extension-validation.json` passed, that every input hash still matches, and that the clean rerun matched.
- `tools/check_export.py <file>` (run from the package folder) checks an exported route record against the site data and the kept result rows.
- Design notes: `UI-SPEC.md`; palette pairs: `palette.json`; design review: `UNSLOP_REVIEW.md`.
