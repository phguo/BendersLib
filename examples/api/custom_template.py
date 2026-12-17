# coding:utf-8
# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2021-2026 Peng-Hui Guo <m@guo.ph>

"""
Template for Customizing Benders Decomposition
===============================================

Use a model or a custom solver to solve the subproblem, then generate cuts
separately. An oracle can also return the solution and cuts together.
All three approaches support callbacks. Fill in the
models and the chosen solution logic before calling ``solve()``.

"""

# %%
# Imports
# -------
#
# Import necessary modules from BendersLib and your preferred solver interface.

from gurobipy import Model
from benderslib import (
    BendersContext, BendersSolver, CallbackBase, CST, Cut, CutGenerator,
    LogicBasedBenders, LogicBasedSubProblem, MasterProblem, Oracle, OracleBenders, SubProblem,
)
from benderslib.solvers import Gurobi


# %%
# Master and subproblem models
# ----------------------------
#
# Define master problem and subproblem using your preferred solver interface.

def make_master_model():
    model = Model("Master")
    # Add master variables and list the complicating variable names in
    # ``complicating_vars`` in the solver setup below.
    ...
    # Add master constraints and set the master objective.
    ...
    model.update()
    return model


def make_sub_model():
    model = Model("Sub")
    # Add copies of the complicating variables using their master model names.
    # BendersLib fixes these copies to the current master solution.
    ...
    # Add subproblem variables, constraints and the subproblem objective.
    ...
    model.update()
    return model


# %%
# Custom subproblem solver
# ------------------------
#
# For logic-based Benders decomposition, a function receives the current
# complicating variable values and returns the status, objective value and
# subproblem variable values. See :doc:`../advanced/lbbd`.

def solve_subproblem(complicating_var_values):
    if all(value > 0.5 for value in complicating_var_values.values()):
        return CST.OPTIMAL, 0.0, {}
    return CST.INFEASIBLE, None, {}


# %%
# To keep state between solves, implement ``solve()`` on a subclass and
# store the results on the instance.

class CustomSubProblem(LogicBasedSubProblem):

    def solve(self):
        self.status, self.obj, self.var_values = solve_subproblem(self.complicating_var_values)


# %%
# Cut generators
# --------------
#
# Use cut generator classes to keep state across iterations. Access the
# problems through ``self.master_problem`` and ``self.sub_problem``.

class OptiCut(CutGenerator):

    def generate(self) -> list[Cut]:
        return opti_cut_generator(self.master_problem, self.sub_problem)


class FeasCut(CutGenerator):

    def generate(self) -> list[Cut]:
        return feas_cut_generator(self.master_problem, self.sub_problem)


# %%
# You can also pass these functions directly to the solver.

def opti_cut_generator(master_problem, sub_problem) -> list[Cut]:
    # Return optimality cuts for a feasible subproblem.
    ...


def feas_cut_generator(master_problem, sub_problem) -> list[Cut]:
    # Return feasibility cuts for an infeasible subproblem.
    ...


# %%
# Oracle
# ------
#
# In :ref:`oracle mode <manual_oracle>`, read the current solution with
# ``master_problem.get_var_values()``. Return ``(optimality_cuts, sub_obj, var_values)``
# for a feasible solution or ``(feasibility_cuts, None, {})`` for infeasibility.
# See :doc:`../advanced/oracle` for a complete implementation.

def evaluate_solution(master_problem: MasterProblem) -> tuple[list[Cut], float | None, dict]:
    ...


class MyOracle(Oracle):

    def evaluate(self):
        return evaluate_solution(self.master_problem)


# %%
# Callbacks
# ---------
#
# Define :doc:`callbacks <../../manual/callbacks>` as methods on a callback
# class or as standalone functions. The function name identifies the event.

class Progress(CallbackBase):

    def on_benders_start(self, context: BendersContext):
        print("Starting Benders decomposition")


def on_iteration_end(context: BendersContext):
    print(f"Finished iteration {context.state.n_iter}")


# %%
# Solver setup and callback registration
# --------------------------------------
#
# Choose one solver setup. Replace the empty list with the names of the
# complicating variables in your model.

if __name__ == '__main__':
    master_problem = MasterProblem(solver_backend=Gurobi(make_master_model()))
    complicating_vars = []

    # Option 1. Supply a subproblem and cut generators.
    sub_problem = SubProblem(solver_backend=Gurobi(make_sub_model()))
    BD = BendersSolver(
        master_problem=master_problem,
        sub_problem=sub_problem,
        complicating_vars=complicating_vars,
        feasibility_cut=FeasCut,  # or feas_cut_generator
        optimality_cut=OptiCut,  # or opti_cut_generator
    )

    # Option 2. Use a custom subproblem solver with separate cut generators.
    # BD = LogicBasedBenders(
    #     master_problem=master_problem,
    #     sub_problem=CustomSubProblem(complicating_vars),  # or solve_subproblem
    #     complicating_vars=complicating_vars,
    #     feasibility_cut=FeasCut,
    #     optimality_cut=OptiCut,
    # )

    # Option 3. Use an oracle to solve the subproblem and generate cuts.
    # BD = OracleBenders(master_problem, MyOracle, complicating_vars)
    # BD = OracleBenders(master_problem, evaluate_solution, complicating_vars)

    # Register callbacks before solving with any setup.
    BD.register(Progress)
    BD.register(on_iteration_end)
    # BD.solve()

# %%
#
# .. tags:: custom: subproblem, custom: cut, benders: lbbd, benders: oracle, callback
