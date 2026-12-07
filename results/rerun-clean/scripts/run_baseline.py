"""Development-slice baseline: Eq. 6 bounded search against exhaustive search and the exact DP.

Seeds 0 to 9 only. Runs before the protocol seal; never touches evaluation seeds.
"""
import json
import os
import sys
import time

from _common import PKG, integrity, refuse_existing, solve_with_receipt

DEV_SEEDS = range(0, 10)
SIZES = (5, 8)
METHODS = ("exhaustive", "eq6", "dp")


def main():
    out_dir = os.path.join(PKG, "results", "baseline")
    refuse_existing(out_dir)
    receipts = os.path.join(out_dir, "receipts")
    os.makedirs(receipts)
    progress = os.path.join(out_dir, "progress.jsonl")
    failures = 0
    with integrity.open_new(os.path.join(out_dir, "dev.jsonl")) as f:
        for n in SIZES:
            for seed in DEV_SEEDS:
                t0 = time.time()
                rec = solve_with_receipt(seed, n, METHODS, receipts)
                failures += "error" in rec
                f.write(json.dumps(rec) + "\n")
                f.flush()
                integrity.append_progress(progress, {"n": n, "seed": seed, "ok": "error" not in rec, "seconds": round(time.time() - t0, 3)})
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
