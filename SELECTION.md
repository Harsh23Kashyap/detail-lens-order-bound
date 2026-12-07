# Paper selection

Checked 2026-12-02. Quick depth: two candidates shortlisted from the official DigiPen selected-publications list and the OpenAlex works list for author A5061111682 (8 works, 2006 to 2013). Candidates were gated in order and the first that passed was taken. The professor has not named or offered a paper.

Gate questions: authorship verified; full text open; a code or reimplementation path with pip packages; public data; a primary experiment that runs on a CPU-only Apple laptop with free tools in under 30 minutes including its clean rerun; and a scale at which the reported effect still shows.

## Candidate 1: Route Visualization using Detail Lenses

- Venue and year: IEEE Transactions on Visualization and Computer Graphics 16(2), pp. 235 to 247, 2010 (published online 2009). DOI https://doi.org/10.1109/TVCG.2009.65
- Authors and the professor's position: Pushpak Karnick (first author), David Cline, Stefan Jeschke, Anshuman Razdan, Peter Wonka. Verified on page 1 of the preprint: Karnick, Cline and Wonka in the Department of Computer Science, Arizona State University, Tempe; Razdan in the Department of Engineering, Arizona State University Polytechnic Campus; Jeschke "contributed to this paper while working at Arizona State University". The OpenAlex record lists the same five authors. The paper also appears on the DigiPen department page's selected publications.
- Open-access URL: author-posted preprint, 13 pages, https://www.cg.tuwien.ac.at/research/publications/2009/Karnik-2010-routevis/Karnik-2010-routevis-paper.pdf (second copy: https://peterwonka.net/Publications/pdfs/2009.TVCG.Karnick.RouteVisualizationUsingDetailLenses.PreprintJune09.pdf).
- Code and license: no code released. The paper gives no code URL; the system was a Java applet and servlet with a JavaScript front end over Google Maps (Section 7). No LICENSE file exists to read. The mechanism is fully specified by Equations 1 to 6 and Sections 6.1 to 6.3, so it can be reimplemented in Python and numpy.
- Data and license: the paper's routes, POIs and lens imagery came from Google Maps (proprietary, not redistributable, and the 2009 routes cannot be recovered). The node-count result depends only on POI positions and border slots, so a substitute is usable: synthetic polylines, or routes and turn points from OpenStreetMap data (ODbL 1.0). Substitute data choice is `proposed`.
- Feasibility gate:
  - Authorship: pass (first author, verified affiliations and co-authors above).
  - Access: pass (13-page preprint downloaded; sha256 in SOURCES.md).
  - Artifact: pass by reimplementation (no code exists; nothing unlicensed is copied).
  - Data: pass with substitute public or synthetic routes; exact Fig. 14 routes are not reproducible.
  - Compute fit: pass. The full discrete search tree for the worst case the paper reports (8 lenses, 16 border slots, split orders allowed) has 2mn times C(m, n) = 3,294,720 leaves, matching the paper's "about 3.3 million"; the paper's pruned search visited 288,897 nodes. A Python branch-and-bound plus an exhaustive optimality check at this size is estimated, conservatively, at under 10 minutes per run on one CPU core, so the run plus its clean rerun fits in 30 minutes. This is an estimate; nothing has run (`unrun`).
  - Scale: pass at the paper's own scale (16 border slots, up to 14 lenses per page); no downscaling needed.
  - Timing caveat: the Fig. 14 wall-clock columns (seconds and milliseconds on a 3.46 GHz Pentium D) are hardware-bound and are not a reproduction target; the deterministic "Nodes Processed" counts, optimality of the pruned search and the layout metric values are.
- Substance scores: scientific value 17/30 (an exact solver for a small, well-posed layout problem with an explicit bound; modest generality), centrality 23/25 (first-author TVCG paper from his Ph.D. area, listed on his official page), headroom 14/20 (the paper names a search-order heuristic, an every-other-lens search and a dynamic program it did not implement, and does not report pruning on route shapes beyond 9 routes), scale invariance 14/15 (node counts are deterministic and hardware-independent), application and fit 7/10 (geometry and layout optimization in a computer graphics and visualization venue; CPU numpy). Total 75/100.
- Gate result: PASS.

## Candidate 2: Distance-Based Construction Behaviors for Dynamic Grid-Based Worlds

- Venue and year: Artificial Intelligence in the Game Design Process 2, AIIDE 2013 Workshop, AAAI Technical Report WS-13-20 (PDF metadata). DOI https://doi.org/10.1609/aiide.v9i3.12590
- Authors and the professor's position: Charles E. Myers (first author) and Pushpak Karnick (second of two). OpenAlex lists both at DigiPen Institute of Technology; the PDF metadata names the same two authors.
- Open-access URL: https://ojs.aaai.org/index.php/AIIDE/article/download/12590/12438 (6 pages, downloaded).
- Code and license: no code URL seen in a text scan; no LICENSE file to read. Data: none needed (game grid maps would be synthetic).
- Feasibility gate: authorship pass; access pass; compute fit likely pass (distance maps on small grids). Not gated further: candidate 1 passed first. A text scan of the 6 pages found Figures 1 to 4, which are visualizations of distance maps and behaviors, and no table of measured results, so its reproduction target would be qualitative. The paper was scanned, not read in full.
- Substance scores (from the scan): scientific value 10/30, centrality 14/25 (second author on a two-author workshop paper), headroom 12/20, scale invariance 12/15, application and fit 4/10 (game AI rather than graphics). Total 52/100.
- Gate result: not chosen (candidate 1 passed first).

## Chosen paper

Chosen paper: Route Visualization using Detail Lenses (Karnick, Cline, Jeschke, Razdan, Wonka; IEEE TVCG 16(2), 2010).

Why it won: it passed the gate first, it is the professor's first-author journal paper in graphics and visualization, and it reports a deterministic, CPU-sized result (nodes processed by the bounded backtracking search versus the full search tree, with the optimal discrete layout found either way) that a numpy reimplementation can check at the paper's own scale without wall-clock timing. The user study (18 participants) cannot be reproduced and is out of scope.
