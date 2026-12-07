"""Shared runner helpers: paths, toolkit import, one receipt per route solve."""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
TOOLKIT = os.path.abspath(os.path.join(PKG, "..", "..", "toolkit"))
sys.path.insert(0, TOOLKIT)
from prt import integrity  # noqa: E402

SOLVER = os.path.join(PKG, "scripts", "solve_route.py")


def solve_with_receipt(seed, n, methods, receipt_dir, timeout=900):
    receipt = os.path.join(receipt_dir, f"n{n}-seed{seed}.json.gz")
    cmd = [sys.executable, SOLVER, "--seed", str(seed), "--n", str(n), "--methods", ",".join(methods)]
    rec = integrity.run_with_receipt(cmd, receipt, cwd=PKG, timeout=timeout, inputs=(SOLVER, os.path.join(PKG, "src", "lenslayout.py")))
    if rec["returncode"] != 0:
        return {"seed": seed, "n": n, "error": {"returncode": rec["returncode"], "timed_out": rec["timed_out"], "stderr": rec["stderr"][-2000:]}}
    return json.loads(rec["stdout"])


def refuse_existing(path):
    if os.path.exists(path):
        print(f"refusing: {os.path.relpath(path, PKG)} already exists; results are never overwritten", file=sys.stderr)
        sys.exit(3)
