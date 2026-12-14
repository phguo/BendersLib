# coding:utf-8
# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2021-2026 Peng-Hui Guo <m@guo.ph>

import pytest
from benderslib.errors import BendersNotImplementedError, MismatchedProbabilityError

from benderslib import BendersConsts as CST


class BasicContract:
    """Base test class for solver interfaces.

    Since assertions are consistent across different solver interfaces,
    it can be ensured that all solvers have consistent behavior.
    """

    @pytest.fixture
    def solver_instance(self, *args):
        raise NotImplementedError("solver_instance fixture must be implemented in subclass.")

    def test_initial_status(self, solver_instance):
        assert solver_instance.status == CST.UNSOLVED

    def test_solve(self, solver_instance):
        solver_instance.solve()
        assert solver_instance.status == CST.OPTIMAL

    def test_get_obj(self, solver_instance):
        solver_instance.solve()
        obj = solver_instance.get_obj()
        assert obj == pytest.approx(12.0, abs=1e-6)

    def test_get_var_values(self, solver_instance):
        solver_instance.solve()
        values = solver_instance.get_var_values()
        assert solver_instance.get_var_values([]) == {}
        assert values["x1"] == pytest.approx(2.0, abs=1e-6)
        assert values["x2"] == pytest.approx(2.0, abs=1e-6)

        x1_value = solver_instance.get_var_values(["x1"])["x1"]
        x2_value = solver_instance.get_var_values(["x2"])["x2"]
        assert x1_value == pytest.approx(2.0, abs=1e-6)
        assert x2_value == pytest.approx(2.0, abs=1e-6)

    def test_fix_unfix_vars(self, solver_instance):
        # Fix x1 to 1 and solve
        solver_instance.fix_vars({"x1": 1.0})
        solver_instance.solve()
        x1_value = solver_instance.get_var_values(["x1"])["x1"]
        assert x1_value == pytest.approx(1.0, abs=1e-6)

        # Unfix x1 and solve
        solver_instance.unfix_vars(["x1"])
        solver_instance.solve()
        x1_value = solver_instance.get_var_values(["x1"])["x1"]
        assert x1_value == pytest.approx(2.0, abs=1e-6)
        assert solver_instance.get_obj() == pytest.approx(12.0, abs=1e-6)


class IISContract:
    def test_compute_iis_for_infeasible(self, infeasible_solver_instance):
        infeasible_solver_instance.solve()
        assert infeasible_solver_instance.status == CST.INFEASIBLE
        iis = infeasible_solver_instance.compute_iis()
        assert iis == {'x1', 'x2'}


class MPContract:
    def test_equality_cut(self, solver_instance):
        from benderslib import FeasibilityCut

        # x1=3 forces x2>=1.5 in the common LP relaxation.
        solver_instance.add_cut(FeasibilityCut(["x1"], [1], 3, CST.EQ), "fix_x")
        solver_instance.solve()
        assert solver_instance.status == CST.OPTIMAL
        assert solver_instance.get_obj() == pytest.approx(13.5)
        solver_instance.remove_cut("fix_x")
        solver_instance.solve()
        assert solver_instance.get_obj() == pytest.approx(12)


    @pytest.mark.parametrize("prob, added_obj", [(None, 3.0), ([2.0, 1.0], 8.0)])
    def test_add_estimators(self, solver_instance, prob, added_obj):
        solver_instance.add_estimators(["theta"], prob=[1.0], lb=0.0)
        solver_instance.add_estimators(["theta1", "theta2"], prob=[0.5, 0.5], lb=0.0)
        solver_instance.add_estimators(["weighted_theta1", "weighted_theta2"], prob=prob)
        solver_instance.fix_vars({"weighted_theta1": 2.0, "weighted_theta2": 4.0})
        solver_instance.solve()
        assert solver_instance.get_obj() == pytest.approx(12.0 + added_obj)

    def test_add_remove_cut(self, solver_instance):
        from benderslib import OptimalityCut, FeasibilityCut

        # LHS >= 10 and LHS <= 5 makes the model infeasible
        opti_cut = OptimalityCut(vars=['x1', 'x2'], coefs=[1.0, 2.0], rhs=10.0, sense=CST.GE, name='test_opti_cut')
        solver_instance.add_cut(opti_cut, name='test_opti_cut')
        feas_cut = FeasibilityCut(vars=['x1', 'x2'], coefs=[1.0, 2.0], rhs=5.0, sense=CST.LE, name='test_feas_cut')
        solver_instance.add_cut(feas_cut, name='test_feas_cut')

        # Solve the intentionally infeasible model
        solver_instance.solve()
        assert solver_instance.status == CST.INFEASIBLE

        # Remove the feas_cut
        solver_instance.remove_cut('test_feas_cut')
        solver_instance.solve()
        assert solver_instance.status == CST.OPTIMAL

        # Remove the opti_cut
        solver_instance.remove_cut('test_opti_cut')
        solver_instance.solve()
        assert solver_instance.get_obj() == pytest.approx(12.0, abs=1e-6)


