# validate

- `validate_extension.py`: a separate validator written from PROTOCOL.md and Equations 1 to 6. It imports nothing from `src/` or `scripts/`, reads the kept rows, receipts and analysis, runs its own dynamic program and bootstrap, and plants 10 corruptions that must each be rejected. `python3 -B validate/validate_extension.py --dry-run` prints the result and writes nothing; without `--dry-run` it writes `results/extension-validation.json` once and refuses to overwrite it.
- `compare_rerun.py`: compares the clean rerun in `results/rerun-clean/results/extension/` with the first run (node counts and layouts exact, costs within 1e-12, analysis numbers exact, seconds not compared) and writes `results/rerun.json` once.

Both use the Python standard library only.
