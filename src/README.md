# src

`lenslayout.py` holds the layout model and the searches: the 16-slot border ring on a 5 x 5 tile page, the Equation 1 to 4 cost, synthetic routes from integer seeds (`synthetic_route`), an exhaustive search, the Equation 6 bounded search, the order-aware bounded search and an exact dynamic program used to check optima.

It is sealed in `results/freeze.json`; any edit breaks the seal and the runners refuse to start. Tests: `environment/.venv/bin/python -m pytest -q -p no:cacheprovider tests` from the package folder.
