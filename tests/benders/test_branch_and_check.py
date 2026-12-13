import pytest

from benderslib import CST, FeasibilityCut
from benderslib.errors import UnexpectedSubStatusError
from tests.support.fakes import scripted

pytestmark = [pytest.mark.fast, pytest.mark.bnc]


def search(status, where=CST.INCUMBENT, **options):
    bd = scripted(use_bnc=True, **options)
    solver = bd.master_problem.solver
    solver._callback_where = where
    solver._cb_get_var_values.side_effect = lambda names: dict.fromkeys(names, 0)
    solver._cb_get_obj.return_value = 0
    solver._cb_get_bound.return_value = 0

    def run(callback):
        solver.solve()
        callback(solver)
        solver.status = status

    solver._bnc_solve.side_effect = run
    return bd


@pytest.mark.parametrize("where", [CST.NODE, CST.INCUMBENT])
def test_unexpected_status(where):
    bd = search(CST.ERROR, where, sub_status=CST.UNKNOWN)
    with pytest.raises(UnexpectedSubStatusError):
        bd.solve()
    assert bd.result.status == CST.UNKNOWN


def test_duplicate_nodes():
    master = scripted().master_problem
    master._using_bnc = True
    for _ in range(2):
        master.add_cut(FeasibilityCut(["x"], [1], 1, CST.GE))
    assert master.solver._cb_add_cut.call_count == 2


@pytest.mark.parametrize("status", [CST.TIMEOUT, CST.UNKNOWN, CST.ERROR])
def test_unfinished_search(status):
    bd = search(status)
    bd.solve()
    assert bd.result.status != CST.OPTIMAL
    assert bd.result.gap_abs == 2
    assert bd.result.obj == 2


def test_user_termination():
    bd = search(CST.TERMINATED)

    def on_iteration_start(context):
        return CST.TERMINATE

    bd.register(on_iteration_start)
    bd.solve()
    assert bd.result.status == CST.TERMINATED
    bd.sub_problem.solver.solve.assert_not_called()


@pytest.mark.parametrize("where", [CST.INCUMBENT, CST.NODE])
def test_callback_location(where):
    bd = search(CST.TIMEOUT, where, bnc_frac_sol=True)
    seen = []

    def on_opti_cut_generated(context):
        seen.append(context.where)

    bd.register(on_opti_cut_generated)
    bd.solve()
    assert seen == [where]


def test_backend_failure():
    bd = search(CST.ERROR)
    bd.master_problem.solver._bnc_solve.side_effect = RuntimeError("backend failed")
    with pytest.raises(RuntimeError, match="backend failed"):
        bd.solve()
    assert bd.result.status != CST.OPTIMAL
    assert bd.result.gap_abs == float("inf")
