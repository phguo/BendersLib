import pytest

from benderslib import GeneralizedBenders
from benderslib.solvers import Gurobi
from tests.support.assertions import assert_optimum
from tests.support.problems import master, params, recourse

pytestmark = pytest.mark.gurobi


@pytest.mark.parametrize("offset", [0, -4, 2])
@pytest.mark.parametrize("capacity", [None, 1])
def test_quadratic(make, offset, capacity):
    # P13/P16: min(4, 3) + offset, x=0 excluded if capacity=1.
    bd = GeneralizedBenders.from_models(
        master(make), Gurobi, recourse(make, 2, quadratic=True, offset=offset, capacity=capacity),
        Gurobi, ["x"], params=params(theta_lb=min(0, offset)))
    bd.solve()
    assert_optimum(bd.result, 3 + offset)
    x, y = bd.result.solution["x"], bd.result.solution["y"]
    assert x == pytest.approx(1)
    assert y >= max(0, 2-2*x) - 1e-6
    if capacity is not None:
        assert y <= capacity + 1e-6
    assert 3*x + y*y + offset == pytest.approx(bd.result.obj, abs=1e-6)
