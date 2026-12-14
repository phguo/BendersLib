import pytest

from benderslib import CST
from benderslib.errors import BendersCallbackError
from tests.support.fakes import scripted


def test_order_and_short_circuit():
    bd = scripted()
    calls = []

    def register(i):
        def on_master_build(context):
            calls.append(i)
            if i == 2:
                return CST.TERMINATE
        bd.register(on_master_build)

    for i in (1, 2, 3):
        register(i)
    bd.solve()
    assert calls == [1, 2]
    bd.master_problem.solver.solve.assert_not_called()


def test_invalid_name():
    with pytest.raises(BendersCallbackError):
        scripted().register(lambda context: None)


def test_exception(bd, event):
    def fail(context):
        raise RuntimeError(event)
    fail.__name__ = event
    bd.register(fail)
    with pytest.raises(RuntimeError, match=event):
        bd.solve()
