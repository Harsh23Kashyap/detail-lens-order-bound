"""Solver checks on toy routes (seeds 90000 and up, outside the development and evaluation seeds)."""
import math
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
import lenslayout as ll  # noqa: E402

TOY = [(90000 + i, n) for i, n in enumerate((3, 4, 4, 5, 5))]


def test_border_ring_is_16_unit_spaced_clockwise():
    b = ll.border_slots()
    assert len(b) == 16 and len(set(b)) == 16
    assert all(math.isclose(math.dist(b[i], b[(i + 1) % 16]), 1.0) for i in range(16))
    assert b[0] == (0.5, 4.5) and b[4] == (4.5, 4.5) and b[5] == (4.5, 3.5)


def test_routes_fill_inner_area_and_are_deterministic():
    p = ll.synthetic_route(90100, 8)
    assert p == ll.synthetic_route(90100, 8)
    xs, ys = [q[0] for q in p], [q[1] for q in p]
    assert min(xs) >= 1 - 1e-9 and max(xs) <= 4 + 1e-9 and min(ys) >= 1 - 1e-9 and max(ys) <= 4 + 1e-9
    assert math.isclose(max(max(xs) - min(xs), max(ys) - min(ys)), 3.0)


def test_cost_matches_hand_computation():
    slots = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0)]
    prob = ll.Problem([(0.0, 1.0), (1.0, 1.0)], slots=slots)
    # lens 0 at slot 0, lens 1 at slot 1: Cld = 1 + 1, Csc = 1, angle between (1, 0) and (1, 0) is 0
    assert math.isclose(prob.cost([0, 1]), 0.75 * 2 + 0.15 * 1)
    # lens 1 at slot 2 instead: Cld = 1 + 0, Csc = sqrt(2), angle 45 degrees scaled by w/pi
    assert math.isclose(prob.cost([0, 2]), 0.75 * 1 + 0.15 * math.sqrt(2) + 0.1 / math.pi * math.pi / 4)


def test_tree_sizes():
    assert ll.full_tree_nodes(16, 8) == 366080 and ll.full_tree_leaves(16, 8) == 205920
    assert ll.paper_tree_size(16, 8) == 411840 and ll.paper_tree_size(16, 8, split=True) == 3294720


@pytest.mark.parametrize("seed,n", TOY)
def test_exhaustive_count_matches_closed_form(seed, n):
    prob = ll.Problem(ll.synthetic_route(seed, n))
    assert ll.solve(prob, "none")[2] == ll.full_tree_nodes(16, n)


@pytest.mark.parametrize("seed,n", TOY)
def test_all_solvers_reach_exhaustive_optimum(seed, n):
    prob = ll.Problem(ll.synthetic_route(seed, n))
    q_ex, lay_ex, _ = ll.solve(prob, "none")
    q_dp, lay_dp = ll.solve_dp(prob)
    assert math.isclose(prob.cost(lay_ex), q_ex, abs_tol=1e-12)
    assert math.isclose(prob.cost(lay_dp), q_dp, abs_tol=1e-12)
    assert abs(q_dp - q_ex) <= 1e-9
    for bound in ("eq6", "order"):
        q, lay, _ = ll.solve(prob, bound)
        assert abs(q - q_ex) <= 1e-9 and math.isclose(prob.cost(lay), q, abs_tol=1e-12)


@pytest.mark.parametrize("seed,n", TOY)
def test_order_bound_is_admissible_and_not_looser(seed, n):
    prob = ll.Problem(ll.synthetic_route(seed, n))
    q_opt = ll.solve_dp(prob)[0]
    eq6_rest = prob.a * sum(min(prob.d[j]) for j in range(1, n)) + prob.b * prob.step * (n - 1)
    for direction in (1, -1):
        for s0 in range(prob.m):
            slot_of = [(s0 + direction * o) % prob.m for o in range(prob.m)]
            rest = ll.order_bound_rest(prob, ll._order_tables(prob, slot_of), 1, 0)
            assert rest >= eq6_rest - 1e-12
    assert ll.depth1_bound_gain(prob) >= -1e-12 and q_opt > 0


def test_unknown_bound_rejected():
    with pytest.raises(ValueError):
        ll.solve(ll.Problem(ll.synthetic_route(90200, 3)), "greedy")
