# coding:utf-8
# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2021-2026 Peng-Hui Guo <m@guo.ph>

from unittest.mock import Mock

import pytest
from benderslib import BendersSolver, CST, SubProblem, SubProblems
from .contracts import MathContract

from benderslib.solvers import Pyomo
from benderslib.errors import BendersBackendError

try:
    import pyomo.environ as pyo
except ImportError:
    pyo = None

pytestmark = pytest.mark.skipif(pyo is None, reason="Pyomo is not installed")
solvers = [
    "cbc", "cplex", "cplex_direct", "glpk", "highs",
    pytest.param("gurobi", marks=pytest.mark.gurobi),
    pytest.param("gurobi_direct", marks=pytest.mark.gurobi),
]


def create_pyomo_model():
    # Below is an equivalent formulation of "lp.lp"
    model = pyo.ConcreteModel()
    model.x1 = pyo.Var(bounds=(0, 100))
    model.x2 = pyo.Var(bounds=(0, 100))
    model.obj = pyo.Objective(expr=3 * model.x1 + 3 * model.x2, sense=pyo.minimize)
    model.c1 = pyo.Constraint(expr=model.x1 + 2 * model.x2 >= 6)
    model.c2 = pyo.Constraint(expr=2 * model.x1 + model.x2 >= 6)
    return model


def create_ubd_pyomo_model():
    # Below is an equivalent formulation of "lp_ubd.lp"
    model = pyo.ConcreteModel()
    model.x = pyo.Var(bounds=(0, None))
    model.y = pyo.Var(bounds=(0, None))
    model.obj = pyo.Objective(expr=-model.x - model.y, sense=pyo.minimize)
    model.c1 = pyo.Constraint(expr=model.x - model.y <= 1)
    model.c2 = pyo.Constraint(expr=-model.x + model.y <= 1)
    return model


class TestPyomo(MathContract):
    def pytest_generate_tests(self, metafunc):
        # GLPK reports "other" for the conflicting cuts and unbounded LP.
        backends = solvers
        if metafunc.function.__name__ in {"test_add_remove_cut", "test_unbounded_solution"}:
            backends = [name for name in solvers if name != "glpk"]
        metafunc.parametrize("solver", backends)

    @pytest.fixture(autouse=True)
    def skip_if_solver_not_available(self, solver):
        if not pyo.SolverFactory(solver).available(exception_flag=False):
            pytest.skip(f"Solver {solver} is not available")

    @pytest.fixture
    def solver_instance(self, solver):
        model = create_pyomo_model()
        return Pyomo(model, solver=solver)

    @pytest.fixture
    def infeasible_solver_instance(self, solver):
        model = create_pyomo_model()
        model.c3 = pyo.Constraint(expr=model.x1 + model.x2 <= 3)
        return Pyomo(model, solver=solver)

    def test_get_extreme_ray(self, infeasible_solver_instance):
        with pytest.raises(BendersBackendError, match="gurobi_persistent"):
            infeasible_solver_instance.get_extreme_ray()

    @pytest.fixture
    def unbounded_solver_instance(self, solver):
        model = create_ubd_pyomo_model()
        return Pyomo(model, solver=solver)

@pytest.mark.parametrize("domain,bounds", [
    ("Binary", (0, 1)),
    ("NonNegativeReals", (0, None)),
    ("NonNegativeIntegers", (0, None)),
])
def test_domain_bounds_survive(domain, bounds):
    domain = getattr(pyo, domain)
    model = pyo.ConcreteModel()
    model.x = pyo.Var(domain=domain)
    model.y = pyo.Var(domain=pyo.NonNegativeReals)
    model.obj = pyo.Objective(expr=model.x + model.y)
    model.c = pyo.Constraint(expr=model.x + model.y >= 1)

    sub = Pyomo.make_sub_problem(model, ["x"])

    assert sub.x.bounds == bounds
    assert sub.x.domain is pyo.Reals
    assert model.x.domain is domain
    Pyomo(sub, "gurobi_direct")


