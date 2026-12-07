# Baseline fidelity: bounded search (Equation 6) against the full tree

Sections Reported, Ours and Tolerance were written on 2026-12-02 before the baseline ran. Verdict was added after.

## Reported

- Section 6.1 (page 6): the Equation 6 bound "reduces runtime by about an order of magnitude while still finding the optimal discrete layout". The full tree is given as 2m C(m, n), "about 400,000" for 8 lenses at the medium size (411,840 at m = 16).
- Fig. 14 (page 9), medium lenses, alpha 0.75, beta 0.15, gamma 0.1: 4,174 nodes processed for a 5-lens route (Tempe to Phoenix) and 288,897 for an 8-lens route (Gilbert to Mesa). The caption calls this a reduction "from 3.3 million to just under 300 thousand", which is 288,897 of 3,294,720 split-order nodes, 8.8 percent.
- No authors' code, outputs or logs exist, so this baseline is the smallest run that shows the reported ordering (bounded search processes far fewer nodes than the full tree and returns the same optimum), on a development slice only.

## Ours

- Routes: synthetic, from `src/lenslayout.py` `synthetic_route(seed, n)`, development seeds 0 to 9 at n = 5 and n = 8 (20 routes). The paper used 9 Google Maps routes.
- Page: square, 5 x 5 tiles, lens width 1 tile; the 16 ring tiles are the border slots (adjacent slots 1 tile apart). The paper's page aspect and slot coordinates are not given.
- Search: plain route order only (no split orders, no relaxation). Start slots in index order 0 to 15, clockwise first, incumbent starts at infinity, offsets tried in increasing order. A node is one lens placed in one slot, counted when it is created, whether it is then pruned, expanded or a leaf. The paper does not define "nodes processed". Placements that cannot leave room for the remaining lenses are not generated. No two-tile gap between the first and last lens (the paper's formula 2m C(m, n) has none either).
- Full tree in this setting: 366,080 nodes (205,920 leaves) at n = 8 and 58,240 nodes (43,680 leaves) at n = 5. The paper's formula gives 411,840 and 139,776; it counts 2m C(m, n) leaves, which overcounts ordered layouts.
- Comparison: per route, ratio of Equation 6 nodes to full-tree nodes. The exhaustive run counts its nodes, which must equal the closed form. The exact dynamic program used as the reference in the evaluation cohort is checked against exhaustive search here.
- Not compared: absolute Fig. 14 counts (different routes) and all timing columns.

## Tolerance

Stated before running:

- T1 optimality: the Equation 6 search returns the exhaustive optimum within 1e-9 on 20 of 20 development routes. Any miss fails the baseline.
- T2 reference: the dynamic program returns the exhaustive optimum within 1e-9 on 20 of 20 routes.
- T3 counting: the exhaustive node count equals the closed form on 20 of 20 routes.
- T4 ordering: Equation 6 nodes are below full-tree nodes on 20 of 20 routes.
- T5 magnitude at n = 8: median ratio of Equation 6 nodes to full-tree nodes at most 0.20 (the paper's "about an order of magnitude" is about 0.1; a factor of 2 allows for substitute routes and plain order). A median from 0.20 to 0.50 counts as ordering reproduced with a weaker magnitude, recorded as a discrepancy. Above 0.50, the magnitude is not reproduced.

## Verdict

Within tolerance on all five checks (`actual local execution`, 2026-12-02, `scripts/run_baseline.py` under `prt heavy`, 20 routes, one gzip receipt per route in `results/baseline/receipts/`, rows in `results/baseline/dev.jsonl`).

- T1: 20 of 20 routes, largest difference between the Equation 6 optimum and the exhaustive optimum 0.0.
- T2: 20 of 20 routes, largest difference between the dynamic program and exhaustive search 1.8e-15.
- T3: 20 of 20 exhaustive counts equal the closed form (58,240 nodes at n = 5, 366,080 at n = 8).
- T4: 20 of 20 routes process fewer nodes with the bound than the full tree.
- T5: median ratio at n = 8 is 0.042 (range 0.0099 to 0.227 over 10 routes), below the 0.20 limit. At n = 5 the median is 0.038 (range 0.017 to 0.100).

Node counts with the bound: n = 5 median 2,207 (range 977 to 5,822, 10 routes); n = 8 median 15,399 (range 3,632 to 82,940, 10 routes). The paper's single routes processed 4,174 and 288,897 nodes, the latter with split orders on, so the 8-lens numbers are not comparable one to one. The ordering the paper reports, an exact optimum from a small fraction of the tree, is reproduced on this slice. The size of the reduction here (about 24 times at the median) is larger than the paper's "about an order of magnitude"; plain order, the square page and the synthetic routes are the known differences.
