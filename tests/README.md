# tests

27 pytest tests for `src/lenslayout.py` and the runners (`test_lenslayout.py`, `test_runners.py`), both sealed in `results/freeze.json`.

From the package folder, after `cd environment && uv sync --frozen && cd ..`:

```
environment/.venv/bin/python -m pytest -q -p no:cacheprovider tests
```

Expected: `27 passed`.
