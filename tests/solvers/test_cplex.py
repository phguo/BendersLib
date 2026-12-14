# coding:utf-8
# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2021-2026 Peng-Hui Guo <m@guo.ph>

import pytest
import os
import sys
from .contracts import BaseTestSolver

from benderslib.solvers import Cplex

try:
    import cplex
except ImportError:
    cplex = None

LP_FILE = os.path.join(os.path.dirname(__file__), "lp.lp")
UBD_LP_FILE = os.path.join(os.path.dirname(__file__), "lp_ubd.lp")

pytestmark = pytest.mark.skipif(
    sys.version_info >= (3, 13) and sys.version_info < (3, 14),
    reason="GitHub Actions failed with CPLEX on Python 3.13."
)


@pytest.mark.skipif(cplex is None, reason="CPLEX is not installed")
class TestCplex(BaseTestSolver):

    @pytest.fixture
    def solver_instance(self):
        model = cplex.Cplex()
        model.read(LP_FILE)
        return Cplex(model)

    @pytest.fixture
    def infeasible_solver_instance(self):
        model = cplex.Cplex()
        model.read(LP_FILE)

        # c3: x1 + x2 <= 3
        model.linear_constraints.add(
            lin_expr=[[['x1', 'x2'], [1.0, 1.0]]],
            senses=['L'],
            rhs=[3],
            names=['c3']
        )

        return Cplex(model)

    @pytest.fixture
    def unbounded_solver_instance(self):
        model = cplex.Cplex()
        model.read(UBD_LP_FILE)
        return Cplex(model)

    @pytest.mark.bnc
    @pytest.mark.parametrize("where,fractional,expected", [
        ("INCUMBENT", False, 4), ("NODE", False, 4), ("NODE", True, float("inf")),
    ])
    def test_callback_objective(self, solver_instance, where, fractional, expected):
        from unittest.mock import Mock
        context = Mock()
        context.get_objective_value.return_value = 4
        context.get_feasibilities.return_value = [int(fractional)]
        solver_instance._callback_context = context
        solver_instance._callback_where = where
        assert solver_instance._cb_get_obj() == expected

    def test_range_row_alignment(self):
        with cplex.Cplex() as model:
            model.variables.add(names=["x"], obj=[1])
            model.linear_constraints.add(
                lin_expr=[cplex.SparsePair(ind=["x"], val=[1])],
                senses="R", rhs=[2], range_values=[3], names=["interval"])
            solver = Cplex(model)
            solver.solve()
            assert solver.get_obj() == pytest.approx(2)
            rows = zip(solver.get_rhs(), solver.get_dual_values(), strict=True)
            assert sum(r*d for r, d in rows) == pytest.approx(2)


    @pytest.mark.bnc
    def test_invalid_callback(self, solver_instance):
        from benderslib.errors import BendersCallbackError
        solver_instance._callback_where = "INVALID"
        with pytest.raises(BendersCallbackError):
            solver_instance._cb_get_obj()


    @pytest.mark.parametrize("lower", [-1, 2])
    def test_lower_bound(self, lower):
        from benderslib.errors import BendersNotImplementedError

        with cplex.Cplex() as model:
            model.variables.add(names=["x"], lb=[lower], obj=[1])
            if lower < 0:
                with pytest.raises(BendersNotImplementedError, match="non-negative"):
                    Cplex(model)
                return
            solver = Cplex(model)
            assert solver.get_rhs() == [lower]
            solver.solve()
            assert solver.get_obj() == pytest.approx(lower)

    @pytest.mark.bnc
    def test_node_termination(self, solver_instance):
        from unittest.mock import Mock
        from benderslib import CST
        from benderslib.solvers._cplex import _CplexCallback, IncumbentCallback

        callback = Mock(handler=solver_instance)
        callback.get_solution_source.return_value = IncumbentCallback.solution_source.node_solution
        solver_instance._callback_handler = Mock(return_value=CST.TERMINATE)
        _CplexCallback.__call__(callback)
        assert solver_instance._callback_where == CST.NODE
        assert solver_instance._cb_get_var_values([]) == {}
        callback.get_values.assert_not_called()
        callback.abort.assert_called_once()
