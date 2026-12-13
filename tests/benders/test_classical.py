import pytest

from benderslib import ClassicalBenders, MasterProblem, SubProblem
from benderslib.solvers import Gurobi
from tests.support.assertions import assert_optimum
from tests.support.problems import master, params, recourse

pytestmark = pytest.mark.gurobi


@pytest.mark.parametrize("manual", [False, True])
@pytest.mark.parametrize("normalize", [False, True])
def test_continuous(make, manual, normalize):
    # P09 without offset. Minimum x + 2 max(0,3-x) = 3 at the kink.
    m = master(make, cost=1, continuous=True)
    s = recourse(make, 3, slope=1, price=2)
    options = params(cut_normalize=normalize)
    if manual:
        bd = ClassicalBenders(MasterProblem(Gurobi(m)), SubProblem(Gurobi(s)), ["x"], params=options)
    else:
        bd = ClassicalBenders.from_models(m, Gurobi, s, Gurobi, ["x"], params=options)
    bd.solve()
    assert_optimum(bd.result, 3)
    assert bd.result.solution == pytest.approx({"x": 3, "y": 0})
    assert bd.result.n_opt_cuts > 0
