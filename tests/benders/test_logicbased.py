import pytest

from benderslib import (CST, CombinatorialOC, CutGenerator, LogicBasedBenders,
                        LogicBasedSubProblem, MasterProblem, SubProblem)
from benderslib.solvers import CplexCP, Gurobi, Ortools
from tests.support.assertions import assert_optimum
from tests.support.problems import master, params

pytestmark = pytest.mark.gurobi


def evaluate(values):
    y = 1 - round(values["x"])
    return CST.OPTIMAL, 5*y, {"x": 1-y, "y": y}


class Logical(LogicBasedSubProblem):
    def solve(self):
        self.status, self.obj, self.var_values = evaluate(self.complicating_var_values)


def generate(mp, sp):
    return [CombinatorialOC(mp.get_var_values(["x"]), sp.get_obj())]


class Generator(CutGenerator):
    def generate(self):
        return generate(self.master_problem, self.sub_problem)


@pytest.mark.parametrize("generator", [Generator, generate])
@pytest.mark.parametrize("kind", [
    "class", "function",
    pytest.param("ortools", marks=pytest.mark.ortools),
    pytest.param("cplexcp", marks=pytest.mark.cplexcp),
])
def test_logical_complement(make, generator, kind):
    # P15: y = not x. The choices cost 5 and 3.
    if kind == "cplexcp":
        cp = pytest.importorskip("docplex.cp.model")
        model = cp.CpoModel()
        x = model.binary_var(name="x")
        y = model.binary_var(name="y")
        model.add(x + y == 1)
        model.minimize(5 * y)
        sub = SubProblem(CplexCP(model, {"x": x, "y": y}, {}))
    elif kind == "ortools":
        cp = pytest.importorskip("ortools.sat.python.cp_model")
        model = cp.CpModel()
        x, y = model.new_bool_var("x"), model.new_bool_var("y")
        model.add(x+y == 1)
        model.minimize(5*y)
        sub = SubProblem(Ortools(model, {"x": x, "y": y}, {}))
    else:
        sub = Logical(["x"]) if kind == "class" else evaluate

    bd = LogicBasedBenders(MasterProblem(Gurobi(master(make))), sub, ["x"],
                           optimality_cut=generator, params=params())
    bd.solve()
    assert_optimum(bd.result, 3)
    assert bd.result.solution == pytest.approx({"x": 1, "y": 0})
