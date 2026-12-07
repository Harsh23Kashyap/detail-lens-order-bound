"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import glob
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
ROWS = "results/extension/primary-n8.jsonl"
ANALYSIS = "results/extension/analysis.json"
SERIES = (("secondary_n5", 5), ("primary_n8", 8), ("secondary_n11", 11))


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def input_digest(rel):
    # The validator hashes a receipts glob as "name sha256" lines over the sorted file names.
    if "*" not in rel:
        return sha256(os.path.join(PKG, rel))
    digest = hashlib.sha256()
    for path in sorted(glob.glob(os.path.join(PKG, rel))):
        digest.update(f"{os.path.basename(path)} {sha256(path)}\n".encode())
    return digest.hexdigest()


def route(row):
    m = row["methods"]
    return {
        "seed": row["seed"], "n": row["n"], "m": row["m"], "pois": row["pois"],
        "eq6": {k: m["eq6"][k] for k in ("nodes", "layout", "q")},
        "order": {k: m["order"][k] for k in ("nodes", "layout", "q")},
        "dp": {k: m["dp"][k] for k in ("layout", "q")},
        "R": m["order"]["nodes"] / m["eq6"]["nodes"],
    }


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert input_digest(rel) == digest, f"{rel} changed after {name}"
    rerun = json.load(open(os.path.join(PKG, "results", "rerun.json")))
    assert rerun["matched"] is True, "clean rerun did not match"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    rows = [json.loads(line) for line in open(os.path.join(PKG, ROWS)) if line.strip()]
    analysis = json.load(open(os.path.join(PKG, ANALYSIS)))
    data = {
        "schema": 1, "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "sources": {ROWS: sha256(os.path.join(PKG, ROWS)), ANALYSIS: sha256(os.path.join(PKG, ANALYSIS))},
        "routes": [route(r) for r in rows],
        "series": [{"key": key, "lenses": lenses, "routes": analysis[key]["routes"], "geometric_mean_R": analysis[key]["geometric_mean_R"],
                    "ci95_R": analysis[key]["ci95_R"]} for key, lenses in SERIES],
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    print("wrote", os.path.relpath(OUT, PKG), len(data["routes"]), "routes")


if __name__ == "__main__":
    main()
