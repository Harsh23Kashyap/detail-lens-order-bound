"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    data = json.load(open(DIST))
    problems = []
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs from claims.json")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    for rel, digest in data["sources"].items():
        if sha256(os.path.join(PKG, rel)) != digest:
            problems.append(f"source hash differs: {rel}")
    rows = [json.loads(line) for line in open(os.path.join(PKG, "results/extension/primary-n8.jsonl")) if line.strip()]
    if len(rows) != len(data["routes"]):
        problems.append("route count differs")
    for row, r in zip(rows, data["routes"]):
        m = row["methods"]
        same = (r["seed"] == row["seed"] and r["n"] == row["n"] and r["m"] == row["m"] and r["pois"] == row["pois"]
                and all(r[k][f] == m[k][f] for k in ("eq6", "order") for f in ("nodes", "layout", "q"))
                and all(r["dp"][f] == m["dp"][f] for f in ("layout", "q"))
                and r["R"] == m["order"]["nodes"] / m["eq6"]["nodes"])
        if not same:
            problems.append(f"route seed {row['seed']} differs from primary-n8.jsonl")
    analysis = json.load(open(os.path.join(PKG, "results/extension/analysis.json")))
    for s in data["series"]:
        a = analysis[s["key"]]
        if (s["routes"], s["geometric_mean_R"], s["ci95_R"]) != (a["routes"], a["geometric_mean_R"], a["ci95_R"]):
            problems.append(f"series {s['key']} differs from analysis.json")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the data")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({len(data['routes'])} routes, {len(data['series'])} series, {len(data['claims'])} claims)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
