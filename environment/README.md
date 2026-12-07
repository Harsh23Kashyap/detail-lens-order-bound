# Environment setup on a fresh machine

Needs uv (https://docs.astral.sh/uv/). No network access is needed after `uv sync`; nothing else is downloaded.

```
cd environment
uv sync --frozen
cd ..
environment/.venv/bin/python -m pytest -q -p no:cacheprovider tests
```

`uv sync --frozen` installs exactly what `uv.lock` records (pytest 8.4.2 and its four dependencies) into `environment/.venv`, using the Python pinned in `.python-version` (3.13.14; uv downloads it if missing).

Runs (from the package root; on the original laptop each was wrapped in the shared heavy-job lock):

```
environment/.venv/bin/python scripts/run_baseline.py     # development slice, already run, refuses to overwrite
environment/.venv/bin/python scripts/run_extension.py    # sealed evaluation run, refuses without an intact seal
```

The runners import the toolkit's `prt.integrity` module from `../../toolkit` relative to the package; on a machine without it, copy `prt/integrity.py` beside `scripts/` or set `PYTHONPATH` to a directory that contains the `prt` package.
