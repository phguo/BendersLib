from types import SimpleNamespace

import pytest

from benderslib import CST
from tests.support.fakes import scripted


@pytest.mark.parametrize("absolute,relative,expected", [
    (1, 0, CST.OPTIMAL), (0, .25, CST.OPTIMAL), (1, .25, CST.OPTIMAL),
    (.99, .249, CST.TERMINATED),
])
def test_gap_thresholds(absolute, relative, expected):
    bd = scripted(rows=[(0, 3, 1)], tol_abs=absolute, tol_rel=relative)
    # Stop before another master solve if neither tolerance was reached.
    def on_iteration_end(context):
        return CST.TERMINATE
    bd.register(on_iteration_end)
    bd.solve()
    assert bd.result.status == expected
    assert bd.result.gap_abs == 1
    assert bd.result.gap == .25


def test_time_limit(monkeypatch):
    ticks = iter(range(50))
    monkeypatch.setattr("benderslib.core.time", SimpleNamespace(perf_counter=lambda: next(ticks)))
    bd = scripted(time_limit=1)
    bd.solve()
    assert bd.result.status == CST.TIMEOUT
    assert bd.result.n_iter == 1


def test_no_progress():
    bd = scripted(rows=[(0, 0, 2)] * 3, iter_limit=3)
    bd.optimality_cut.generate = lambda: []
    bd.solve()
    assert bd.result.status == CST.TIMEOUT
    assert bd.result.n_iter == 3
    assert bd.result.n_cuts == 0
