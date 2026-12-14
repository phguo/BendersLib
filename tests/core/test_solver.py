import pytest

from benderslib import CST
from benderslib.errors import (BendersSolverError, UnexpectedMasterStatusError,
                               UnexpectedSubStatusError, UnboundedMasterError)
from tests.support.fakes import scripted


@pytest.mark.parametrize("status", [CST.FEASIBLE, CST.UNKNOWN, CST.ERROR, CST.TIMEOUT])
@pytest.mark.parametrize("which", ["master", "sub"])
def test_unexpected_status(which, status):
    bd = scripted(**{which + "_status": status})
    error = UnexpectedMasterStatusError if which == "master" else UnexpectedSubStatusError
    with pytest.raises(error) as exc:
        bd.solve()
    assert exc.value.context["status"] == status
    assert bd.result.status == CST.UNKNOWN
    assert bd.result.lb == -float("inf")
    assert not bd.master_problem.cuts


def test_unbounded_relaxation():
    bd = scripted(master_status=CST.UNBOUNDED)
    with pytest.raises(UnboundedMasterError):
        bd.solve()
    assert bd.result.status == CST.UNKNOWN


def test_infeasible_master():
    bd = scripted(master_status=CST.INFEASIBLE)
    bd.solve()
    assert bd.result.status == CST.INFEASIBLE
    bd.sub_problem.solver.solve.assert_not_called()


def test_single_use():
    bd = scripted()
    assert bd.result.status == CST.UNSOLVED
    bd.solve()
    assert bd.result.status == CST.OPTIMAL
    with pytest.raises(BendersSolverError):
        bd.solve()
