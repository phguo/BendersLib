# coding:utf-8
# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2021-2026 Peng-Hui Guo <m@guo.ph>

from threading import Event
from unittest.mock import Mock, patch

import pytest

from benderslib import BendersParams, BendersSolver, CST, SubProblem, SubProblems
from benderslib.errors import BendersSubError, EmptySubProblemsError, InvalidWeightError, MismatchedProbabilityError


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


@pytest.mark.parametrize("collection", [None, list, tuple, iter],
                         ids=["single", "list", "tuple", "generator"])
def test_subproblem_model_dispatch(collection):
    pyo = pytest.importorskip("pyomo.environ")
    model = pyo.ConcreteModel()
    model.x = pyo.Var(bounds=(0, 1))
    model.obj = pyo.Objective(expr=model.x)
    models = [model] if collection is None else [model, model.clone()]
    supplied = model if collection is None else collection(models)
    factory = Mock(side_effect=lambda native: Mock(model=native))

    solver = BendersSolver.from_models(
        object(), Mock(return_value=Mock()), supplied, factory, ["x"],
        optimality_cut=lambda master, sub: [],
    )

    if collection is None:
        assert isinstance(solver.sub_problem, SubProblem)
        assert solver.sub_problem.model is model
    else:
        assert isinstance(solver.sub_problem, SubProblems)
        assert len(solver.sub_problem) == 2
        assert solver.sub_problem.prob == [0.5, 0.5]
        assert all(sub.model is native for sub, native in zip(solver.sub_problem, models))
    assert factory.call_count == len(models)
    assert all(call.args[0] is native for call, native in zip(factory.call_args_list, models))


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
