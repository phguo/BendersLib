import pytest

from benderslib import GeneLShaped
from tests.support.assertions import assert_scenarios
from tests.support.problems import scenarios

pytestmark = pytest.mark.gurobi


@pytest.mark.parametrize("multi", [False, True])
@pytest.mark.parametrize("heterogeneous", [False, True])
def test_convex_scenarios(make, multi, heterogeneous):
    result = scenarios(make, GeneLShaped, quadratic=True, heterogeneous=heterogeneous,
                       multi_opti_cut=multi)
    assert_scenarios(result, (.25, .75), power=2)
