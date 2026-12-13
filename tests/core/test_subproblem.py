from unittest.mock import call

from tests.support.fakes import scripted


def test_current_decision_is_fixed_before_each_solve():
    bd = scripted()
    bd.solve()
    calls = bd.sub_problem.solver.method_calls
    assert [c for c in calls if c[0] in {"fix_vars", "solve"}] == [
        call.fix_vars({"x": 0}), call.solve(), call.fix_vars({"x": 1}), call.solve()]
