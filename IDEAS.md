# Ideas

## Candidates

1. Order-aware Cld bound. Replace the nearest-slot-anywhere term of Equation 6 with the nearest slot each remaining POI can still reach under the order constraint. Exact by construction; measurable as nodes processed on the same routes. Chosen.
2. Implement the dynamic program the authors sketched (Section 6.1) as the solver. It returns the optimum in polynomial time, but its operation count and the search's node count are different units, and the polynomial versus exponential outcome is known in advance. Used here only as the exact reference.
3. Search order. Visit start slots nearest the first POI first (an option the paper names), so a good incumbent appears early and the bound prunes sooner. Measurable as nodes processed; it does not change the bound.
4. Every-other-lens search. Measure its optimality gap against the exact optimum and its node count. The paper gives only the leaf count (about 40,000 for 8 lenses).
5. Incumbent seeding. Start the bounded search with the optimum cost from the dynamic program as the upper bound, which splits the node count into the part spent finding the optimum and the part spent proving it.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the reproduced paper itself: Karnick, Cline, Jeschke, Razdan and Wonka, "Route Visualization using Detail Lenses", IEEE TVCG 16(2), 2010, DOI https://doi.org/10.1109/TVCG.2009.65, Section 6.1, which defines the Equation 6 bound and lists the efficiency options in candidates 2 to 4. No other paper was read for this stage, so candidate 1 may exist in later work.

## Chosen hypothesis

Mechanism: in the Equation 6 bound, a remaining POI whose nearest border slot lies behind the lens just placed, or too close to the end of the lap to leave room for later lenses, is charged a distance no layout below that node can achieve. Charging the nearest reachable slot instead raises the bound at those nodes, so more subtrees are cut while the optimum is unchanged.

Prediction at 8 lenses and 16 slots, on synthetic routes from the registered generator, with the same search order and node definition for both bounds:

- Primary: the geometric mean over routes of R = nodes(order-aware) / nodes(Equation 6) is at most 0.70, with a 95 percent interval whose upper end is below 0.90.
- Mechanism check: routes where the order-aware bound adds more lower-bound mass at the first-lens nodes (mean gain divided by the route's optimum Q) show smaller R. Predicted Spearman rho below 0 with a 95 percent interval below 0.

Outcomes that can be told apart:

- Supported: point estimate at most 0.70 and interval upper end below 0.90.
- Real but smaller: interval upper end below 0.90 and point estimate above 0.70.
- Tie: interval inside 0.90 to 1.00.
- Inconclusive: the interval crosses 0.90, or its half-width exceeds the registered precision floor.
- Failure: an optimum mismatch with the dynamic program, or R above 1 on any route.
