import pytest

from benderslib import CombinatorialBenders
from benderslib.solvers import Gurobi
from tests.support.assertions import assert_optimum
from tests.support.problems import master, params, recourse

pytestmark = pytest.mark.gurobi


@pytest.mark.parametrize("iis", [False, True])
@pytest.mark.parametrize("capacity", [None, 1])
def test_binary_recourse(make, iis, capacity):
    # P12: cost 7 (or infeasible) when closed, 4 when open.
    bd = CombinatorialBenders.from_models(
        master(make), Gurobi, recourse(make, 6, integer=True, capacity=capacity, offset=1),
        Gurobi, ["x"], params=params(use_iis_cut=iis, theta_lb=1))
    bd.solve()
    assert_optimum(bd.result, 4)
    assert bd.result.solution == pytest.approx({"x": 1, "y": 0})
    if capacity:
        assert bd.result.n_feas_cuts > 0
