"""Runner guards and the registered decision rule, on temporary packages and made-up numbers."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
import analyze_extension as ax  # noqa: E402
import run_extension  # noqa: E402
from _common import integrity  # noqa: E402


def _sealed_pkg(tmp_path):
    (tmp_path / "PROTOCOL.md").write_text("protocol\n")
    integrity.seal(str(tmp_path), ["PROTOCOL.md"])
    return tmp_path


def test_refuses_without_seal(tmp_path):
    assert run_extension.preflight(str(tmp_path)) == 2


def test_refuses_when_sealed_file_changed(tmp_path):
    pkg = _sealed_pkg(tmp_path)
    (pkg / "PROTOCOL.md").write_text("edited\n")
    assert run_extension.preflight(str(pkg)) == 2


def test_refuses_to_overwrite_results(tmp_path):
    pkg = _sealed_pkg(tmp_path)
    assert run_extension.preflight(str(pkg)) == 0
    (pkg / "results" / "extension").mkdir()
    assert run_extension.preflight(str(pkg)) == 3


def test_cohort_is_registered_and_disjoint_from_development():
    seeds = list(run_extension.EVAL_SEEDS)
    assert len(seeds) == 268 and min(seeds) == 1000 and not set(seeds) & set(range(0, 10))


def test_decision_rule():
    half = [math.log(0.5) + 0.01 * ((i % 5) - 2) for i in range(100)]
    assert ax.decide(half, [], [], []) == "supported"
    near_one = [math.log(0.95) + 0.01 * ((i % 5) - 2) for i in range(100)]
    assert ax.decide(near_one, [], [], []) == "tie"
    smaller = [math.log(0.8) + 0.01 * ((i % 5) - 2) for i in range(100)]
    assert ax.decide(smaller, [], [], []) == "real but smaller than predicted"
    assert ax.decide(half, [7], [], []) == "failure"
    assert ax.decide(half, [], [3], []) == "failure"
    assert ax.decide([0.0] * 95 + [math.log(0.5)] * 5, [], [], []).startswith("inconclusive")


def test_spearman_signs():
    assert math.isclose(ax.spearman([(i, -i) for i in range(10)]), -1.0)
    assert math.isclose(ax.spearman([(i, i * i) for i in range(10)]), 1.0)


def test_runner_writes_nothing_when_refusing(tmp_path):
    assert run_extension.main(str(tmp_path)) == 2
    assert not (tmp_path / "results").exists() or not os.listdir(tmp_path / "results")
