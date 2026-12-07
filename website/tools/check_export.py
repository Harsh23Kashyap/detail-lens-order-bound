"""Check an exported route record against the site data and the kept result rows. Usage: check_export.py <file>.
Run from the package folder. Exit 0 only if every field matches."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ROWS = "results/extension/primary-n8.jsonl"


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main(path):
    rec = json.load(open(path))
    problems = []
    data_path = next((p for p in (os.path.join(PKG, "website", "dist", "data.json"), os.path.join(PKG, "website", "public", "data.json")) if os.path.exists(p)), None)
    data = json.load(open(data_path))
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    recomputed = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
    if rec.get("schema") != 1 or rec.get("kind") != "detail-lens route record":
        problems.append("not a route record")
    if rec.get("data_sha256") != recomputed or data.get("data_sha256") != recomputed:
        problems.append("data_sha256 does not match the site data")
    if rec.get("package_version") != data.get("package_version"):
        problems.append("package_version differs")
    claim_ids = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    if not rec.get("claim_ids") or not set(rec["claim_ids"]) <= claim_ids:
        problems.append("claim ids missing or not in claims.json")
    if rec.get("source", {}).get("file") != ROWS or rec["source"].get("sha256") != sha256(os.path.join(PKG, ROWS)):
        problems.append("source file or hash differs")
    rows = {r["seed"]: r for r in (json.loads(line) for line in open(os.path.join(PKG, ROWS)) if line.strip())}
    row = rows.get(rec.get("seed"))
    if row is None:
        problems.append("seed not in the cohort")
    else:
        m = row["methods"]
        for k in ("eq6", "order"):
            for f in ("nodes", "layout", "q"):
                if rec.get(k, {}).get(f) != m[k][f]:
                    problems.append(f"{k}.{f} differs from the kept row")
        for f in ("layout", "q"):
            if rec.get("dp", {}).get(f) != m["dp"][f]:
                problems.append(f"dp.{f} differs from the kept row")
        if rec.get("R") != m["order"]["nodes"] / m["eq6"]["nodes"]:
            problems.append("R is not order nodes over Equation 6 nodes")
        if rec.get("lenses") != row["n"] or rec.get("slots") != row["m"]:
            problems.append("lens or slot count differs")
        if rec.get("same_optimum") != (abs(m["eq6"]["q"] - m["dp"]["q"]) <= 1e-9 and abs(m["order"]["q"] - m["dp"]["q"]) <= 1e-9):
            problems.append("same_optimum flag is wrong")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", f"seed {rec.get('seed')}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
