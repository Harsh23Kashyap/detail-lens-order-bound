# An order-aware bound for the detail-lens layout search

[Study website](https://harsh23kashyap.github.io/detail-lens-order-bound/)

This project reimplements the exact discrete layout search from Karnick, Cline, Jeschke, Razdan and Wonka, "Route Visualization using Detail Lenses", IEEE Transactions on Visualization and Computer Graphics 16(2), 2010 (https://doi.org/10.1109/TVCG.2009.65), tests one change to its bound, and ships a static site that shows every evaluated route.

## Question

The bounded backtracking search of Section 6.1 places lenses on border slots in route order. Its Equation 6 bound charges each remaining point of interest (POI) the distance to the nearest border slot anywhere. If each remaining POI is charged only the nearest slot it can still reach given the lens order, does the search process fewer nodes and still return the same optimum?

## Finding

On 268 synthetic routes (seeds 1000 to 1267) with 8 lenses on 16 border slots, the order-aware search processed a geometric mean of 0.244 times the nodes of the Equation 6 search (95 percent percentile bootstrap interval 0.233 to 0.257). The target registered before the run was a point estimate at most 0.70 with an upper end below 0.90, so the registered decision is supported.

The control is the Equation 6 search on the same 268 routes, with the same search order and node definition. Median nodes per route: Equation 6 16,878, order-aware 4,081.5. Both searches returned the optimum of an exact dynamic program on 268 of 268 routes, and 0 of 268 routes processed more nodes with the order-aware bound.

At 5 lenses the geometric-mean R was 0.552 (0.533 to 0.571) and at 11 lenses 0.121 (0.116 to 0.127), with 268 of 268 optima matching at each size.

The registered mechanism check failed. The prediction was a negative Spearman correlation between the first-lens bound gain and log R; the result was 0.128 (95 percent interval 0.003 to 0.252). So the run shows the reduction but not why it happens.

## What was reproduced, extended and built

- Reproduced: Equations 1 to 6 and the Section 6.1 search in `src/lenslayout.py`. On 20 development routes (seeds 0 to 9 at 5 and 8 lenses) the Equation 6 search returned the exhaustive optimum on 20 of 20 and stayed within tolerance on all five baseline checks (`BASELINE_FIDELITY.md`). The paper reports 288,897 of 3,294,720 split-order nodes for its single 8-lens route; the counts here use plain order, synthetic routes and a square page, so they are not compared one to one.
- Extended and measured: the order-aware bound, registered and sealed in `PROTOCOL.md` and `results/freeze.json` before it ran, then run on 268 routes at 5, 8 and 11 lenses (804 solves, one receipt each in `results/extension/receipts/`).
- Built: the site in `website/`. Pick one of the 268 routes, see its layout plate (POIs, 16 slots, lens tabs, leader lines), compare nodes for both searches, play the lens order, and export a route record that `website/tools/check_export.py` checks against the kept rows.

## How to run

From this folder. Needs uv for Python and Node.js with npm for the site.

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -m pytest -q -p no:cacheprovider tests
python3 -B validate/validate_extension.py --dry-run
python3 -B website/tools/check_export.py qa/exports/detail-lens-route-1195.json
cd website && npm ci && npm run build && npm run check && npm run preview
```

- `uv sync --frozen` installs what `environment/uv.lock` records (Python 3.13.14, pytest 8.4.2 and its four dependencies).
- The validator rechecks the saved outputs and its dry run writes nothing; without `--dry-run` it refuses to overwrite `results/extension-validation.json`.
- The extension runner (`scripts/run_extension.py`) refuses to run while `results/extension/` exists. The clean rerun copied the sealed files into `results/rerun-clean/`, ran them there with the same environment, and `validate/compare_rerun.py` compared both runs (`results/rerun.json`, 804 of 804 solves, 0 differences).
- `npm run preview` serves `website/dist/` on 127.0.0.1. The base path comes from `SITE_BASE` (default `./`).

## Evidence labels

- `actual local execution`: run on one laptop, with receipts.
- `locally frozen`: sealed by hash before the run (`results/freeze.json`).
- `separately implemented local validation`: recomputed by `validate/validate_extension.py`, which imports nothing from `src/` or `scripts/` (67 of 67 checks passed, 10 of 10 planted corruptions rejected).
- `clean rerun`: the sealed files ran again into a separate folder and matched.
- `locally QA checked`: the site passed 40 of 40 checks in `qa/qa-report.json` on the final of three runs.
- `unrun`: not done; listed in `FINDINGS.md`.

## Limits

- The routes are synthetic. The paper's Google Maps routes were not used.
- Plain route order only. Split orders (Section 6.3) and the relaxation step (Section 6.2) are not implemented.
- One page shape (5 x 5 tiles, 16 border slots) and one weight setting (alpha 0.75, beta 0.15, gamma 0.1, the paper's values).
- "Nodes processed" is this project's own count, since the paper does not define it. Fewer nodes did not always mean less time: at 5 lenses the order-aware search was slower in median seconds (0.0006 against 0.0004), and at 8 lenses the exact dynamic program (0.0007 seconds) was faster than both searches.
- Timings come from one machine and are descriptive.
- No novelty search was done. Order-aware bounds may already exist in later lens-layout or boundary-labeling work.

## Licenses and credits

Our code and text are under the MIT license (`LICENSE`). Data sources, dependency licenses and the paper's copy status are in `DATA_AND_LICENSES.md`; credits are in `THIRD_PARTY_NOTICES.md`. The paper itself is not included.

Built by Harsh Kashyap.

An independent study of "Route Visualization using Detail Lenses"; not affiliated with or endorsed by its authors.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
