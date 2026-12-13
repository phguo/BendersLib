import pytest

from benderslib import CallbackBase, CST


@pytest.mark.parametrize("form", ["function", "class", "instance"])
@pytest.mark.parametrize("action", [None, CST.PROCEED, CST.TERMINATE])
def test_event(bd, event, form, action):
    calls = []

    def record(context):
        assert context.benders is bd
        assert context.state is bd.result
        assert context.master_problem is bd.master_problem
        assert context.sub_problem is bd.sub_problem
        calls.append(context.state.n_iter)
        return action

    record.__name__ = event
    callback = type("Recorder", (CallbackBase,), {event: staticmethod(record)})
    bd.register({"function": record, "class": callback, "instance": callback()}[form])
    bd.solve()
    if action == CST.TERMINATE:
        assert len(calls) == 1
        assert bd.result.status == CST.TERMINATED
    else:
        twice = event in {"on_iteration_start", "on_before_master_solve",
                          "on_after_master_solve", "on_before_sub_solve",
                          "on_after_sub_solve", "on_new_lower_bound", "on_new_upper_bound"}
        assert len(calls) == (2 if twice else 1)
        assert bd.result.status == (CST.TIMEOUT if "feas_cut" in event else CST.OPTIMAL)
