from itertools import product
from unittest.mock import Mock

import pytest

from benderslib import BendersParams, CombinatorialFCGen, CombinatorialOC, NoGoodFC
from tests.support.assertions import assert_separates, assert_support

POINTS = [dict(x=x, y=y) for x, y in product(range(2), repeat=2)]


@pytest.mark.parametrize("anchor", POINTS)
def test_no_good(anchor):
    assert_separates(NoGoodFC(anchor), anchor, [p for p in POINTS if p != anchor])


@pytest.mark.parametrize("anchor", POINTS)
@pytest.mark.parametrize("lower", [-2, 0, 3, 5])
def test_big_m(anchor, lower):
    cut = CombinatorialOC(anchor, 5, big_m=5-lower)
    assert_support(cut, POINTS, lambda p: 5 if p == anchor else lower, anchor)


@pytest.mark.parametrize("iis", [False, True])
def test_conflict_explanation(iis):
    master = Mock(complicating_vars=["x", "y"])
    master.get_var_values.side_effect = lambda names: dict.fromkeys(names, 0)
    sub = Mock(complicating_vars=["x", "y"])
    sub.compute_iis.return_value = {"x", "aux"}
    cut, = CombinatorialFCGen(master, sub, BendersParams(use_iis_cut=iis)).generate()
    assert set(cut.vars) == ({"x"} if iis else {"x", "y"})
    assert_separates(cut, POINTS[0], [p for p in POINTS if p["x"]])
