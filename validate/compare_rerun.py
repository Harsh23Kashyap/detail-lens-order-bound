"""Compare the clean rerun (results/rerun-clean/results/extension) with the sealed run, by the
PROTOCOL.md rerun rule: node counts, layouts and inputs exact, optima within 1e-12, analysis numbers
exact, timings not compared. Writes results/rerun.json once; nothing from src/ or scripts/ is imported.
"""
import gzip
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
FIRST = os.path.join(PKG, "results", "extension")
RERUN_ROOT = os.path.join(PKG, "results", "rerun-clean")
SECOND = os.path.join(RERUN_ROOT, "results", "extension")
FILES = ("primary-n8.jsonl", "secondary-n5.jsonl", "secondary-n11.jsonl")
Q_TOL = 1e-12
TOOLKIT = os.path.abspath(os.path.join(PKG, "..", "..", "toolkit"))
PY = os.path.join(PKG, "environment", ".venv", "bin", "python")


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def rows(base, name):
    with open(os.path.join(base, name)) as f:
        return [json.loads(line) for line in f if line.strip()]


def compare_row(a, b, where, diffs):
    for key in ("seed", "n", "m", "pois", "full_tree_nodes", "full_tree_leaves", "paper_tree_size"):
        if a.get(key) != b.get(key):
            diffs.append(f"{where}.{key}")
    if "error" in a or "error" in b:
        diffs.append(f"{where}: error row")
        return
    if set(a["methods"]) != set(b["methods"]):
        diffs.append(f"{where}.methods keys")
        return
    for meth, ra in a["methods"].items():
        rb = b["methods"][meth]
        for key in set(ra) | set(rb):
            if key == "seconds":
                continue
            va, vb = ra.get(key), rb.get(key)
            if key in ("q", "depth1_bound_gain"):
                if not (isinstance(va, float) and isinstance(vb, float) and abs(va - vb) <= Q_TOL):
                    diffs.append(f"{where}.methods.{meth}.{key}: {va!r} vs {vb!r}")
            elif va != vb:
                diffs.append(f"{where}.methods.{meth}.{key}: {va!r} vs {vb!r}")


def strip_seconds(obj):
    if isinstance(obj, dict):
        return {k: strip_seconds(v) for k, v in obj.items() if k not in ("median_seconds",)}
    return obj