@pytest.mark.parametrize("count", [0, 2])
def test_active_objectives(count):
    model = create_pyomo_model()
    if count == 0:
        model.obj.deactivate()
    else:
        model.other = pyo.Objective(expr=model.x1)
    with pytest.raises(BendersBackendError, match="one active objective"):
        Pyomo(model, "highs")


def test_range_constraint():
    model = create_pyomo_model()
    model.interval = pyo.Constraint(expr=(1, model.x1 + model.x2, 3))
    with pytest.raises(BendersBackendError, match="both bounds"):
        Pyomo(model, "highs")


def test_negative_bound():
    from benderslib.errors import BendersNotImplementedError
    model = create_pyomo_model()
    model.x1.setlb(-1)
    with pytest.raises(BendersNotImplementedError, match="non-negative"):
        Pyomo(model, "highs")


@pytest.mark.parametrize("collection", [None, list, tuple, iter],
                         ids=["single", "list", "tuple", "generator"])
def test_subproblem_model_dispatch(collection):
    model = pyo.ConcreteModel()
    model.x = pyo.Var(bounds=(0, 1))
    model.obj = pyo.Objective(expr=model.x)
    models = [model] if collection is None else [model, model.clone()]
    supplied = model if collection is None else collection(models)
    factory = Mock(side_effect=lambda native: Mock(model=native))

    solver = BendersSolver.from_models(
        object(), Mock(return_value=Mock()), supplied, factory, ["x"],
        optimality_cut=lambda master, sub: [],
    )

    if collection is None:
        assert isinstance(solver.sub_problem, SubProblem)
        assert solver.sub_problem.model is model
    else:
        assert isinstance(solver.sub_problem, SubProblems)
        assert len(solver.sub_problem) == 2
        assert solver.sub_problem.prob == [0.5, 0.5]
        assert all(sub.model is native for sub, native in zip(solver.sub_problem, models))
    assert factory.call_count == len(models)
    assert all(call.args[0] is native for call, native in zip(factory.call_args_list, models))


@pytest.mark.gurobi
def test_gurobi_mis():
    pytest.importorskip("gurobipy")
    model = create_pyomo_model()
    model.c3 = pyo.Constraint(expr=model.x1 + model.x2 <= 3)
    solver = Pyomo(model, "gurobi_direct")
    solver.solve()
    assert solver.status == CST.INFEASIBLE
    assert solver.compute_iis() == {"x1", "x2"}


def test_scip_duals_unsupported():
    with pytest.raises(BendersBackendError, match="SCIP|scip"):
        Pyomo(create_pyomo_model(), "scip").get_dual_values()


def test_explicit_lower_bound():
    model = pyo.ConcreteModel()
    model.x = pyo.Var(bounds=(2, None))
    model.obj = pyo.Objective(expr=model.x)
    solver = Pyomo(model, "highs")
    assert solver.get_rhs() == [2]
    assert solver.get_var_coefs(["x"]) == {"x": [1]}
    assert model.x.lb == 0


@pytest.mark.gurobi
def test_persistent_model_updates():
    from benderslib import FeasibilityCut

    model = create_pyomo_model()
    solver = Pyomo(model, "gurobi_persistent")
    solver.add_estimators(["theta"], lb=1)
    solver.fix_vars({"x1": 1})
    solver.solve()
    # x1=1 forces x2>=4. The estimator contributes one.
    assert solver.get_obj() == pytest.approx(16)
    solver.unfix_vars(["x1"])
    solver.add_cut(FeasibilityCut(["x2"], [1], 1, CST.EQ), "fixed_y")
    solver.solve()
    assert solver.get_var_values(["x1", "x2"]) == pytest.approx({"x1": 4, "x2": 1})
    solver.remove_cut("fixed_y")
    solver.solve()
    assert solver.get_obj() == pytest.approx(13)


@pytest.mark.gurobi
def test_persistent_certificate():
    model = create_pyomo_model()
    model.c3 = pyo.Constraint(expr=model.x1 + model.x2 <= 3)
    solver = Pyomo(model, "gurobi_persistent")
    solver.solve()
    assert solver.status == CST.INFEASIBLE
    ray = solver.get_extreme_ray()
    assert len(ray) == 5
    assert sum(r*b for r, b in zip(ray, solver.get_rhs(), strict=True)) < 0
