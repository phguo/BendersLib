from unittest.mock import Mock

import pytest

from benderslib import CST, SolverBase

pytestmark = pytest.mark.fast


@pytest.mark.parametrize("name,optimal,infeasible,unbounded", [
    ("COPT", 1, 2, 3), ("CPLEX", 1, 3, 2), ("CPLEX", 101, 103, 118),
    ("CPLEX", 102, 103, 118), ("GUROBI", 2, 3, 5),
    ("SCIP", "optimal", "infeasible", "unbounded"),
    ("PYOMO", "optimal", "infeasible", "unbounded"),
    ("ORTOOLS", 4, 3, None), ("CPLEXCP", "optimal", "infeasible", None),
])
def test_status(name, optimal, infeasible, unbounded):
    solver = Mock()
    SolverBase.__init__(solver, None)
    for code, expected in [(optimal, CST.OPTIMAL), (infeasible, CST.INFEASIBLE),
                           (unbounded, CST.UNBOUNDED), ("unrecognized", CST.UNKNOWN)]:
        if code is not None:
            SolverBase._update_status(solver, name, code)
            assert solver.status == expected
