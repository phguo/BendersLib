import pytest

from benderslib import BendersParams, CST, FeasibilityCut


@pytest.mark.parametrize("sense", [CST.LE, CST.GE, CST.EQ])
def test_permutation(sense):
    a = FeasibilityCut(["x", "y"], [1, 2], 3, sense)
    b = FeasibilityCut(["y", "x"], [2, 1], 3, sense)
    assert a == b
    assert len({a, b}) == 1
    assert a != FeasibilityCut(["y", "x"], [1, 2], 3, sense)


@pytest.mark.parametrize("factor", [.5, 1, 1.1])
def test_cut_tolerance(factor):
    a = FeasibilityCut(["x"], [1], 0, CST.LE)
    b = FeasibilityCut(["x"], [1], factor * BendersParams.tol_cut_diff, CST.LE)
    assert (a == b) == (factor <= 1)


def test_invalid_sense():
    with pytest.raises(AssertionError):
        FeasibilityCut(["x"], [1], 0, "!=")
