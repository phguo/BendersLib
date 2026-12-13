# coding:utf-8
# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2021-2026 Peng-Hui Guo <m@guo.ph>

import pytest
import os
from .contracts import BaseTestSolver

try:
    import coptpy as cp
    from benderslib.solvers import Copt

    copt_available = True
except ImportError:
    copt_available = False

LP_FILE = os.path.join(os.path.dirname(__file__), "lp.lp")
UBD_LP_FILE = os.path.join(os.path.dirname(__file__), "lp_ubd.lp")


@pytest.mark.skipif(not copt_available, reason="COPT is not installed")
class TestCopt(BaseTestSolver):

    @pytest.fixture
    def solver_instance(self):
        env = cp.Envr()
        model = env.createModel()
        model.readLp(LP_FILE)
        return Copt(model)

    @pytest.fixture
    def infeasible_solver_instance(self):
        env = cp.Envr()
        model = env.createModel()
        model.readLp(LP_FILE)
        x1 = model.getVarByName("x1")
        x2 = model.getVarByName("x2")
        model.addConstr(x1 + x2 <= 3)
        return Copt(model)

    @pytest.fixture
    def unbounded_solver_instance(self):
        env = cp.Envr()
        model = env.createModel()
        model.readLp(UBD_LP_FILE)
        return Copt(model)

    @pytest.mark.bnc
    def test_invalid_event(self, solver_instance):
        from benderslib.errors import BendersCallbackError
        for method in (solver_instance._cb_get_obj, solver_instance._cb_get_var_values):
            with pytest.raises(BendersCallbackError):
                method()

    def test_range_and_nonlinear_certificate(self, solver_instance):
        from unittest.mock import Mock
        from benderslib.errors import BendersBackendError
        solver_instance.model = Mock()
        solver_instance.model.getConstrs.return_value = [Mock(lb=1, ub=2)]
        with pytest.raises(BendersBackendError, match="both bounds"):
            solver_instance.get_rhs()
        solver_instance.model.getAttr.return_value = 2
        with pytest.raises(BendersBackendError, match="nonlinear"):
            solver_instance.get_extreme_ray()


    @pytest.mark.parametrize("lower", [-1, 2])
    def test_lower_bound(self, lower):
        from benderslib.errors import BendersNotImplementedError

        env = cp.Envr()
        model = env.createModel()
        model.addVar(name="x", lb=lower, obj=1)
        if lower < 0:
            with pytest.raises(BendersNotImplementedError, match="non-negative"):
                Copt(model)
            return
        solver = Copt(model)
        assert solver.get_rhs() == [lower]
        solver.solve()
        assert solver.get_obj() == pytest.approx(lower)

    @pytest.mark.bnc
    @pytest.mark.parametrize("enabled", [True, False])
    def test_node_dispatch(self, solver_instance, enabled):
        from unittest.mock import Mock
        from benderslib import BendersParams, CST
        from benderslib.solvers._copt import _CoptCallback

        callback = Mock(solver=solver_instance)
        callback.where.return_value = cp.COPT.CBCONTEXT_MIPNODE
        solver_instance.params = BendersParams(bnc_frac_sol=enabled)
        solver_instance._callback_handler = Mock(return_value=CST.TERMINATE)
        _CoptCallback.callback(callback)
        if enabled:
            assert solver_instance._callback_where == CST.NODE
            solver_instance._callback_handler.assert_called_once_with(solver_instance)
            callback.interrupt.assert_called_once()
        else:
            solver_instance._callback_handler.assert_not_called()
            callback.interrupt.assert_not_called()