class LinearContract:
    def test_get_var_coefs(self, solver_instance):
        coefs = solver_instance.get_var_coefs()
        assert solver_instance.get_var_coefs([]) == {}
        assert coefs == {'x1': [1.0, 2.0, 1.0, 0.0], 'x2': [2.0, 1.0, 0.0, 1.0]}

    def test_get_rhs(self, solver_instance):
        rhs = solver_instance.get_rhs()
        assert rhs == [6.0, 6.0, 100.0, 100.0]

    def test_get_dual_values(self, solver_instance):
        solver_instance.solve()
        duals = solver_instance.get_dual_values()
        # Variable bounds are also counted as constraints
        expected_duals = [1.0, 1.0, 0.0, 0.0]
        assert len(duals) == len(expected_duals)
        assert duals == pytest.approx(expected_duals, abs=1e-6)

    def test_get_extreme_ray(self, infeasible_solver_instance):
        infeasible_solver_instance.solve()
        assert infeasible_solver_instance.status == CST.INFEASIBLE
        ray = infeasible_solver_instance.get_extreme_ray()
        assert isinstance(ray, list)
        # A positive multiple of a valid Farkas certificate is also valid.
        assert len(ray) == 5
        assert ray[2] > 0
        assert [v / ray[2] for v in ray] == pytest.approx([-1/3, -1/3, 1, 0, 0], abs=1e-6)
        assert sum(a*b for a, b in zip(ray, infeasible_solver_instance.get_rhs(), strict=True)) < 0


class DecompositionContract:
    def test_make_master_problem(self, solver_instance):
        master_problem = solver_instance.make_master_problem(solver_instance.model, ["x1"])
        assert type(master_problem) == type(solver_instance.model)

    def test_make_sub_problem(self, solver_instance):
        sub_problem = solver_instance.make_sub_problem(solver_instance.model, ["x1"])
        assert type(sub_problem) == type(solver_instance.model)


class MathContract(BasicContract, MPContract, LinearContract, DecompositionContract):
    def test_unbounded_solution(self, unbounded_solver_instance):
        unbounded_solver_instance.solve()
        assert unbounded_solver_instance.status == CST.UNBOUNDED

    def test_weight_count(self, solver_instance):
        with pytest.raises(MismatchedProbabilityError):
            solver_instance.add_estimators(["a", "b"], prob=[1.0])


class BaseTestSolver(MathContract, IISContract):
    """Native mathematical programming adapters implement IIS extraction."""


class BaseTestCPSolver(BasicContract, IISContract):
    @pytest.mark.parametrize("method,args", [
        ("add_estimators", (["theta"],)), ("add_cut", (None, "cut")),
        ("remove_cut", ("cut",)), ("get_var_coefs", ()), ("get_rhs", ()),
        ("get_dual_values", ()), ("get_extreme_ray", ()),
        ("make_master_problem", (None, ["x1"])), ("make_sub_problem", (None, ["x1"])),
    ])
    def test_unsupported(self, solver_instance, method, args):
        with pytest.raises(BendersNotImplementedError) as error:
            getattr(solver_instance, method)(*args)
        assert error.value.context["func"] == method
