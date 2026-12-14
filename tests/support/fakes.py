"""A scripted relaxation for min x + Q(x), x in {0,1}, Q(x)=2(1-x)."""
from unittest.mock import Mock

from benderslib import (BendersParams, BendersSolver, CST, FeasibilityCut,
                        MasterProblem, OptimalityCut, SubProblem)


def backend():
    return Mock(model=None, _all_vars=["x"], _int_vars=[], _bin_vars=["x"], _constr_num=0)


def scripted(*, rows=((0, 0, 2), (1, 1, 0)), master_status=CST.OPTIMAL,
             sub_status=CST.OPTIMAL, **options):
    """Rows supply x, relaxation objective (theta=0) and recourse."""
    master, sub = backend(), backend()
    steps = iter(rows)

    def solve():
        x, lb, cost = next(steps)
        master.status = master_status
        master.get_obj.return_value = lb
        master.get_var_values.side_effect = lambda names: {v: x if v == "x" else 0 for v in names}
        sub.status = sub_status
        sub.get_obj.return_value = cost
        sub.get_var_values.return_value = {"x": x, "y": cost}

    master.solve.side_effect = solve

    def optimum(mp, sp):
        return [OptimalityCut(["x", "theta"], [2, 1], 2, CST.GE)]

    def feasibility(mp, sp):
        return [FeasibilityCut(["x"], [1], 1, CST.GE)]

    params = BendersParams(**{"log_to_console": False, "iter_limit": 10, **options})
    return BendersSolver(MasterProblem(master), SubProblem(sub, ["x"]), ["x"],
                         optimum, feasibility, params)
