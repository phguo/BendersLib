import pytest

from benderslib import AnnotatedBenders, ClassicalBenders, ClassicalOCGen, CombinatorialBenders
from benderslib.solvers import Gurobi
from tests.support.assertions import assert_optimum
from tests.support.problems import params

pytestmark = pytest.mark.gurobi


@pytest.mark.parametrize("method", [ClassicalBenders, CombinatorialBenders])
def test_original_model(make, method):
    m = make()
    x = m.addVar(name="x", vtype="B")
    y = m.addVar(name="y", vtype="I" if method is CombinatorialBenders else "C")
    m.addConstr(x+y >= 1, name="balance")
    m.setObjective(x + 2*y - 1)
    m.update()
    class UserGenerator(ClassicalOCGen):
        def generate(self):
            return super().generate()

    options = {"optimality_cut": UserGenerator} if method is ClassicalBenders else {}
    bd = AnnotatedBenders(m, Gurobi, ["x"], master_vars=["x"], benders=method,
                          params=params(), **options)
    if options:
        assert isinstance(bd.optimality_cut, UserGenerator)
    bd.solve()
    assert_optimum(bd.result, 0)
    assert bd.result.solution == pytest.approx({"x": 1, "y": 0})
    assert (m.NumVars, m.NumConstrs, m.ObjCon) == (2, 1, -1)
    m.optimize()
    assert m.ObjVal == pytest.approx(bd.result.obj)
