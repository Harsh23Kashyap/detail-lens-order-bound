"""Separately implemented validation of the sealed extension run.

Reads only raw outputs (the three JSONL row files, receipts, progress, analysis.json, the run
records and the seal) and recomputes everything from PROTOCOL.md and the paper's Equations 1 to 6.
Nothing from src/ or scripts/ is imported.

Usage: python -B validate/validate_extension.py [--dry-run]
"""
import copy
import gzip
import hashlib
import json
import math
import os
import random
import statistics
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
EXT = os.path.join("results", "extension")
SETS = (("primary_n8", "primary-n8", 8), ("secondary_n5", "secondary-n5", 5), ("secondary_n11", "secondary-n11", 11))
SEEDS = list(range(1000, 1268))
M = 16
ALPHA, BETA, GAMMA, LENS_W = 0.75, 0.15, 0.1, 1.0
Q_TOL = 1e-9
STAT_TOL = 1e-12
BOOT_TOL_R = 0.005
BOOT_TOL_RHO = 0.02


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 16), b""):
            h.update(block)
    return h.hexdigest()


def ring_slots():
    """Tile centres of the 16 ring tiles of a 5 x 5 page, y up, clockwise from the top-left tile."""
    top = [(x + 0.5, 4.5) for x in range(5)]
    right = [(4.5, 4.5 - y) for y in range(1, 5)]
    bottom = [(4.5 - x, 0.5) for x in range(1, 5)]
    left = [(0.5, 0.5 + y) for y in range(1, 4)]
    return top + right + bottom + left


SLOTS = ring_slots()


def angle_term(p0, p1, l0, l1):
    u = (p1[0] - p0[0], p1[1] - p0[1])
    v = (l1[0] - l0[0], l1[1] - l0[1])
    nu, nv = math.hypot(*u), math.hypot(*v)
    if nu == 0 or nv == 0:
        return 0.0
    return math.acos(max(-1.0, min(1.0, (u[0] * v[0] + u[1] * v[1]) / (nu * nv))))


def layout_cost(pois, layout):
    """Q = alpha Cld + beta Csc + gamma Cvc (Equations 1 to 4)."""
    lens = [SLOTS[s] for s in layout]
    cld = sum(math.dist(l, p) for l, p in zip(lens, pois))
    csc = sum(math.dist(lens[i], lens[i + 1]) for i in range(len(lens) - 1))
    cvc = LENS_W / math.pi * sum(angle_term(pois[i], pois[i + 1], lens[i], lens[i + 1]) for i in range(len(lens) - 1))
    return ALPHA * cld + BETA * csc + GAMMA * cvc


def slot_at(start, direction, offset):
    return (start + direction * offset) % M


def layout_ok(layout, n):
    if len(layout) != n or len(set(layout)) != n or not all(isinstance(s, int) and 0 <= s < M for s in layout):
        return False
    for direction in (1, -1):
        offs = [((s - layout[0]) * direction) % M for s in layout]
        if all(offs[i] < offs[i + 1] for i in range(n - 1)):
            return True
    return False


_OPT = {}


def exact_optimum(pois):
    """Independent dynamic program over (lens, offset) for every start slot and direction."""
    key = tuple(map(tuple, pois))
    if key in _OPT:
        return _OPT[key]
    n = len(pois)
    unary = [[ALPHA * math.dist(SLOTS[s], p) for s in range(M)] for p in pois]
    pair = [[[BETA * math.dist(SLOTS[a], SLOTS[b])
              + GAMMA * LENS_W / math.pi * angle_term(pois[i], pois[i + 1], SLOTS[a], SLOTS[b])
              for b in range(M)] for a in range(M)] for i in range(n - 1)]
    best = math.inf
    for start in range(M):
        for direction in (1, -1):
            slot = [slot_at(start, direction, o) for o in range(M)]
            layer = {0: unary[0][start]}
            for i in range(1, n):
                nxt = {}
                for o in range(i, M - (n - i) + 1):
                    b = slot[o]
                    nxt[o] = min(v + pair[i - 1][slot[po]][b] for po, v in layer.items() if po < o) + unary[i][b]
                layer = nxt
            best = min(best, min(layer.values()))
    _OPT[key] = best
    return best


