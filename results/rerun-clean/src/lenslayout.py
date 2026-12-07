"""Discrete detail-lens layout after Karnick et al., IEEE TVCG 16(2), 2010, Section 6.1.

Lenses sit on the border slots of a page, in route order, clockwise or counter-clockwise.
Cost Q = alpha*Cld + beta*Csc + gamma*Cvc (Eq. 1 to 4). Searches count every node they create.
"""
import math
import random

ALPHA, BETA, GAMMA = 0.75, 0.15, 0.1
GRID = 5
LENS_W = 1.0


def border_slots(grid=GRID):
    """Centres of the ring tiles of a grid x grid page, clockwise from the top-left corner (y up)."""
    g = grid
    top = [(x + 0.5, g - 0.5) for x in range(g)]
    right = [(g - 0.5, y + 0.5) for y in range(g - 2, 0, -1)]
    bottom = [(x + 0.5, 0.5) for x in range(g - 1, -1, -1)]
    left = [(0.5, y + 0.5) for y in range(1, g - 1)]
    return top + right + bottom + left


def fit_inner(pts, grid=GRID):
    """Scale and centre points into the inner (grid-2) x (grid-2) map area, keeping the aspect ratio."""
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    span = max(max(xs) - min(xs), max(ys) - min(ys), 1e-12)
    s = (grid - 2) / span
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    return [(grid / 2 + (x - cx) * s, grid / 2 + (y - cy) * s) for x, y in pts]


def synthetic_route(seed, n, grid=GRID):
    """n POIs along a start-to-destination line, denser near both ends (Beta(0.5, 0.5)), with sideways jitter."""
    rng = random.Random(seed)
    sx, sy, ex, ey = (rng.uniform(0.0, 1.0) for _ in range(4))
    ts = sorted(rng.betavariate(0.5, 0.5) for _ in range(n))
    dx, dy = ex - sx, ey - sy
    norm = math.hypot(dx, dy) or 1.0
    px, py = -dy / norm, dx / norm
    pts = []
    for t in ts:
        off = rng.gauss(0.0, 0.15)
        pts.append((sx + t * dx + off * px, sy + t * dy + off * py))
    return fit_inner(pts, grid)


class Problem:
    def __init__(self, pois, slots=None, alpha=ALPHA, beta=BETA, gamma=GAMMA, lens_w=LENS_W):
        self.P = list(pois)
        self.B = list(slots) if slots is not None else border_slots()
        self.n, self.m = len(self.P), len(self.B)
        self.a, self.b, self.c = alpha, beta, gamma * lens_w / math.pi
        self.d = [[math.dist(bs, p) for bs in self.B] for p in self.P]
        self.step = min(math.dist(self.B[i], self.B[(i + 1) % self.m]) for i in range(self.m))
        self.pt = [self._pair_table(j) for j in range(self.n - 1)]

    def _pair_table(self, j):
        """pt[s][t]: beta*|L_t - L_s| + gamma*(w/pi)*angle(P_{j+1} - P_j, L_t - L_s) for lens j at s, lens j+1 at t."""
        (x0, y0), (x1, y1) = self.P[j], self.P[j + 1]
        ux, uy = x1 - x0, y1 - y0
        un = math.hypot(ux, uy)
        ux, uy = ux / un, uy / un
        table = [[math.inf] * self.m for _ in range(self.m)]
        for s, (bx0, by0) in enumerate(self.B):
            for t, (bx1, by1) in enumerate(self.B):
                if s == t:
                    continue
                lx, ly = bx1 - bx0, by1 - by0
                ln = math.hypot(lx, ly)
                cos = max(-1.0, min(1.0, (lx * ux + ly * uy) / ln))
                table[s][t] = self.b * ln + self.c * math.acos(cos)
        return table

    def cost(self, layout):
        q = sum(self.a * self.d[j][s] for j, s in enumerate(layout))
        return q + sum(self.pt[j][layout[j]][layout[j + 1]] for j in range(len(layout) - 1))


def full_tree_nodes(m, n):
    """Nodes in the unpruned tree searched here: 2 directions x m start slots x sum over depths."""
    return 2 * m * sum(math.comb(m - 1 - n + k, k - 1) for k in range(1, n + 1))


def full_tree_leaves(m, n):
    return 2 * m * math.comb(m - 1, n - 1)


def paper_tree_size(m, n, split=False):
    """The paper's stated search-space sizes: 2m C(m, n), and 2mn C(m, n) with split orders."""
    return 2 * m * math.comb(m, n) * (n if split else 1)


