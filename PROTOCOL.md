# Protocol: an order-aware bound for the discrete detail-lens layout search

## Status at registration

UNRUN; locally frozen on 2026-12-02 by `python3 -m prt seal` (hashes in `results/freeze.json`). The development baseline ran before the seal (BASELINE_FIDELITY.md); the order-aware search has not run on any development or evaluation route (results/exposure-ledger.md).

## Question

In the exact discrete lens-layout search of Karnick et al. (IEEE TVCG 16(2), 2010, Section 6.1), does charging each remaining POI the distance to its nearest reachable border slot, instead of its nearest slot anywhere (Equation 6), reduce the number of nodes the search processes, with the optimum unchanged?

## Hypothesis

At 8 lenses on 16 border slots, the geometric mean over routes of R = nodes(order-aware) / nodes(Equation 6) is at most 0.70, with a 95 percent interval whose upper end is below 0.90. Mechanism: the Equation 6 Cld term charges POIs whose nearest slot lies behind the lens just placed, or too near the end of the lap to leave room for later lenses, a distance no completion can reach; the reachable-slot minimum raises the bound at exactly those nodes.

## Data

- Synthetic routes from `synthetic_route(seed, n)` in `src/lenslayout.py`: start and destination uniform in the unit square, n POIs at sorted Beta(0.5, 0.5) positions along the line between them (denser near both ends, as urban turns are), Gaussian sideways offset with SD 0.15, then scaled and centred into the 3 x 3 tile map area of a 5 x 5 tile square page.
- Border slots: the 16 ring tiles of the page, clockwise from the top-left corner, adjacent slots 1 tile apart; lens width 1 tile. Weights alpha 0.75, beta 0.15, gamma 0.1 (the paper's values for every example and the Fig. 14 table).
- No external data, so no licence terms apply. The paper's Google Maps routes are not used.

## Evaluation cohort

- Rule fixed now: seeds 1000 to 1267 (268 routes) at n = 8 for the primary endpoint; the same 268 seeds at n = 5 and n = 11 for secondary measures.
- Development slice used before the seal: seeds 0 to 9 at n = 5 and n = 8, baseline methods only. Unit tests use seeds 90000 and up. The sets do not overlap.
- Size: 268 is the smallest cohort that meets the precision floor (95 percent interval half-width at most 0.125 on mean log R) under the SD proxy 1.043 from the development slice (`results/baseline/power-check.json`: n = ceil((1.96 x 1.043 / 0.125)^2) = 268). It also exceeds the 107 routes needed for 80 percent power to tell R = 0.70 from R = 0.90 at one-sided alpha 0.05 with the same SD.

## Methods

- Both searches: depth-first over ordered layouts, directions clockwise then counter-clockwise, start slots 0 to 15, offsets tried in increasing order, placements that cannot leave room for the remaining lenses never generated, incumbent starting at infinity, a node pruned when partial cost plus bound is at least the incumbent. A node is one lens placed in one slot, counted when created.
- Equation 6 search (control): bound = alpha times the sum over remaining POIs of the nearest slot distance anywhere, plus beta times one slot spacing per remaining lens.
- Order-aware search (extension): same, except remaining POI j (j at least k + 1 after lens k sits at offset o) takes the nearest slot among offsets o + (j minus k) to m minus 1 minus (n minus 1 minus j).
- Exact reference: dynamic program over (lens, offset) for each start slot and direction (`solve_dp`), checked against exhaustive search on 20 of 20 development routes.
- Code: `src/lenslayout.py`, `scripts/solve_route.py`, runner `scripts/run_extension.py` (one gzip receipt per route solve, progress in JSONL), analysis `scripts/analyze_extension.py`.

## Control

The Equation 6 search on the same routes, with the same search order, node definition and incumbent handling. It is the strongest equally informed control: both searches see the same problem and differ only in the Cld bound term.

## Primary endpoint

Geometric mean of R over the 268 primary routes, with a 95 percent percentile bootstrap interval. Numerical target: point estimate at most 0.70 and interval upper end below 0.90.

## Analysis plan

- Independent unit: one route (one seed). Both searches run on every route, so the comparison is paired; there is no clustering.
- Statistic: mean of log R over routes, 95 percent percentile bootstrap interval (10,000 resamples of routes, `random.Random(0)`), reported as exp of each end.
- Minimum detectable effect and sample size: the gap between the prediction (0.70) and the tie edge (0.90) is 0.251 in log units; with the SD proxy 1.043, 107 routes give 80 percent power at one-sided alpha 0.05, and 268 meet the precision floor.
- Precision floor: interval half-width at most 0.125 in log units. If the realised half-width is larger, the result is inconclusive at the registered precision; the cohort is not topped up without an amendment.
- Discordant-pair floor: at least 20 routes with R below 1; fewer is inconclusive.
- Equivalence margin for a tie: 10 percent, so a tie is an interval inside 0.90 to 1.00.
- Decision, in this order: failure (any optimum mismatch with the dynamic program above 1e-9, any route with R above 1, or any route error), then the two inconclusive floors, then supported (point at most 0.70, upper end below 0.90), real but smaller than predicted (upper end below 0.90, point above 0.70), tie, otherwise inconclusive.
- Mechanism check: Spearman rho between G (mean over the 32 first-lens nodes of the order-aware bound minus the Equation 6 bound, divided by the route's optimum Q) and log R. Predicted rho below 0 with a 95 percent bootstrap interval (`random.Random(1)`, 10,000 resamples) below 0. If the primary endpoint is met but the mechanism check is not, the reduction is reported without the mechanism claim.
- Seeds: route seeds 1000 to 1267; bootstrap seeds 0 and 1. The searches are deterministic.

## Secondary measures

- Geometric-mean and median R at n = 5 and n = 11 on the same seeds, with the same correctness checks.
- Median nodes for each search and median seconds per search and per dynamic program call (machine-bound, descriptive only).
- Equation 6 nodes against the full tree on the cohort, as a second look at the paper's ordering.

## Costs

About 2 minutes of single-core compute for 804 solver calls (estimate from the development run), under 5 MB of results, no downloads, no paid tools.

## Rerun tolerance

Node counts and layouts are deterministic: a clean rerun must reproduce every node count exactly and every optimum within 1e-12, and the analysis numbers exactly. Seconds may differ; they are not compared.

## Failure handling

- A route error or timeout (900 s per solver call) is kept in the results with its receipt and counts as a failure for the primary decision; no route is dropped or re-drawn.
- An optimum mismatch or R above 1 means a bug: the run is kept as is, the bug is described in `AMENDMENT-1.md`, and a corrected run goes to a new results directory under a new seal.
- The runner refuses to start if the seal is missing or any sealed file changed, and refuses to overwrite `results/extension/` or `results/extension-run.json`.

## Validation scope

- Shows: whether the order-aware bound prunes more than Equation 6 in this tree, on synthetic routes, at the paper's slot count and weights.
- Does not show: behaviour on the paper's Google Maps routes, with split orders (Section 6.3) or relaxation (Section 6.2), with other page shapes or slot counts, or any change in wall-clock time on the paper's hardware. The node definition is this package's own; the paper does not define "nodes processed".

## Unrun

- The evaluation run itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- A clean rerun of the same command into a separate results directory after the first run.
- Split-order search (Section 6.3), the relaxation step and the every-other-lens search: not implemented.
- Novelty search for order-aware bounds in later lens-layout or boundary-labeling work: not searched (quick depth).
