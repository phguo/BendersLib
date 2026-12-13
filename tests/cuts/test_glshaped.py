from benderslib import GeneLShapedOC
from tests.support.assertions import assert_support


def test_weighted_tangent():
    cut = GeneLShapedOC(["x"], [.25, .75], {"x": 0}, [{"x": [1]}, {"x": [1]}],
                        [1, 4], [[2], [4]])
    assert_support(cut, [{"x": x} for x in range(3)],
                   lambda p: .25*max(0, 1-p["x"])**2 + .75*(2-p["x"])**2, {"x": 0})
