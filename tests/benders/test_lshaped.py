import pytest

from benderslib import LShaped
from tests.support.assertions import assert_optimum, assert_scenarios
from tests.support.problems import scenarios

pytestmark = pytest.mark.gurobi


@pytest.mark.parametrize("multi", [False, True])
@pytest.mark.parametrize("parallel", [False, True])
@pytest.mark.parametrize("weights", [(.25, .75), (1, 0), (2, 1), (.75, .25)])
def test_linear(make, multi, parallel, weights):
    # P17: weights (.75,.25) give two different optimal decisions.
    result = scenarios(make, LShaped, weights=weights, multi_opti_cut=multi,
                       parallel_sub=parallel, parallel_threads=2)
    assert_scenarios(result, weights)


def test_heterogeneous_multi_cut(make):
    result = scenarios(make, LShaped, heterogeneous=True, multi_opti_cut=True)
    assert_scenarios(result, (.25, .75))


@pytest.mark.parametrize("multi", [False, True])
@pytest.mark.parametrize("parallel", [False, True])
def test_two_infeasible_scenarios(make, multi, parallel):
    result = scenarios(make, LShaped, limited=True, multi_feas_cut=multi, parallel_sub=parallel)
    assert_optimum(result, 3)
    assert result.n_feas_cuts >= 1
