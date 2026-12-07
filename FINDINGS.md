# Findings: an order-aware bound for the detail-lens layout search

Paper: Karnick et al., "Route Visualization using Detail Lenses", IEEE TVCG 16(2), 2010, DOI 10.1109/TVCG.2009.65. The work changes the Equation 6 bound in the exact discrete layout search of Section 6.1.

## Primary result

On 268 synthetic routes (seeds 1000 to 1267) with 8 lenses on 16 border slots, the order-aware bound processed a geometric mean of 0.244 times the nodes of the Equation 6 bound. The 95 percent percentile bootstrap interval is 0.233 to 0.257 (10,000 resamples of routes). The registered target was a point estimate at most 0.70 with an upper end below 0.90, so the registered decision is supported. Label: `actual local execution`, recomputed by `separately implemented local validation` and matched by a `clean rerun`.

R is nodes(order-aware) divided by nodes(Equation 6) on the same route. The order-aware bound charges each remaining POI the distance to the nearest border slot it can still reach given the lens order, where Equation 6 charges the nearest slot anywhere. A node is one lens placed in one slot, counted when it is created. The paper does not define "nodes processed", so this count is the package's own.

## Control

The control is the Equation 6 search on the same 268 routes, with the same search order, node definition and incumbent handling. The two searches differ only in the Cld bound term. Median nodes per route: Equation 6 16,878, order-aware 4,081.5.

Both searches returned the optimum of an exact dynamic program on 268 of 268 routes (tolerance 1e-9). No route processed more nodes with the order-aware bound (0 of 268 with R above 1), and 268 of 268 processed fewer (discordant-pair floor 20). The interval half-width was 0.050 in log units, inside the registered precision floor of 0.125, so the result is not inconclusive at the registered precision.

## Secondary measures

Same 268 seeds at each lens count:

| Lenses | Geometric-mean R (95 percent interval) | Median nodes, Equation 6 | Median nodes, order-aware | Optimum matches |
|---|---|---|---|---|
| 5 | 0.552 (0.533 to 0.571) | 2,746.5 | 1,457.5 | 268 of 268 |
| 8 | 0.244 (0.233 to 0.257) | 16,878 | 4,081.5 | 268 of 268 |
| 11 | 0.121 (0.116 to 0.127) | 34,797.5 | 3,887.5 | 268 of 268 |

R falls from 0.552 at 5 lenses to 0.121 at 11 lenses. At all three sizes, 0 of 268 routes had R above 1.

Median seconds per call on this machine (descriptive only, not compared in the rerun): at 8 lenses, Equation 6 0.0027, order-aware 0.0019, dynamic program 0.0007; at 5 lenses, 0.0004, 0.0006 and 0.0006; at 11 lenses, 0.0066, 0.0021 and 0.0006. At 5 lenses the order-aware search took longer than Equation 6 although it processed fewer nodes.

Equation 6 against the full tree, computed by the validator and not by the registered analysis script: a median of 0.046 of the full tree at 8 lenses (366,080 nodes), 0.047 at 5 lenses (58,240 nodes) and 0.136 at 11 lenses (256,256 nodes), 268 routes each. The paper reports 288,897 of 3,294,720 split-order nodes (8.8 percent) for its single 8-lens route in Fig. 14, and says the bound "reduces runtime by about an order of magnitude while still finding the optimal discrete layout". Both runs show the ordering the paper reports, an exact optimum from a small part of the tree. The counts are not compared one to one because the setups differ: plain order here and split orders in the paper, synthetic routes, a square page.

## What failed

- The registered mechanism check failed. The prediction was a negative Spearman rho between G and log R, with a 95 percent interval below 0, where G is the mean over the 32 first-lens nodes of the order-aware bound minus the Equation 6 bound, divided by the route's optimum cost. The result was rho 0.128 with a 95 percent bootstrap interval of 0.003 to 0.252, the opposite sign. As PROTOCOL.md requires, the reduction is reported without the mechanism claim. This run does not show why the order-aware bound prunes more.
- The registered secondary measure "Equation 6 nodes against the full tree on the cohort" was not computed by the sealed analysis script. The full-tree numbers above come from the separate validator, reading the kept rows.
- The sealed runner wrote its run record without the command and the receipt count. Those fields were added afterwards to `results/extension-run.json`, and the runner's original bytes are kept in `results/extension-run.runner.json`.

## Checks on the result

- Separately implemented local validation (`validate/validate_extension.py`, written from PROTOCOL.md and Equations 1 to 6, importing nothing from the producer code): 67 of 67 checks passed and 10 of 10 planted corruptions were rejected. Its own dynamic program agreed with all three methods on 804 of 804 method results in each of the three sets. It recomputed the geometric-mean R (0.24431053947162704) and rho (0.12824624216123343) exactly; its own bootstrap gave 0.233 to 0.257 for R and 0.002 to 0.250 for rho.
- Clean rerun: the sealed files, copied byte for byte, ran again into `results/rerun-clean/` with the same locked environment. 804 of 804 route solves matched with 0 differences: node counts and layouts exact, costs within 1e-12, analysis numbers exact, seconds not compared. Record: `results/rerun.json`.

## Limits

- The routes are synthetic (`synthetic_route` in `src/lenslayout.py`). The paper's Google Maps routes were not used.
- Plain route order only. Split orders (Section 6.3) and the relaxation step (Section 6.2) are not implemented, and the paper's Fig. 14 count for its 8-lens route used split orders.
- One page shape (square, 5 x 5 tiles, 16 border slots, lens width 1 tile) and one weight setting (alpha 0.75, beta 0.15, gamma 0.1, the paper's values).
- Fewer nodes did not always mean less time. At 5 lenses the order-aware search was slower in median seconds. At 8 and 11 lenses the exact dynamic program was faster than both searches, so in this plain-order setting the node saving matters less than R suggests.
- The timings come from one machine and are descriptive. No wall-clock comparison with the paper's hardware was made.
- Novelty was not searched (quick depth). Order-aware bounds may already exist in later lens-layout or boundary-labeling work.

## Unrun

- Split-order search (Section 6.3), the relaxation step (Section 6.2) and the every-other-lens search: not implemented, so no command exists yet.
- The paper's Google Maps routes: not available here, so no command exists.
- Novelty search for order-aware bounds in later lens-layout or boundary-labeling work: not done at quick depth.
- Wall-clock comparison on the paper's hardware: not possible on this machine.
