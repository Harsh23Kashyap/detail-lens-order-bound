"""Sealed evaluation run (PROTOCOL.md): Equation 6 search, order-aware search and the exact DP.

Refuses to start unless results/freeze.json exists and every sealed file is unchanged,
and refuses to overwrite any earlier result.
"""
import json
import os
import sys
import time

import analyze_extension
from _common import PKG, integrity, solve_with_receipt

EVAL_SEEDS = range(1000, 1268)
PRIMARY = ("primary-n8", 8, ("eq6", "order", "dp", "gain"))
SECONDARY = (("secondary-n5", 5, ("eq6", "order", "dp")), ("secondary-n11", 11, ("eq6", "order", "dp")))


def preflight(pkg):
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        print("refusing: no seal at results/freeze.json", file=sys.stderr)
        return 2
    changed = integrity.check_seal(pkg)
    if changed:
        print("refusing: sealed files changed: " + "; ".join(changed), file=sys.stderr)
        return 2
    for rel in ("results/extension", "results/extension-run.json"):
        if os.path.exists(os.path.join(pkg, rel)):
            print(f"refusing: {rel} already exists; results are never overwritten", file=sys.stderr)
            return 3
    return 0


def main(pkg=PKG):
    code = preflight(pkg)
    if code:
        return code
    out_dir = os.path.join(pkg, "results", "extension")
    receipts = os.path.join(out_dir, "receipts")
    os.makedirs(receipts)
    progress = os.path.join(out_dir, "progress.jsonl")
    outputs, failures = [], 0
    started = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    for name, n, methods in (PRIMARY,) + SECONDARY:
        path = os.path.join(out_dir, f"{name}.jsonl")
        with integrity.open_new(path) as f:
            for seed in EVAL_SEEDS:
                t0 = time.time()
                rec = solve_with_receipt(seed, n, methods, receipts)
                failures += "error" in rec
                f.write(json.dumps(rec) + "\n")
                f.flush()
                integrity.append_progress(progress, {"set": name, "seed": seed, "ok": "error" not in rec,
                                                     "seconds": round(time.time() - t0, 3)})
        outputs.append(os.path.relpath(path, pkg))
    analysis = analyze_extension.main(pkg)
    outputs += [os.path.relpath(os.path.join(out_dir, "analysis.json"), pkg), os.path.relpath(progress, pkg)]
    record = {"ran": True, "started": started, "finished": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
              "exit_code": 1 if failures else 0, "failure_kept": bool(failures), "route_failures": failures,
              "outputs": outputs, "primary_decision": analysis["primary_n8"].get("decision")}
    with integrity.open_new(os.path.join(pkg, "results", "extension-run.json")) as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    return record["exit_code"]


if __name__ == "__main__":
    sys.exit(main())