def main():
    diffs, counts = [], {}
    for name in FILES:
        ra, rb = rows(FIRST, name), rows(SECOND, name)
        if len(ra) != len(rb):
            diffs.append(f"{name}: {len(ra)} rows vs {len(rb)}")
        for i, (a, b) in enumerate(zip(ra, rb)):
            compare_row(a, b, f"{name}[{i}]", diffs)
        counts[name] = {"rows_first": len(ra), "rows_rerun": len(rb),
                        "node_counts_compared": sum(len([k for k in r["methods"] if "nodes" in r["methods"][k]]) for r in rb)}
    with open(os.path.join(FIRST, "analysis.json")) as f:
        an_a = json.load(f)
    with open(os.path.join(SECOND, "analysis.json")) as f:
        an_b = json.load(f)
    if strip_seconds(an_a) != strip_seconds(an_b):
        for key in an_a:
            for field in set(an_a[key]) | set(an_b.get(key, {})):
                if field != "median_seconds" and an_a[key].get(field) != an_b.get(key, {}).get(field):
                    diffs.append(f"analysis.json.{key}.{field}: {an_a[key].get(field)!r} vs {an_b.get(key, {}).get(field)!r}")
    pa, pb = rows(FIRST, "progress.jsonl"), rows(SECOND, "progress.jsonl")
    if [(p["set"], p["seed"], p["ok"]) for p in pa] != [(p["set"], p["seed"], p["ok"]) for p in pb]:
        diffs.append("progress.jsonl: set, seed or ok sequence differs")
    names_a = sorted(os.listdir(os.path.join(FIRST, "receipts")))
    names_b = sorted(os.listdir(os.path.join(SECOND, "receipts")))
    if names_a != names_b:
        diffs.append(f"receipts: {len(names_a)} files vs {len(names_b)}")
    bad_receipts = 0
    for name in names_b:
        with gzip.open(os.path.join(SECOND, "receipts", name), "rt") as f:
            rec = json.load(f)
        ins = {os.path.basename(k): v for k, v in rec.get("input_sha256", {}).items()}
        with gzip.open(os.path.join(FIRST, "receipts", name), "rt") as f:
            ins_first = {os.path.basename(k): v for k, v in json.load(f).get("input_sha256", {}).items()}
        if rec.get("returncode") != 0 or rec.get("timed_out") or ins != ins_first:
            bad_receipts += 1
    if bad_receipts:
        diffs.append(f"receipts: {bad_receipts} with a nonzero exit, a timeout or different input hashes")
    with open(os.path.join(RERUN_ROOT, "results", "extension-run.json")) as f:
        run_b = json.load(f)
    with open(os.path.join(PKG, "results", "extension-run.runner.json")) as f:
        run_a = json.load(f)
    for key in ("ran", "exit_code", "failure_kept", "route_failures", "outputs", "primary_decision"):
        if run_a.get(key) != run_b.get(key):
            diffs.append(f"extension-run.json.{key}: {run_a.get(key)!r} vs {run_b.get(key)!r}")
    with open(os.path.join(RERUN_ROOT, "launch.log")) as f:
        log = f.read().split("\n")
    rerun_cmd = (f"cd {TOOLKIT} && python3 -m prt heavy -- /usr/bin/env -i HOME=$HOME PATH=/usr/bin:/bin "
                 f"PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX={RERUN_ROOT}/no-pycache PYTHONPATH={TOOLKIT} "
                 f"{PY} -B {RERUN_ROOT}/scripts/run_extension.py")
    out = {"label": "clean rerun",
           "environment": ("same locked environment (environment/.venv from environment/uv.lock, Python 3.13.14), no new build; "
                           "sealed files copied byte for byte (13 of 13 match results/freeze.json) into results/rerun-clean/ "
                           "with no __pycache__; bytecode writing off (-B, PYTHONDONTWRITEBYTECODE=1) and bytecode reading "
                           "redirected to an empty PYTHONPYCACHEPREFIX; environment cleared with env -i"),
           "commands": [rerun_cmd, f"{PY} -B validate/compare_rerun.py"],
           "rerun_dir": "results/rerun-clean/results/extension",
           "launch_log": [line for line in log if line],
           "compared": ["<set>.jsonl[*].{seed,n,m,pois,full_tree_nodes,full_tree_leaves,paper_tree_size}",
                        "<set>.jsonl[*].methods.{eq6,order}.{nodes,layout,q}", "<set>.jsonl[*].methods.dp.{layout,q}",
                        "primary-n8.jsonl[*].methods.gain.depth1_bound_gain",
                        "analysis.json (every field except median_seconds)", "progress.jsonl[*].{set,seed,ok}",
                        "receipts/*.json.gz {file names, returncode, timed_out, input_sha256}",
                        "extension-run.json.{ran,exit_code,failure_kept,route_failures,outputs,primary_decision}"],
           "excluded_fields": ["methods.*.seconds", "analysis.json.*.median_seconds", "progress.jsonl[*].seconds",
                               "receipt seconds, cmd and cwd paths", "extension-run.json started and finished"],
           "tolerances": {"nodes": "exact", "layout": "exact", "q": Q_TOL, "depth1_bound_gain": Q_TOL,
                          "analysis numbers": "exact"},
           "counts": counts, "receipts_compared": len(names_b),
           "rerun_outputs_sha256": {os.path.relpath(os.path.join(SECOND, n), PKG): sha256(os.path.join(SECOND, n))
                                    for n in FILES + ("analysis.json",)},
           "matched": not diffs, "differences": diffs[:200], "difference_count": len(diffs)}
    with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print(f"wrote results/rerun.json: matched={out['matched']}, {len(diffs)} differences")
    return 0 if out["matched"] else 1


if __name__ == "__main__":
    sys.exit(main())
