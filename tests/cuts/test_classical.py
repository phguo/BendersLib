from unittest.mock import Mock

import pytest

from benderslib import (BendersParams, ClassicalOCGen, ClassicalFCGen,
                        GeneralizedFCGen)
from tests.support.assertions import assert_separates, assert_support


def test_piecewise_recourse():
    sub = Mock(complicating_vars=["x"])
    sub.get_var_coefs.return_value = {"x": [1, 0]}
    sub.get_rhs.return_value = [3, 0]
    sub.get_dual_values.return_value = [2, 0]
    cut, = ClassicalOCGen(Mock(complicating_vars=["x"]), sub, BendersParams()).generate()
    assert_support(cut, [{"x": x} for x in range(5)],
                   lambda p: 2 * max(0, 3 - p["x"]), {"x": 0})


@pytest.mark.parametrize("generator", [ClassicalFCGen, GeneralizedFCGen])
def test_certificate(generator):
    sub = Mock(complicating_vars=["x"])
    sub.get_var_coefs.return_value = {"x": [1]}
    sub.get_rhs.return_value = [1]
    sub.get_extreme_ray.return_value = [-1]
    cut, = generator(Mock(complicating_vars=["x"]), sub, BendersParams()).generate()
    assert_separates(cut, {"x": 0}, [{"x": 1}, {"x": 2}])
