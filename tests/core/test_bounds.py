import pytest

from benderslib import CST
from tests.support.fakes import scripted


@pytest.mark.parametrize("value", [0, -3, 1e-10, 5])
def test_exact_objective(value):
    bd = scripted(rows=[(1, value, 0)])
    bd.solve()
    assert bd.result.status == CST.OPTIMAL
    assert bd.result.obj == bd.result.lb == bd.result.ub == value
    assert bd.result.gap_abs == 0


def test_worse_candidate_preserves_incumbent():
    bd = scripted(rows=[(0, 0, 2), (1, 1, 4)], iter_limit=2)
    bd.solve()
    assert bd.result.obj_list == [2, 2]
    assert bd.result.ub_list == [2, 5]
    assert bd.result.solution == {"x": 0, "y": 2}
    assert bd.result.gap_abs == 1
    assert bd.result.gap == .5


def test_no_incumbent():
    bd = scripted(sub_status=CST.INFEASIBLE, iter_limit=2)
    bd.solve()
    assert bd.result.status == CST.TIMEOUT
    assert bd.result.n_feas_cuts == 1
    assert bd.result.obj == bd.result.ub == float("inf")
    assert not bd.result.solution
