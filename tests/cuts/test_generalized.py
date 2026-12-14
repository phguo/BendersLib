from benderslib import GeneralizedOC
from tests.support.assertions import assert_support


def test_convex_tangent():
    cut = GeneralizedOC(["x"], {"x": 1}, {"x": [1]}, 4, [4])
    assert_support(cut, [{"x": x} for x in range(5)],
                   lambda p: max(0, 3-p["x"])**2, {"x": 1})