def _order_tables(prob, slot_of):
    """suf[j][lo]: nearest distance from POI j to a slot at offset lo..hi_j, hi_j = m-1-(n-1-j)."""
    n, m = prob.n, prob.m
    suf = []
    for j in range(n):
        hi = m - 1 - (n - 1 - j)
        row = [math.inf] * (m + 1)
        best = math.inf
        for o in range(hi, -1, -1):
            best = min(best, prob.d[j][slot_of[o]])
            row[o] = best
        suf.append(row)
    return suf


def order_bound_rest(prob, suf, k_next, o_last):
    """Lower bound on the cost still to add when lenses 0..k_next-1 are placed and the last sits at offset o_last."""
    n = prob.n
    ld = sum(suf[j][o_last + j - k_next + 1] for j in range(k_next, n))
    return prob.a * ld + prob.b * prob.step * (n - k_next)


def solve(prob, bound="eq6"):
    """Depth-first search over ordered layouts. bound: 'none' (exhaustive), 'eq6' (paper), 'order' (extension).

    Returns (best Q, best layout as slot indices, nodes processed). A node is one lens placed in one slot.
    """
    if bound not in ("none", "eq6", "order"):
        raise ValueError(bound)
    n, m, a, d, pt = prob.n, prob.m, prob.a, prob.d, prob.pt
    eq6_rest = [a * sum(min(d[j]) for j in range(k, n)) + prob.b * prob.step * (n - k) for k in range(n + 1)]
    state = {"q": math.inf, "layout": None, "nodes": 0}
    layout = []

    def expand(k, o_prev, q_p, slot_of, suf):
        lo, hi = (0, 0) if k == 0 else (o_prev + 1, m - 1 - (n - 1 - k))
        for o in range(lo, hi + 1):
            s = slot_of[o]
            q = q_p + a * d[k][s] + (pt[k - 1][layout[-1]][s] if k else 0.0)
            state["nodes"] += 1
            if k == n - 1:
                if q < state["q"]:
                    state["q"], state["layout"] = q, layout + [s]
                continue
            if bound == "eq6" and q + eq6_rest[k + 1] >= state["q"]:
                continue
            if bound == "order" and q + order_bound_rest(prob, suf, k + 1, o) >= state["q"]:
                continue
            layout.append(s)
            expand(k + 1, o, q, slot_of, suf)
            layout.pop()

    for direction in (1, -1):
        for s0 in range(m):
            slot_of = [(s0 + direction * o) % m for o in range(m)]
            suf = _order_tables(prob, slot_of) if bound == "order" else None
            expand(0, -1, 0.0, slot_of, suf)
    return state["q"], state["layout"], state["nodes"]


def solve_dp(prob):
    """Exact optimum by dynamic programming over (lens, offset) for each start slot and direction."""
    n, m, a, d, pt = prob.n, prob.m, prob.a, prob.d, prob.pt
    best_q, best_layout = math.inf, None
    for direction in (1, -1):
        for s0 in range(m):
            slot_of = [(s0 + direction * o) % m for o in range(m)]
            f = [[math.inf] * m for _ in range(n)]
            back = [[-1] * m for _ in range(n)]
            f[0][0] = a * d[0][slot_of[0]]
            for j in range(1, n):
                for o in range(j, m - (n - 1 - j)):
                    s = slot_of[o]
                    for op in range(j - 1, o):
                        v = f[j - 1][op] + pt[j - 1][slot_of[op]][s]
                        if v < f[j][o]:
                            f[j][o], back[j][o] = v, op
                    f[j][o] += a * d[j][s]
            o_end = min(range(n - 1, m), key=lambda o: f[n - 1][o])
            if f[n - 1][o_end] < best_q:
                offs = [o_end]
                for j in range(n - 1, 0, -1):
                    offs.append(back[j][offs[-1]])
                best_q, best_layout = f[n - 1][o_end], [slot_of[o] for o in reversed(offs)]
    return best_q, best_layout


def depth1_bound_gain(prob):
    """Mechanism measure: mean over the 2m first-lens nodes of (order bound - Eq. 6 bound) for the remaining lenses."""
    n, m = prob.n, prob.m
    eq6 = prob.a * sum(min(prob.d[j]) for j in range(1, n)) + prob.b * prob.step * (n - 1)
    gains = []
    for direction in (1, -1):
        for s0 in range(m):
            slot_of = [(s0 + direction * o) % m for o in range(m)]
            gains.append(order_bound_rest(prob, _order_tables(prob, slot_of), 1, 0) - eq6)
    return sum(gains) / len(gains)
