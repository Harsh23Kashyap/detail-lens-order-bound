# Feasibility

Checked 2026-12-02 on an Apple M4 Pro laptop, macOS 26.7.3 (`sw_vers`), CPU only.

## Tools

- uv 0.11.31 (Homebrew), Python 3.13.14 (uv-managed, pinned in `environment/.python-version`).
- Only dependency: pytest 8.4.2 (with iniconfig, packaging, pluggy 1.7.0, pygments 2.21.0 as resolved). The solver uses the Python standard library only: no numpy, no compiled code, no model files, no downloads.

## Install commands used

```
cd environment
uv lock
uv sync
uv python pin 3.13.14
```

## Lockfile and pinned inputs

- `environment/uv.lock` sha256 6ad8be5ba94041541f38fd1e7ab587a223f297461d806bc0c31534c85f60a575
- `environment/pyproject.toml` sha256 0557faaebaeef034b7c6dc25e8ba5493511c410894b6841c7be22a58a554eaac
- Paper read: author preprint, sha256 17750546ef4e38ec20fa7454ee4289344cb2221c447516727a014a986522955e (kept private; source URL in SOURCES.md).
- Data: none downloaded. Routes are generated from integer seeds by `synthetic_route` in `src/lenslayout.py`, so the generator code is the pinned input.

## Preflight results

- `environment/.venv/bin/python -m pytest -q -p no:cacheprovider tests` from the package root: 27 of 27 tests passed in 1.3 s.
- Development baseline (20 routes, exhaustive search, Equation 6 search and dynamic program each): the 20 route calls took 1.7 s of wall time summed; the whole command took 4 min 22 s, the rest spent before the first call, which is where the shared heavy-job lock waits. Mean seconds per 8-lens route: exhaustive 0.058, Equation 6 0.004, dynamic program 0.001.
- Extension estimate (`unrun`): 268 routes at 8 lenses plus the same 268 seeds at 5 and 11 lenses, 804 solver calls, each a fresh Python process of about 0.1 s, so about 2 minutes of compute plus any lock wait.
- Disk: under 5 MB for the package's code and results.
