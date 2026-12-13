import pytest

from benderslib import CST, FeasibilityCut
from benderslib.utils import normalize_cut


@pytest.mark.parametrize("sense", [CST.LE, CST.GE, CST.EQ])
@pytest.mark.parametrize("scale", [0, 1e-12, 1, 1e12])
def test_normalization(sense, scale):
    cut = FeasibilityCut(["x", "y"], [3*scale, -4*scale], 10*scale, sense)
    result = normalize_cut(cut, max_norm=5)
    assert result.sense == sense
    assert result.coefs == pytest.approx([3*min(scale, 1), -4*min(scale, 1)], abs=1e-16)
    assert result.rhs == pytest.approx(10*min(scale, 1), abs=1e-16)
