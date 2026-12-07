"""Registered analysis for the evaluation cohort (PROTOCOL.md, Analysis plan)."""
import json
import math
import os
import random
import statistics as st
import sys

TOL_Q = 1e-9
FLOOR = 0.125
DISCORDANT_FLOOR = 20
PREDICTED, TIE_EDGE = 0.70, 0.90
BOOT = 10000


def _boot_ci(values, stat, seed):
    rng = random.Random(seed)
    k = len(values)
    draws = sorted(stat([values[rng.randrange(k)] for _ in range(k)]) for _ in range(BOOT))
    return draws[int(0.025 * BOOT)], draws[int(0.975 * BOOT) - 1]


def _ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for t in range(i, j + 1):
            r[order[t]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(pairs):
    xs, ys = _ranks([p[0] for p in pairs]), _ranks([p[1] for p in pairs])
    mx, my = st.mean(xs), st.mean(ys)
    sxy = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
    sxx, syy = sum((a - mx) ** 2 for a in xs), sum((b - my) ** 2 for b in ys)
    return sxy / math.sqrt(sxx * syy) if sxx and syy else 0.0


def check_rows(rows):
    errors = [r["seed"] for r in rows if "error" in r]
    ok = [r for r in rows if "error" not in r]
    mismatch = [r["seed"] for r in ok if abs(r["methods"]["order"]["q"] - r["methods"]["dp"]["q"]) > TOL_Q
                or abs(r["methods"]["eq6"]["q"] - r["methods"]["dp"]["q"]) > TOL_Q]
    over = [r["seed"] for r in ok if r["methods"]["order"]["nodes"] > r["methods"]["eq6"]["nodes"]]
    return ok, errors, mismatch, over


def decide(log_r, mismatch, over, errors):
    if errors or mismatch or over:
        return "failure"
    lo, hi = _boot_ci(log_r, st.mean, seed=0)
    gm, lo_r, hi_r = math.exp(st.mean(log_r)), math.exp(lo), math.exp(hi)
    if sum(x < 0 for x in log_r) < DISCORDANT_FLOOR:
        return "inconclusive: fewer than 20 routes with R below 1"
    if (hi - lo) / 2 > FLOOR:
        return "inconclusive: interval half-width above the precision floor"
    if hi_r < TIE_EDGE and gm <= PREDICTED:
        return "supported"
    if hi_r < TIE_EDGE:
        return "real but smaller than predicted"
    if lo_r >= TIE_EDGE and hi_r <= 1.0:
        return "tie"
    return "inconclusive: interval crosses 0.90"


def summarize(rows, primary=True):
    ok, errors, mismatch, over = check_rows(rows)
    log_r = [math.log(r["methods"]["order"]["nodes"] / r["methods"]["eq6"]["nodes"]) for r in ok]
    out = {"routes": len(rows), "errors": errors, "optimum_mismatch": mismatch, "order_above_eq6": over}
    if not log_r:
        out["decision"] = "failure"
        return out
    lo, hi = _boot_ci(log_r, st.mean, seed=0)
    out.update({
        "geometric_mean_R": math.exp(st.mean(log_r)), "ci95_R": [math.exp(lo), math.exp(hi)],
        "halfwidth_log": (hi - lo) / 2, "sd_log_R": st.stdev(log_r) if len(log_r) > 1 else 0.0,
        "median_R": math.exp(st.median(log_r)), "routes_R_below_1": sum(x < 0 for x in log_r),
        "median_seconds": {m: st.median(r["methods"][m]["seconds"] for r in ok) for m in ("eq6", "order", "dp")},
        "median_nodes": {m: st.median(r["methods"][m]["nodes"] for r in ok) for m in ("eq6", "order")},
    })
    if primary:
        out["decision"] = decide(log_r, mismatch, over, errors)
        pairs = [(r["methods"]["gain"]["depth1_bound_gain"] / r["methods"]["dp"]["q"], x) for r, x in zip(ok, log_r)]
        rho = spearman(pairs)
        rlo, rhi = _boot_ci(pairs, spearman, seed=1)
        out["mechanism"] = {"spearman_gain_vs_logR": rho, "ci95": [rlo, rhi],
                            "verdict": "consistent" if rhi < 0 else "not shown"}
    return out


def main(pkg):
    ext = os.path.join(pkg, "results", "extension")
    load = lambda name: [json.loads(line) for line in open(os.path.join(ext, name))]
    res = {"primary_n8": summarize(load("primary-n8.jsonl"), primary=True),
           "secondary_n5": summarize(load("secondary-n5.jsonl"), primary=False),
           "secondary_n11": summarize(load("secondary-n11.jsonl"), primary=False)}
    with open(os.path.join(ext, "analysis.json"), "x") as f:
        json.dump(res, f, indent=1)
        f.write("\n")
    return res


if __name__ == "__main__":
    from _common import PKG
    print(json.dumps(main(PKG), indent=1))
    sys.exit(0)
