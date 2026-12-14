import sys
from importlib.util import module_from_spec

import pytest

import benderslib as bl
import benderslib.solvers as solvers
from benderslib.errors import UnsupportedCutError
from tests.support.fakes import scripted


def test_public_exports():
    assert bl.CST is bl.BendersConsts
    for name in bl.__all__:
        assert getattr(bl, name) is not None


@pytest.mark.parametrize("name, package", [
    ("Gurobi", "gurobipy"),
    ("Copt", "coptpy"),
    ("Pyomo", "pyomo"),
    ("Scip", "pyscipopt"),
    ("Cplex", "cplex"),
    ("Ortools", "ortools"),
    ("CplexCP", "docplex"),
])
def test_absent_solver(monkeypatch, name, package):
    original = getattr(solvers, name)
    monkeypatch.setitem(sys.modules, f"benderslib.solvers._{name.lower()}", None)

    # Run the imports in a fresh namespace without reloading the shared module.
    spec = solvers.__spec__
    module = module_from_spec(spec)
    spec.loader.exec_module(module)

    unavailable = getattr(module, name)
    with pytest.raises(ImportError, match=f"pip install {package}"):
        unavailable(None)
    assert getattr(solvers, name) is original


def test_invalid_generator():
    bd = scripted()
    with pytest.raises(UnsupportedCutError):
        bl.BendersSolver(bd.master_problem, bd.sub_problem, ["x"], object())
    with pytest.raises(AssertionError):
        bl.BendersSolver(bd.master_problem, bd.sub_problem, ["x"])
    bd.sub_problem.complicating_vars = ["z"]
    with pytest.raises(AssertionError):
        bl.CombinatorialOCGen(bd.master_problem, bd.sub_problem, bd.params)


def test_invalid_oracle():
    with pytest.raises(TypeError):
        bl.OracleBenders(scripted().master_problem, object(), ["x"])
    with pytest.raises(NotImplementedError):
        bl.OracleBenders.from_models()


def test_mutable_defaults():
    left, right = bl.BendersResult(), bl.BendersResult()
    left.solution["x"] = 3
    left.lb_list.append(1)
    assert not right.solution and not right.lb_list
    assert str(right)
    options = bl.BendersParams()
    options.multi_opti_cut = True
    assert not bl.BendersParams().multi_opti_cut


def test_custom_cp_solver():
    class Fixed(bl.SolverCPBase):
        def fix_vars(self, var_values):
            self.model.update(var_values)

        def unfix_vars(self, vars):
            for name in vars:
                self.model.pop(name)

        def get_var_values(self, vars=None):
            return self.model.copy() if vars is None else {k: self.model[k] for k in vars}

        def get_obj(self):
            return self.model["x"]

        def solve(self):
            self.status = bl.CST.OPTIMAL

    problem = bl.SubProblem(Fixed({}), ["x"])
    problem.fix_vars({"x": 2})
    problem.solve()
    assert problem.status == bl.CST.OPTIMAL
    assert problem.get_obj() == 2
    assert problem.get_var_values(["x"]) == {"x": 2}
    problem.unfix_vars(["x"])
    assert problem.get_var_values() == {}
