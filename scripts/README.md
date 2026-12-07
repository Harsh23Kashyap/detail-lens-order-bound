# scripts

Runners and the registered analysis, all sealed in `results/freeze.json`.

- `solve_route.py`: solves one route with the named methods and prints one JSON object.
- `_common.py`: shared paths, the toolkit import and one receipt per route solve.
- `run_baseline.py`: the development slice (seeds 0 to 9 at 5 and 8 lenses); refuses to overwrite `results/baseline/`.
- `power_check.py`: the discriminating-power check on the development slice, run before the seal.
- `run_extension.py`: the sealed evaluation run (seeds 1000 to 1267 at 5, 8 and 11 lenses); refuses without an intact seal or if `results/extension/` exists.
- `analyze_extension.py`: the registered analysis from PROTOCOL.md; writes `results/extension/analysis.json`.

Run from the package folder with the package interpreter, for example `environment/.venv/bin/python scripts/run_extension.py`. The runners import `prt.integrity` from `../../toolkit`.