def depth1_gain(pois, q):
    """G: mean over the 32 first-lens nodes of (order-aware bound minus Equation 6 bound), over Q."""
    n = len(pois)
    nearest = [min(math.dist(SLOTS[s], p) for s in range(M)) for p in pois]
    diffs = []
    for start in range(M):
        for direction in (1, -1):
            d = 0.0
            for j in range(1, n):
                reach = min(math.dist(SLOTS[slot_at(start, direction, o)], pois[j]) for o in range(j, M - (n - j) + 1))
                d += ALPHA * (reach - nearest[j])
            diffs.append(d)
    raw = sum(diffs) / len(diffs)
    return raw, raw / q


def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def pearson(a, b):
    ma, mb = statistics.fmean(a), statistics.fmean(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    return num / den if den else 0.0


def spearman(a, b):
    return pearson(ranks(a), ranks(b))


def percentile_ci(stats):
    stats = sorted(stats)
    b = len(stats)
    return stats[int(0.025 * b)], stats[int(math.ceil(0.975 * b)) - 1]


def boot_mean_ci(vals, seed, reps=10000):
    rng = random.Random(seed)
    n = len(vals)
    return percentile_ci(statistics.fmean(rng.choices(vals, k=n)) for _ in range(reps))


def boot_spearman_ci(a, b, seed, reps=10000):
    rng = random.Random(seed)
    n = len(a)
    out = []
    for _ in range(reps):
        idx = rng.choices(range(n), k=n)
        out.append(spearman([a[i] for i in idx], [b[i] for i in idx]))
    return percentile_ci(out)


def decide(errors, mismatches, above, halfwidth, below1, point, hi, lo):
    if errors or mismatches or above:
        return "failure"
    if halfwidth > 0.125 or below1 < 20:
        return "inconclusive"
    if point <= 0.70 and hi < 0.90:
        return "supported"
    if hi < 0.90:
        return "real but smaller than predicted"
    if lo >= 0.90 and hi <= 1.00:
        return "tie"
    return "inconclusive"


def load(pkg):
    d = {"rows": {}, "files": {}}
    for _, fname, _ in SETS:
        rel = os.path.join(EXT, f"{fname}.jsonl")
        with open(os.path.join(pkg, rel)) as f:
            d["rows"][fname] = [json.loads(line) for line in f if line.strip()]
        d["files"][rel] = sha256(os.path.join(pkg, rel))
    for rel in (os.path.join(EXT, "analysis.json"), os.path.join(EXT, "progress.jsonl"), "results/extension-run.json",
                "results/extension-run.runner.json", "results/freeze.json"):
        d["files"][rel] = sha256(os.path.join(pkg, rel))
    with open(os.path.join(pkg, EXT, "analysis.json")) as f:
        d["analysis"] = json.load(f)
    with open(os.path.join(pkg, EXT, "progress.jsonl")) as f:
        d["progress"] = [json.loads(line) for line in f if line.strip()]
    with open(os.path.join(pkg, "results", "extension-run.json")) as f:
        d["run"] = json.load(f)
    with open(os.path.join(pkg, "results", "extension-run.runner.json")) as f:
        d["runner"] = json.load(f)
    with open(os.path.join(pkg, "results", "freeze.json")) as f:
        d["seal"] = json.load(f)
    d["seal_now"] = {rel: sha256(os.path.join(pkg, rel)) if os.path.exists(os.path.join(pkg, rel)) else None
                     for rel in d["seal"]["files"]}
    rdir = os.path.join(pkg, EXT, "receipts")
    d["receipts"] = {}
    digest = hashlib.sha256()
    for name in sorted(os.listdir(rdir)):
        path = os.path.join(rdir, name)
        digest.update(f"{name} {sha256(path)}\n".encode())
        with gzip.open(path, "rt") as f:
            d["receipts"][name] = json.load(f)
    d["files"][os.path.join(EXT, "receipts/*.json.gz")] = digest.hexdigest()
    return d


def close(a, b, tol=STAT_TOL):
    return isinstance(a, (int, float)) and isinstance(b, (int, float)) and abs(a - b) <= tol * max(1.0, abs(a), abs(b))


def run_checks(d, bootstrap=True):
    checks, recomputed = [], {}

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    bad_seal = [rel for rel, digest in d["seal"]["files"].items() if d["seal_now"].get(rel) != digest]
    add("seal: every sealed file matches results/freeze.json", not bad_seal, f"{len(d['seal']['files']) - len(bad_seal)} of {len(d['seal']['files'])} match" + (f"; changed: {bad_seal}" if bad_seal else ""))

    run, runner = d["run"], d["runner"]
    add("run record: ran, exit 0, no route failures", run.get("ran") is True and run.get("exit_code") == 0 and run.get("route_failures") == 0, f"exit_code {run.get('exit_code')}, route_failures {run.get('route_failures')}")
    add("run record: runner fields unchanged and runner file hash matches", all(run.get(k) == v for k, v in runner.items()) and run.get("runner_record", {}).get("sha256") == d["files"]["results/extension-run.runner.json"], "")

    receipt_sha = d["seal"]["files"]
    errors_by_set = {}
    for key, fname, n in SETS:
        rows = d["rows"][fname]
        seeds = [r.get("seed") for r in rows]
        add(f"{fname}: 268 rows, seeds 1000 to 1267 in order", seeds == SEEDS, f"{len(rows)} rows")
        shape = [r.get("seed") for r in rows if r.get("n") != n or r.get("m") != M or len(r.get("pois", [])) != n]
        add(f"{fname}: n = {n}, m = 16 and n POIs on every row", not shape, f"bad rows: {shape[:5]}")
        inside = [r["seed"] for r in rows if not all(1 - 1e-9 <= c <= 4 + 1e-9 for p in r.get("pois", []) for c in p)]
        add(f"{fname}: every POI inside the 3 x 3 tile map area", not inside, f"outside: {inside[:5]}")
        errors = [r.get("seed") for r in rows if "error" in r or not all(k in r.get("methods", {}) for k in ("eq6", "order", "dp"))]
        errors_by_set[key] = errors
        add(f"{fname}: no route error and all three methods present", not errors, f"{len(errors)} errors")
        if errors or shape:
            continue
        nodes_full = 2 * M * sum(math.comb(M - n + j, j) for j in range(n))
        tree_bad = [r["seed"] for r in rows if (r["full_tree_nodes"], r["full_tree_leaves"], r["paper_tree_size"]) != (nodes_full, 2 * M * math.comb(M - 1, n - 1), 2 * M * math.comb(M, n))]
        add(f"{fname}: full tree counts match 2m sum C(m-n+j, j), 2m C(m-1, n-1), 2m C(m, n)", not tree_bad, f"full tree nodes {nodes_full}; bad: {tree_bad[:5]}")
        lay_bad = [(r["seed"], k) for r in rows for k in ("eq6", "order", "dp") if not layout_ok(r["methods"][k]["layout"], n)]
        add(f"{fname}: every layout uses n distinct slots in one direction within one lap", not lay_bad, f"bad: {lay_bad[:5]}")
        q_bad = [(r["seed"], k) for r in rows for k in ("eq6", "order", "dp") if not lay_bad and abs(layout_cost(r["pois"], r["methods"][k]["layout"]) - r["methods"][k]["q"]) > Q_TOL]
        add(f"{fname}: reported q equals Equations 1 to 4 on the reported layout (1e-9)", not q_bad and not lay_bad, f"bad: {q_bad[:5]}")
        opt_bad = []
        for r in rows:
            q_star = exact_optimum(r["pois"])
            opt_bad += [(r["seed"], k) for k in ("eq6", "order", "dp") if abs(r["methods"][k]["q"] - q_star) > Q_TOL]
        add(f"{fname}: all three methods reach the independent DP optimum (1e-9)", not opt_bad, f"{len(rows) * 3 - len(opt_bad)} of {len(rows) * 3} method results optimal; bad: {opt_bad[:5]}")
        positive = all(isinstance(r["methods"][k]["nodes"], int) and r["methods"][k]["nodes"] >= n for r in rows for k in ("eq6", "order"))
        within = all(r["methods"][k]["nodes"] <= nodes_full for r in rows for k in ("eq6", "order"))
        add(f"{fname}: node counts are integers between n and the full tree size", positive and within, "")

        missing, mismatch, wrong_inputs = [], [], []
        for r in rows:
            rec = d["receipts"].get(f"n{n}-seed{r['seed']}.json.gz")
            if rec is None:
                missing.append(r["seed"])
                continue
            if rec.get("returncode") != 0 or rec.get("timed_out") or json.loads(rec.get("stdout", "null")) != r:
                mismatch.append(r["seed"])
            ins = {os.path.relpath(k, PKG) if os.path.isabs(k) else k: v for k, v in rec.get("input_sha256", {}).items()}
            if ins.get("scripts/solve_route.py") != receipt_sha.get("scripts/solve_route.py") or ins.get("src/lenslayout.py") != receipt_sha.get("src/lenslayout.py"):
                wrong_inputs.append(r["seed"])
        add(f"{fname}: each row equals its receipt stdout (exit 0, not timed out)", not missing and not mismatch, f"missing {missing[:5]}, mismatched {mismatch[:5]}")
        add(f"{fname}: receipt input hashes equal the seal", not wrong_inputs, f"{len(rows) - len(wrong_inputs)} of {len(rows)}")

        rep = d["analysis"].get(key, {})
        eq6 = [r["methods"]["eq6"]["nodes"] for r in rows]
        order = [r["methods"]["order"]["nodes"] for r in rows]
        logr = [math.log(o / e) for o, e in zip(order, eq6)]
        gm = math.exp(statistics.fmean(logr))
        med_r = statistics.median([o / e for o, e in zip(order, eq6)])
        below1 = sum(o < e for o, e in zip(order, eq6))
        above = [r["seed"] for r, o, e in zip(rows, order, eq6) if o > e]
        mism = [r["seed"] for r in rows if any(abs(r["methods"][k]["q"] - r["methods"]["dp"]["q"]) > Q_TOL for k in ("eq6", "order"))]
        sd = statistics.stdev(logr)
        eq6_full = statistics.median([e / r["full_tree_nodes"] for e, r in zip(eq6, rows)])
        recomputed[key] = {"routes": len(rows), "geometric_mean_R": gm, "median_R": med_r, "routes_R_below_1": below1,
                           "order_above_eq6": above, "optimum_mismatch": mism, "sd_log_R": sd,
                           "median_nodes": {"eq6": statistics.median(eq6), "order": statistics.median(order)},
                           "median_eq6_nodes_over_full_tree": eq6_full}
        add(f"{fname}: routes, errors, mismatch and R above 1 lists match", rep.get("routes") == len(rows) and rep.get("errors") == errors and rep.get("optimum_mismatch") == mism and rep.get("order_above_eq6") == above, f"routes {len(rows)}, mismatches {len(mism)}, R above 1 {len(above)}")
        add(f"{fname}: geometric-mean R recomputed (relative 1e-12)", close(gm, rep.get("geometric_mean_R")), f"recomputed {gm!r}, reported {rep.get('geometric_mean_R')!r}")
        ratios = sorted(o / e for o, e in zip(order, eq6))
        mid = (ratios[(len(ratios) - 1) // 2], ratios[len(ratios) // 2])
        med_ok = isinstance(rep.get("median_R"), float) and mid[0] - STAT_TOL <= rep["median_R"] <= mid[1] + STAT_TOL
        add(f"{fname}: reported median R lies between the two middle R values; SD of log R and routes with R below 1 recomputed", med_ok and close(sd, rep.get("sd_log_R")) and rep.get("routes_R_below_1") == below1, f"middle R values {mid}, reported median {rep.get('median_R')!r}, SD {sd!r}, below 1 {below1}")
        add(f"{fname}: median nodes recomputed", rep.get("median_nodes") == recomputed[key]["median_nodes"], f"{recomputed[key]['median_nodes']}")
        secs = {k: statistics.median([r["methods"][k]["seconds"] for r in rows]) for k in ("eq6", "order", "dp")}
        add(f"{fname}: median seconds equal the median of the row timings", all(close(secs[k], rep.get("median_seconds", {}).get(k)) for k in secs), f"{secs}")
        lo, hi = rep.get("ci95_R", [math.nan, math.nan])
        half = (math.log(hi) - math.log(lo)) / 2
        add(f"{fname}: reported half-width equals half the log width of the reported interval", close(half, rep.get("halfwidth_log")), f"{half!r}")
        add(f"{fname}: reported interval contains the reported point", lo <= rep.get("geometric_mean_R", math.nan) <= hi, f"[{lo}, {hi}]")
        if bootstrap:
            blo, bhi = boot_mean_ci(logr, 0)
            recomputed[key]["ci95_R_independent_bootstrap"] = [math.exp(blo), math.exp(bhi)]
            add(f"{fname}: independent bootstrap interval within {BOOT_TOL_R} of the reported one", abs(math.exp(blo) - lo) <= BOOT_TOL_R and abs(math.exp(bhi) - hi) <= BOOT_TOL_R, f"independent [{math.exp(blo):.4f}, {math.exp(bhi):.4f}], reported [{lo:.4f}, {hi:.4f}]")
        if key == "primary_n8":
            dec = decide(errors, mism, above, half, below1, gm, hi, lo)
            recomputed["primary_endpoint"] = {"geometric_mean_R": gm, "decision": dec, "routes": len(rows)}
            add("primary: decision re-derived from the PROTOCOL.md rules", dec == rep.get("decision") and dec == d["run"].get("primary_decision"), f"re-derived {dec}, reported {rep.get('decision')}")
            raw_g, g = zip(*(depth1_gain(r["pois"], r["methods"]["dp"]["q"]) for r in rows))
            gain_rep = [r["methods"].get("gain", {}).get("depth1_bound_gain") for r in rows]
            add("primary: depth-1 bound gain recomputed from the POIs (1e-9)", all(isinstance(x, float) and abs(x - y) <= 1e-9 for x, y in zip(gain_rep, raw_g)), "")
            rho = spearman(list(g), logr)
            mech = rep.get("mechanism", {})
            recomputed["mechanism"] = {"spearman_G_vs_logR": rho}
            add("primary: Spearman rho between G and log R recomputed (1e-9)", close(rho, mech.get("spearman_gain_vs_logR"), 1e-9), f"recomputed {rho!r}, reported {mech.get('spearman_gain_vs_logR')!r}")
            mlo, mhi = mech.get("ci95", [math.nan, math.nan])
            shown = mech.get("spearman_gain_vs_logR", 0) < 0 and mhi < 0
            add("primary: mechanism verdict follows the protocol rule (rho below 0 and interval below 0)", (mech.get("verdict") == "not shown") == (not shown), f"verdict {mech.get('verdict')}, interval [{mlo}, {mhi}]")
            if bootstrap:
                rlo, rhi = boot_spearman_ci(list(g), logr, 1)
                recomputed["mechanism"]["ci95_independent_bootstrap"] = [rlo, rhi]
                add(f"primary: independent bootstrap interval for rho within {BOOT_TOL_RHO} of the reported one", abs(rlo - mlo) <= BOOT_TOL_RHO and abs(rhi - mhi) <= BOOT_TOL_RHO, f"independent [{rlo:.4f}, {rhi:.4f}], reported [{mlo:.4f}, {mhi:.4f}]")

    prog = d["progress"]
    expected = [(f, s) for _, f, _ in SETS for s in SEEDS]
    add("progress: 804 entries, one per set and seed in run order, all ok", [(p.get("set"), p.get("seed")) for p in prog] == expected and all(p.get("ok") is True for p in prog), f"{len(prog)} entries")
    add("receipts: exactly 804 receipt files", len(d["receipts"]) == 804 and d["run"].get("receipts") == 804, f"{len(d['receipts'])} files")
    return checks, recomputed


def corruptions():
    def swap_rows(d):
        r = d["rows"]["primary-n8"]
        r[0], r[1] = r[1], r[0]

    def order_nodes(d):
        d["rows"]["primary-n8"][10]["methods"]["order"]["nodes"] += 1

    def eq6_q(d):
        d["rows"]["primary-n8"][20]["methods"]["eq6"]["q"] += 0.01

    def replace_member(d):
        d["rows"]["primary-n8"][-1]["seed"] = 1268

    def drop_member(d):
        del d["rows"]["secondary-n11"][100]

    def swap_labels(d):
        m = d["rows"]["primary-n8"][5]["methods"]
        m["eq6"], m["order"] = m["order"], m["eq6"]

    def flip_decision(d):
        d["analysis"]["primary_n8"]["decision"] = "tie"

    def flip_mechanism(d):
        d["analysis"]["primary_n8"]["mechanism"]["verdict"] = "shown"

    def change_sealed_file(d):
        d["seal_now"]["src/lenslayout.py"] = "0" * 64

    def move_poi(d):
        d["rows"]["secondary-n5"][7]["pois"][2][0] += 0.05

    return [("reorder: swap the first two primary rows", swap_rows),
            ("score change: order-aware nodes plus 1 on one primary route", order_nodes),
            ("score change: Equation 6 q plus 0.01 on one primary route", eq6_q),
            ("membership change: last primary seed replaced by 1268", replace_member),
            ("membership change: one 11-lens route dropped", drop_member),
            ("label flip: eq6 and order results swapped on one primary route", swap_labels),
            ("label flip: primary decision changed to tie", flip_decision),
            ("label flip: mechanism verdict changed to shown", flip_mechanism),
            ("hash: a sealed source file differs from the seal", change_sealed_file),
            ("input change: one POI moved on a 5-lens route", move_poi)]


def main(argv):
    dry = "--dry-run" in argv
    d = load(PKG)
    checks, recomputed = run_checks(d)
    tests = []
    for name, fn in corruptions():
        bad = copy.deepcopy(d)
        fn(bad)
        res, _ = run_checks(bad, bootstrap=False)
        failed = [c["name"] for c in res if not c["ok"]]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed})
    out = {"validator": "validate/validate_extension.py", "label": "separately implemented local validation",
           "inputs": d["files"], "passed": all(c["ok"] for c in checks), "checks": checks,
           "corruption_tests": tests, "recomputed": recomputed,
           "notes": ["Slot coordinates: tile centres of the 16 ring tiles, y up, clockwise from the top-left tile, as PROTOCOL.md describes; Equations 1 to 4 recomputed on every reported layout.",
                     "Bootstrap intervals use an independent resampling routine with the registered seeds, so they are compared within a tolerance, not exactly.",
                     "For an even route count any value between the two middle R values is a median, so the median R check accepts that closed interval.",
                     "Corruption tests rerun every check except the two bootstrap comparisons."]}
    if dry:
        print(json.dumps({"passed": out["passed"], "failed": [c for c in checks if not c["ok"]],
                          "corruption": [(t["name"], t["rejected"]) for t in tests], "recomputed": recomputed}, indent=1))
        return 0
    path = os.path.join(PKG, "results", "extension-validation.json")
    with open(path, "x") as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print(f"wrote {os.path.relpath(path, PKG)}: passed={out['passed']}, {sum(c['ok'] for c in checks)} of {len(checks)} checks ok, {sum(t['rejected'] for t in tests)} of {len(tests)} corruptions rejected")
    return 0 if out["passed"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
