# coding:utf-8
# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2021-2026 Peng-Hui Guo <m@guo.ph>

import pytest
import os
from benderslib import CST
from .test_solver_base import BaseTestSolver

try:
    import gurobipy as gp
    from benderslib.solvers import Gurobi

    gurobi_available = True
except ImportError:
    gurobi_available = False

LP_FILE = os.path.join(os.path.dirname(__file__), "lp.lp")
UBD_LP_FILE = os.path.join(os.path.dirname(__file__), "lp_ubd.lp")


@pytest.mark.skipif(not gurobi_available, reason="Gurobi is not installed")
class TestGurobi(BaseTestSolver):

    @pytest.mark.parametrize("offset, quadratic, x_value, expected", [
        (-7, False, 1, -2),
        (7, True, 1, 21),
        (7, True, 0.5, float("inf")),
    ])
    def test_node_objective(self, monkeypatch, offset, quadratic, x_value, expected):
        with gp.Model() as model:
            x = model.addVar(vtype=gp.GRB.BINARY, name="x")
            y = model.addVar(name="y")
            objective = offset + 2 * x
            if quadratic:
                objective += (x + y) * (x + y)
            model.setObjective(objective)
            solver = Gurobi(model)
            solver.add_estimators(["theta"])
            solver._callback_where = CST.NODE
            values = {"x": x_value, "y": 2, "theta": 3}
            monkeypatch.setattr(solver, "_cb_get_var_values", lambda: values)

            assert solver._cb_get_obj() == pytest.approx(expected)

    @pytest.fixture
    def solver_instance(self):
        model = gp.read(LP_FILE)
        return Gurobi(model)

    @pytest.fixture
    def infeasible_solver_instance(self):
        model = gp.read(LP_FILE)
        x1 = model.getVarByName("x1")
        x2 = model.getVarByName("x2")
        model.addConstr(x1 + x2 <= 3)
        return Gurobi(model)

    @pytest.fixture
    def unbounded_solver_instance(self):
        model = gp.read(UBD_LP_FILE)
        return Gurobi(model)

    def test_get_extreme_ray_for_infeasible_qp(self):
        with gp.Model() as model:
            x = model.addVar(name="x")
            model.addConstr(x >= 2)
            model.addConstr(x <= 1)
            model.setObjective(x * x + 3 * x + 7)
            solver = Gurobi(model)
            solver.solve()
            assert model.Status == gp.GRB.INFEASIBLE

            ray = solver.get_extreme_ray()

            assert len(ray) == 2
            assert ray[0] < 0 < ray[1]
            assert sum(ray) == pytest.approx(0)
            assert sum(dual * rhs for dual, rhs in zip(ray, solver.get_rhs())) < 0
            assert model.IsQP
            assert model.ObjCon == 7
            assert model.Status == gp.GRB.INFEASIBLE
