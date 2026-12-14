# coding:utf-8
# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2021-2026 Peng-Hui Guo <m@guo.ph>

from threading import Event
from unittest.mock import Mock, patch

import pytest

from benderslib import BendersParams, CST, SubProblems
from benderslib.errors import UnexpectedSubStatusError, BendersSubError, EmptySubProblemsError, InvalidWeightError, MismatchedProbabilityError


def scenarios():
    return [Mock(get_obj=Mock(return_value=cost)) for cost in (3.0, 7.0)]


@pytest.mark.parametrize("prob, expected", [
    (None, 5.0), ([2, 1], 13.0), ([0, 1], 7.0), ([0, 0], 0.0),
])
def test_weighted_objective(prob, expected):
    subs = SubProblems(iter(scenarios()), prob=prob)
    assert subs.get_obj() == pytest.approx(expected)
    assert subs.prob == ([0.5, 0.5] if prob is None else prob)


@pytest.mark.parametrize("prob", [[], [1], [1, 1, 1]])
def test_mismatched_weights(prob):
    subs = scenarios()
    with pytest.raises(MismatchedProbabilityError, match="Length of <prob>"):
        SubProblems(subs, prob=prob)
    for sub in subs:
        sub.solve.assert_not_called()
        sub.get_obj.assert_not_called()


@pytest.mark.parametrize("multi_opti_cut", [False, True])
@pytest.mark.parametrize("weight", [-1, float("nan"), float("inf"), float("-inf")])
def test_invalid_weights(weight, multi_opti_cut):
    params = BendersParams(multi_opti_cut=multi_opti_cut)
    with pytest.raises(InvalidWeightError):
        SubProblems(scenarios(), prob=[weight, 1], params=params)


def test_weights_are_copied():
    prob = [2, 1]
    subs = SubProblems(scenarios(), prob=prob)
    prob.clear()
    assert subs.prob == [2, 1]
    assert subs.get_obj() == pytest.approx(13.0)


@pytest.mark.parametrize("prob", [None, []])
def test_empty_scenarios_rejected(prob):
    with pytest.raises(EmptySubProblemsError) as exc_info:
        SubProblems(iter([]), prob=prob)
    assert isinstance(exc_info.value, BendersSubError)
    assert exc_info.value.code == 4002


def test_exception_after_first_infeasible_is_propagated():
    started = Event()
    first = Mock()
    second = Mock()

    def infeasible():
        assert started.wait(5)
        first.status = CST.INFEASIBLE

    def failing():
        started.set()
        raise RuntimeError("second subproblem failed")

    first.solve.side_effect = infeasible
    second.solve.side_effect = failing
    subs = SubProblems([first, second], params=BendersParams(parallel_threads=2))
    with patch('benderslib.core.as_completed', side_effect=lambda futures: iter(futures)):
        with pytest.raises(RuntimeError, match="second subproblem failed"):
            subs.prl_solve()


def test_parallel_success():
    subs = SubProblems(
        [Mock(status=CST.OPTIMAL), Mock(status=CST.OPTIMAL)],
        params=BendersParams(parallel_threads=2),
    )
    subs.prl_solve()
    assert subs.status == CST.OPTIMAL


@pytest.mark.parametrize("threads", [-1, 1, 2])
@pytest.mark.parametrize("status", [CST.OPTIMAL, CST.INFEASIBLE, CST.UNKNOWN])
def test_parallel_aggregation(threads, status):
    subs = SubProblems([Mock(status=CST.OPTIMAL), Mock(status=status)],
                       params=BendersParams(parallel_sub=True, parallel_threads=threads))
    if status == CST.UNKNOWN:
        with pytest.raises(UnexpectedSubStatusError):
            subs.solve()
    else:
        subs.solve()
    assert subs.status == status


@pytest.mark.parametrize("threads", [0, -2, 1.5])
def test_invalid_threads(threads):
    with pytest.raises(AssertionError):
        SubProblems([Mock()], params=BendersParams(parallel_threads=threads)).prl_solve()
