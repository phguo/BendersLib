# coding:utf-8
# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2021-2026 Peng-Hui Guo <m@guo.ph>

import pytest
import os
from benderslib import CST
from .contracts import BaseTestSolver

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

    @pytest.mark.bnc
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

    def test_quadratic_constraint_certificate(self):
        from benderslib.errors import BendersBackendError
        with gp.Model() as model:
            x = model.addVar(name="x")
            model.addConstr(x*x <= 1)
            model.addConstr(x >= 2)
            with pytest.raises(BendersBackendError, match="quadratic"):
                Gurobi(model).get_extreme_ray()

    @pytest.mark.bnc
    @pytest.mark.parametrize("method", ["_cb_get_obj", "_cb_get_bound", "_cb_get_var_values"])
    def test_invalid_event(self, solver_instance, method):
        from benderslib.errors import BendersCallbackError
        solver_instance._callback_where = "INVALID"
        with pytest.raises(BendersCallbackError):
            getattr(solver_instance, method)()

    @pytest.mark.bnc
    def test_unknown_bound(self, solver_instance):
        from unittest.mock import Mock
        solver_instance.model = Mock()
        solver_instance.model.cbGet.return_value = -gp.GRB.INFINITY
        solver_instance._callback_where = CST.NODE
        assert solver_instance._cb_get_bound() == -float("inf")


    @pytest.mark.parametrize("lower", [-1, 2])
    def test_lower_bound(self, lower):
        from benderslib.errors import BendersNotImplementedError

        with gp.Model() as model:
            model.addVar(name="x", lb=lower, obj=1)
            if lower < 0:
                with pytest.raises(BendersNotImplementedError, match="non-negative"):
                    Gurobi(model)
                return
            solver = Gurobi(model)
            assert solver.get_rhs() == [lower]
            solver.solve()
            assert solver.get_obj() == pytest.approx(lower)

    @pytest.mark.bnc
    @pytest.mark.parametrize("enabled,status,expected", [
        (False, "OPTIMAL", False),
        (True, "INFEASIBLE", False), (True, "OPTIMAL", True),
    ])
    def test_node_dispatch(self, solver_instance, enabled, status, expected):
        from unittest.mock import Mock
        from benderslib import BendersParams

        model = Mock()
        model.cbGet.return_value = getattr(gp.GRB, status)
        solver_instance.params = BendersParams(bnc_frac_sol=enabled)
        handler = Mock(return_value=CST.TERMINATE)
        solver_instance._Gurobi__callback_handler = handler
        solver_instance._Gurobi__callback(model, gp.GRB.Callback.MIPNODE)
        if expected:
            assert solver_instance._callback_where == CST.NODE
            handler.assert_called_once_with(solver_instance)
            model.terminate.assert_called_once()
        else:
            handler.assert_not_called()
            model.terminate.assert_not_called()

    @pytest.mark.bnc
    def test_piecewise_node_cannot_set_upper_bound(self, monkeypatch):
        with gp.Model() as model:
            x = model.addVar(name="x")
            model.setPWLObj(x, [0, 1, 2], [0, 1, 4])
            solver = Gurobi(model)
            solver._callback_where = CST.NODE
            monkeypatch.setattr(solver, "_cb_get_var_values", lambda: {"x": 1})
            assert solver._cb_get_obj() == float("inf")
