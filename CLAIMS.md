# Claims

Every sentence and number meant for the site or the email, with its evidence label and pointers. Numbers in the paper citation (volume 16, issue 2, year 2010, the DOI) are structural and belong in `website/claims-allow.txt`.

## C1

The extension replaces the nearest-slot-anywhere term of Equation 6 with the nearest border slot each remaining POI can still reach given the lens order, and it was registered and sealed before it ran.

- Label: `locally frozen`
- Evidence: `PROTOCOL.md#Methods`, `results/freeze.json`
- Display values: 6

## C2

On 268 synthetic routes with 8 lenses on 16 border slots, the order-aware bound processed a geometric mean of 0.244 times the nodes of the Equation 6 bound (95 percent bootstrap interval 0.233 to 0.257), against a registered target of at most 0.70 with an upper end below 0.90.

- Label: `clean rerun`
- Evidence: `results/extension/analysis.json#/primary_n8/geometric_mean_R`, `results/extension/analysis.json#/primary_n8/ci95_R`, `results/extension/analysis.json#/primary_n8/decision`, `results/extension-validation.json#/recomputed/primary_endpoint`, `results/rerun.json`, `PROTOCOL.md#Primary endpoint`
- Display values: 268, 8, 16, 0.244, 6, 95, 0.233, 0.257, 0.70, 0.90

## C3

The Equation 6 search on the same routes, in the same search order, processed a median of 16,878 nodes per route; the order-aware search processed a median of 4,081.5.

- Label: `clean rerun`
- Evidence: `results/extension/analysis.json#/primary_n8/median_nodes`, `results/extension-validation.json#/recomputed/primary_n8/median_nodes`
- Display values: 6, 16,878, 4,081.5

## C4

Both searches returned the optimum of an exact dynamic program on 268 of 268 routes, and 0 of 268 routes processed more nodes with the order-aware bound.

- Label: `clean rerun`
- Evidence: `results/extension/analysis.json#/primary_n8/optimum_mismatch`, `results/extension/analysis.json#/primary_n8/order_above_eq6`, `results/extension-validation.json#/recomputed/primary_n8/optimum_mismatch`
- Display values: 268, 0

## C5

The interval half-width was 0.050 in log units, inside the registered precision floor of 0.125, and 268 of 268 routes had R below 1 against a floor of 20.

- Label: `clean rerun`
- Evidence: `results/extension/analysis.json#/primary_n8/halfwidth_log`, `results/extension/analysis.json#/primary_n8/routes_R_below_1`, `PROTOCOL.md#Analysis plan`
- Display values: 0.050, 0.125, 268, 1, 20

## C6

The registered mechanism check failed: the Spearman correlation between the first-lens bound gain and log R was 0.128 (95 percent interval 0.003 to 0.252), the opposite sign to the predicted negative value, so the reduction is reported without a mechanism.

- Label: `clean rerun`
- Evidence: `results/extension/analysis.json#/primary_n8/mechanism`, `results/extension-validation.json#/recomputed/mechanism/spearman_G_vs_logR`
- Display values: 0.128, 95, 0.003, 0.252

## C7

On the same 268 seeds, the geometric-mean R was 0.552 (0.533 to 0.571) at 5 lenses and 0.121 (0.116 to 0.127) at 11 lenses, with 268 of 268 optima matching at each size.

- Label: `clean rerun`
- Evidence: `results/extension/analysis.json#/secondary_n5`, `results/extension/analysis.json#/secondary_n11`, `results/extension-validation.json#/recomputed/secondary_n5`, `results/extension-validation.json#/recomputed/secondary_n11`
- Display values: 268, 0.552, 0.533, 0.571, 5, 0.121, 0.116, 0.127, 11

## C8

Median seconds per call at 8 lenses on one machine were 0.0027 for the Equation 6 search, 0.0019 for the order-aware search and 0.0007 for the dynamic program; at 5 lenses the order-aware search took 0.0006 seconds against 0.0004 for Equation 6.

- Label: `actual local execution`
- Evidence: `results/extension/analysis.json#/primary_n8/median_seconds`, `results/extension/analysis.json#/secondary_n5/median_seconds`
- Display values: 8, 0.0027, 6, 0.0019, 0.0007, 5, 0.0006, 0.0004

## C9

On the 268 cohort routes, the Equation 6 search processed a median of 0.046 of the 366,080-node full tree at 8 lenses, a figure from the separate validator rather than the registered analysis.

- Label: `separately implemented local validation`
- Evidence: `results/extension-validation.json#/recomputed/primary_n8/median_eq6_nodes_over_full_tree`
- Display values: 268, 6, 0.046, 366,080, 8

## C10

The paper reports 288,897 of 3,294,720 split-order nodes for its single 8-lens route; the counts here use plain order, synthetic routes and a square page, so they are not compared one to one.

- Label: `actual local execution`
- Evidence: `BASELINE_FIDELITY.md#Reported`, `SOURCES.md`
- Display values: 288,897, 3,294,720, 8

## C11

A separately written validator passed 67 of 67 checks and rejected 10 of 10 planted corruptions.

- Label: `separately implemented local validation`
- Evidence: `results/extension-validation.json#/passed`, `results/extension-validation.json#/checks`, `results/extension-validation.json#/corruption_tests`
- Display values: 67, 10

## C12

A clean rerun of the sealed files matched the first run on 804 of 804 route solves with 0 differences in node counts, layouts and analysis numbers.

- Label: `clean rerun`
- Evidence: `results/rerun.json#/receipts_compared`, `results/rerun.json#/counts`
- Display values: 804, 0

## C13

Split orders, the relaxation step, the paper's Google Maps routes and a novelty search were not run.

- Label: `unrun`
- Evidence: `PROTOCOL.md#Unrun`, `FINDINGS.md#Unrun`
- Display values: none
