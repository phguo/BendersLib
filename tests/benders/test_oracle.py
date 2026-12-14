import pytest

from benderslib import CombinatorialOC, MasterProblem, NoGoodFC, Oracle, OracleBenders
from benderslib.solvers import Gurobi
from tests.support.assertions import assert_optimum
from tests.support.problems import master, params

pytestmark = pytest.mark.gurobi


def evaluate(mp):
    values = mp.get_var_values(["x"])
    if values["x"] < .5:
        return [NoGoodFC(values)], None, {}
    if mp.get_estimator_values()["theta"] < 2:
        return [CombinatorialOC(values, 2), CombinatorialOC(values, 1)], 2, values
    return [], 2, values


class Selection(Oracle):
    def evaluate(self):
        return evaluate(self.master_problem)


@pytest.mark.parametrize("oracle", [Selection, evaluate])
def test_selection(make, oracle):
    # Only the open facility can serve demand. Opening costs 3, service costs 2.
    bd = OracleBenders(MasterProblem(Gurobi(master(make))), oracle, ["x"], params())
    bd.solve()
    assert_optimum(bd.result, 5)
    assert bd.result.solution == {"x": 1}
    assert bd.result.n_feas_cuts == 1
    assert bd.result.n_opt_cuts == 2
