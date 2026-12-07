# Exposure ledger

Which routes each method has seen, so evaluation routes stay unseen until the sealed run.

| Date | Routes (seeds, lenses) | Methods run | Purpose | Looked at |
|---|---|---|---|---|
| 2026-12-02 | 99001, 4 lenses | exhaustive, Equation 6, dynamic program | smoke check that the code runs | optimum values only |
| 2026-12-02 | 0 to 9 at 5 and 8 lenses (20 routes) | exhaustive, Equation 6, dynamic program | baseline fidelity (development slice) | node counts, optima, seconds |
| 2026-12-02 | 0 to 9 at 8 lenses | none (reads the baseline rows) | discriminating-power check, `results/baseline/power-check.json` | SD of log Equation 6 nodes |
| 2026-12-02 | 90000 to 90004 (3 to 5 lenses), 90100, 90200 | exhaustive, Equation 6, order-aware, dynamic program | unit tests: exactness and admissibility | pass or fail only; order-aware node counts were not printed or recorded |
| 2026-12-02 | 1000 to 1267 at 5, 8 and 11 lenses (804 route solves) | Equation 6, order-aware, dynamic program; depth-1 bound gain at 8 lenses | sealed evaluation run, `results/extension/` | everything: node counts, optima, seconds, `results/extension/analysis.json` |

Until the sealed run started (2026-12-02T07:47:17+0530), evaluation seeds 1000 to 1267 had not been generated or solved by any method, and the order-aware search had not run on any development or evaluation route. From that run on, the evaluation cohort counts as seen.
