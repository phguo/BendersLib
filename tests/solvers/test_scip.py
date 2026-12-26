# coding:utf-8
# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2021-2026 Peng-Hui Guo <m@guo.ph>

import pytest
import os
from .contracts import BaseTestSolver

try:
    from pyscipopt import Model
    from benderslib.solvers import Scip

    scip_available = True
except ImportError:
    scip_available = False

LP_FILE = os.path.join(os.path.dirname(__file__), "lp.lp")
UBD_LP_FILE = os.path.join(os.path.dirname(__file__), "lp_ubd.lp")


@pytest.mark.skipif(not scip_available, reason="SCIP is not installed")
class TestScip(BaseTestSolver):

    @pytest.fixture
    def solver_instance(self):
        model = Model()
        model.readProblem(LP_FILE)
        return Scip(model)

    @pytest.fixture
    def infeasible_solver_instance(self):
        model = Model()
        model.readProblem(LP_FILE)
        vars_map = {v.name: v for v in model.getVars(transformed=False)}
        x1 = vars_map["x1"]
        x2 = vars_map["x2"]
        model.addCons(x1 + x2 <= 3)
        return Scip(model)

    @pytest.fixture
    def unbounded_solver_instance(self):
        model = Model()
        model.readProblem(UBD_LP_FILE)
        return Scip(model)

    def test_upper_bound_ray_after_unfix(self, solver_instance):
        solver_instance.fix_vars({"x1": 2, "x2": 2})
        solver_instance.unfix_vars(["x1", "x2"])
        self.test_get_extreme_ray_upper_bounds(solver_instance)
        assert solver_instance.model.getStatus() == "infeasible"

    @pytest.mark.parametrize("method", ["get_dual_values", "get_extreme_ray"])
    def test_invalid_certificate(self, solver_instance, method):
        from unittest.mock import Mock
        from benderslib.errors import BendersBackendError
        model = Mock()
        model.getConss.return_value = [object()]
        model.getDualSolVal.return_value = 1e99
        model.getDualfarkasLinear.return_value = 1e99
        solver_instance.model = model
        with pytest.raises(BendersBackendError, match="invalid"):
            getattr(solver_instance, method)()

    def test_native_lower_bound(self):
        model = Model()
        x = model.addVar(name="x", lb=2)
        model.setObjective(x)
        solver = Scip(model)
        solver.solve()
        assert solver.get_obj() == pytest.approx(2)
        rhs, dual = solver.get_rhs(), solver.get_dual_values()
        assert sum(r*d for r, d in zip(rhs, dual, strict=True)) == pytest.approx(2)
