"""Discriminating-power check on the development slice (before the seal).

Uses baseline quantities only; the order-aware search is not run here.
SD proxy for log R: the across-route SD of log(Equation 6 nodes) at n = 8.
"""
import json
import math
import os
import statistics as st
import sys

from _common import PKG, integrity

FLOOR = 0.125
GAP = math.log(0.90) - math.log(0.70)
Z975, Z95, Z80 = 1.959964, 1.644854, 0.841621
MIN_N = 30


def main():
    rows = [json.loads(line) for line in open(os.path.join(PKG, "results", "baseline", "dev.jsonl"))]
    n8 = [r for r in rows if r["n"] == 8]
    ratios = [r["methods"]["eq6"]["nodes"] / r["full_tree_nodes"] for r in rows]
    sd = st.stdev(math.log(r["methods"]["eq6"]["nodes"]) for r in n8)
    n_floor = math.ceil((Z975 * sd / FLOOR) ** 2)
    n_mde = math.ceil(((Z95 + Z80) * sd / GAP) ** 2)
    out = {
        "paper_ordering": {"routes": len(rows), "eq6_below_full_tree": sum(x < 1 for x in ratios),
                           "max_ratio": max(ratios), "median_ratio_n8": st.median(r["methods"]["eq6"]["nodes"] / r["full_tree_nodes"] for r in n8)},
        "sd_proxy_log_nodes_n8": sd,
        "precision_floor_halfwidth_log": FLOOR,
        "n_for_floor": n_floor,
        "decision_gap_log": GAP,
        "n_for_mde_one_sided_0.05_power_0.80": n_mde,
        "cohort_size": max(MIN_N, n_floor, n_mde),
    }
    with integrity.open_new(os.path.join(PKG, "results", "baseline", "power-check.json")) as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
