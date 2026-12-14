import pytest

from benderslib import IntegerLShaped
from tests.support.assertions import assert_scenarios
from tests.support.problems import scenarios

pytestmark = pytest.mark.gurobi


@pytest.mark.parametrize("multi", [False, True])
@pytest.mark.parametrize("weights", [(.25, .75), (1, 0)])
@pytest.mark.parametrize("iis", [True, False])
def test_integer(make, multi, weights, iis):
    result = scenarios(make, IntegerLShaped, integer=True, weights=weights,
                       multi_opti_cut=multi, use_iis_cut=iis)
    assert_scenarios(result, weights)
    for values in result.solution.values():
        assert values["y"] == pytest.approx(round(values["y"]))
