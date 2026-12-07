"""Solve one synthetic route with the named methods; print one JSON object to stdout."""
import argparse
import json
import math
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import lenslayout as ll  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--methods", default="eq6,dp")
    a = ap.parse_args(argv)
    methods = a.methods.split(",")
    pois = ll.synthetic_route(a.seed, a.n)
    prob = ll.Problem(pois)
    out = {"seed": a.seed, "n": a.n, "m": prob.m, "pois": pois,
           "full_tree_nodes": ll.full_tree_nodes(prob.m, a.n), "full_tree_leaves": ll.full_tree_leaves(prob.m, a.n),
           "paper_tree_size": ll.paper_tree_size(prob.m, a.n), "methods": {}}
    for meth in methods:
        t0 = time.perf_counter()
        if meth == "dp":
            q, layout = ll.solve_dp(prob)
            rec = {"q": q, "layout": layout}
        elif meth == "gain":
            rec = {"depth1_bound_gain": ll.depth1_bound_gain(prob)}
        else:
            q, layout, nodes = ll.solve(prob, {"exhaustive": "none"}.get(meth, meth))
            rec = {"q": q, "layout": layout, "nodes": nodes}
        rec["seconds"] = round(time.perf_counter() - t0, 4)
        out["methods"][meth] = rec
    if any(isinstance(r.get("q"), float) and not math.isfinite(r["q"]) for r in out["methods"].values()):
        print(json.dumps(out)); return 3
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
