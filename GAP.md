# Gap: Route Visualization using Detail Lenses (Karnick et al., IEEE TVCG 2010)

## Demonstrated

- The paper finds an optimal discrete lens layout by depth-first backtracking with the bound of Equation 6 (Section 6.1, page 6). Lenses sit on border slots in route order, clockwise or counter-clockwise, one lens per slot, and the layout minimises Q = alpha Cld + beta Csc + gamma Cvc (Equations 1 to 4, alpha 0.75, beta 0.15, gamma 0.1).
- Claim: the bound "reduces runtime by about an order of magnitude while still finding the optimal discrete layout" (Section 6.1).
- Evidence: the Fig. 14 table (page 9) lists "Nodes Processed" for 9 Google Maps routes with 5 to 29 lenses at the medium lens size (16 border slots), for example 4,174 nodes for a 5-lens route and 288,897 nodes for an 8-lens route. The caption sets 288,897 against "3.3 million", the size of the split-order search space from the formula 2mn C(m, n) (3,294,720 at m = 16, n = 8).
- Assumptions: the Cvc term gets no bound because its minimum is zero; the Cld bound uses each remaining POI's nearest slot anywhere on the border; the Csc bound gives each remaining lens one slot spacing.
- Not shown: an exhaustive run on the same routes (the 3.3 million is the formula size, not a measured count), a definition of what a processed node is, and node counts over more than 9 routes.

## Reproducible here

- The discrete search, its bound and its node counts, on substitute synthetic routes on a square page of 5 x 5 tiles whose 16 ring tiles are the border slots. Exhaustive search at 8 lenses creates 366,080 nodes in this tree, small enough to run in Python as an optimality check.
- Not reproducible: the Google Maps routes and imagery, the wall-clock columns (3.46 GHz Pentium D), the 18-participant user study, the relaxation step (its step size k is not given), and the exact Fig. 14 counts (routes unrecoverable, node definition not given).

## Weakness

- The Cld part of the Equation 6 bound ignores the order constraint. Once lens k sits at a slot, lens j (j > k) can only use slots after it in the search direction, and must leave room for the lenses after j before the lap closes. The bound still charges each remaining POI the distance to its nearest slot anywhere on the border, including slots behind the current lens. When those slots are unreachable the bound is loose and the search expands nodes it could prune.
- Restricting each remaining POI's minimum to its reachable slots gives a bound that is still a lower bound (so the search stays exact) and is never looser than Equation 6.
- The paper sketches a dynamic program (O(m^2 n^2) space, O(m^3 n^2) time) but did not implement it, so the optimality claim rests on the bound's admissibility argument alone. An exact dynamic program over (lens, slot) is a cheap independent reference here.

## Prior work

- Within the paper: Section 6.1 lists three efficiency options, a search order that starts with the first lens closest to its POI, an every-other-lens search (2m C(m minus h, n minus h) leaves), and the unimplemented dynamic program. None changes the bound. Section 6.3 enlarges the search space with split orders.
- Later work: not searched (quick depth). Order-aware lower bounds are a common branch-and-bound device in general; whether later lens-layout or boundary-labeling papers applied one to this problem was not checked.

## Outcomes

- Useful: the order-aware bound lowers nodes processed at 8 lenses by at least 30 percent (geometric-mean ratio to the Equation 6 search at most 0.70, 95 percent interval upper end below 0.90), with the same optimum as the dynamic program on every evaluation route.
- Tie: the 95 percent interval for the geometric-mean ratio lies inside 0.90 to 1.00, meaning the Equation 6 bound is already about as tight on these routes.
- Failure: any route where either bounded search returns a different optimum from the dynamic program, or where the order-aware search processes more nodes than the Equation 6 search. A correct implementation cannot do either, so both point to a bug.
