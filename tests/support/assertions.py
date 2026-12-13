import math

import pytest

from benderslib import CST


def assert_support(cut, points, value, anchor, theta="theta"):
    """Check theta >= l(x) over the supplied domain, with equality at anchor."""
    assert cut.sense == CST.GE
    terms = dict(zip(cut.vars, cut.coefs, strict=True))
    scale = terms.pop(theta)
    assert scale > 0
    assert anchor in points
    for point in points:
        bound = (cut.rhs - sum(c * point[v] for v, c in terms.items())) / scale
        assert bound <= value(point) + 1e-7, point
        if point == anchor:
            assert bound == pytest.approx(value(point), abs=1e-7)


def assert_separates(cut, rejected, feasible):
    assert cut.sense in {CST.GE, CST.LE}
    sign = 1 if cut.sense == CST.GE else -1

    def slack(point):
        lhs = sum(c * point[v] for v, c in zip(cut.vars, cut.coefs, strict=True))
        return sign * (lhs - cut.rhs)

    assert slack(rejected) < -1e-7
    for point in feasible:
        assert slack(point) >= -1e-7, point


def assert_optimum(result, expected):
    assert result.status == CST.OPTIMAL
    assert result.obj == pytest.approx(expected, abs=1e-6)
    assert result.lb == pytest.approx(expected, abs=1e-6)
    assert result.gap_abs <= 1e-6
    assert result.n_cuts == result.n_opt_cuts + result.n_feas_cuts
    assert len(result.lb_list) == len(result.ub_list) == len(result.obj_list)
    previous = math.inf
    for lb, candidate, incumbent in zip(result.lb_list, result.ub_list, result.obj_list):
        assert lb <= expected + 1e-6
        assert expected <= incumbent + 1e-6
        assert incumbent == pytest.approx(min(previous, candidate), abs=1e-6)
        previous = incumbent
    assert all(a <= b + 1e-6 for a, b in zip(result.lb_list, result.lb_list[1:]))


def assert_scenarios(result, weights, power=1):
    expected = min(3, sum(w*d**power for w, d in zip(weights, (2, 6))))
    assert_optimum(result, expected)
    x = result.solution[0]["x"]
    assert x == pytest.approx(round(x))
    assert 0 <= round(x) <= 1
    total = 3*x
    for i, (w, d) in enumerate(zip(weights, (2, 6))):
        values = result.solution[i]
        assert values["x"] == pytest.approx(x)
        assert values["y"] >= d*(1-x) - 1e-6
        total += w*values["y"]**power
    assert total == pytest.approx(expected, abs=1e-6)
