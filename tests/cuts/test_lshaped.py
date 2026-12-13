from unittest.mock import Mock

import pytest

from benderslib import (BendersParams, CST, LShapedOC, LShapedOCGen, LShapedFCGen,
                        GeneLShapedOCGen, IntegerLShapedOCGen, SubProblems)
from tests.support.assertions import assert_separates, assert_support


@pytest.mark.parametrize("weights", [[.5, .5], [.25, .75], [0, 1], [2, 1]])
def test_aggregation(weights):
    cut = LShapedOC(["x"], weights, [[1], [1]], [[2], [6]], [{"x": [2]}, {"x": [6]}])
    assert_support(cut, [{"x": 0}, {"x": 1}],
                   lambda p: (2*weights[0] + 6*weights[1]) * (1-p["x"]), {"x": 0})


def scenarios():
    subs = SubProblems([Mock(), Mock()])
    subs.complicating_vars = ["x"]
    for sub in subs:
        sub.get_rhs.return_value = [1]
        sub.get_var_coefs.return_value = {"x": [1]}
        sub.get_dual_values.return_value = [1]
        sub.get_extreme_ray.return_value = [-1]
        sub.get_obj.return_value = 1
        sub.status = CST.INFEASIBLE
    return subs


@pytest.mark.parametrize("multiple", [True, False])
def test_infeasible_scenarios(multiple):
    params = BendersParams(multi_feas_cut=multiple)
    cuts = LShapedFCGen(Mock(complicating_vars=["x"]), scenarios(), params).generate()
    assert len(cuts) == (2 if multiple else 1)
    for cut in cuts:
        assert_separates(cut, {"x": 0}, [{"x": 1}])


@pytest.mark.parametrize("generator", [LShapedOCGen, IntegerLShapedOCGen, GeneLShapedOCGen])
@pytest.mark.parametrize("gap", [.125, .25, .5])
def test_only_violated_estimators(generator, gap):
    master = Mock(complicating_vars=["x"], estimators=["a", "b"])
    master.get_estimator_values.return_value = {"a": 0, "b": 1-gap}
    master.get_var_values.return_value = {"x": 0}
    params = BendersParams(multi_opti_cut=True, tol_obj_diff=.25)
    subs = scenarios()
    for sub in subs:
        sub.status = CST.OPTIMAL
    cuts = generator(master, subs, params).generate()
    assert [set(c.vars) - {"x"} for c in cuts] == ([{"a"}, {"b"}] if gap > .25 else [{"a"}])
