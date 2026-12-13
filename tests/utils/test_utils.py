import sys

import pytest

from benderslib import BendersResult
from benderslib.utils import draw_curve, is_all_binary, is_all_integer


@pytest.mark.parametrize("values,integer,binary", [
    ([], True, True), ([0, 1], True, True), ([-2, 3], True, False),
    ([.125, .875], True, True), ([.126], False, False),
])
def test_domains(values, integer, binary):
    assert is_all_integer(values, .125) == integer
    assert is_all_binary(values, .125) == binary


def test_missing_plot_dependency(monkeypatch):
    monkeypatch.setitem(sys.modules, "matplotlib.pyplot", None)
    with pytest.raises(ImportError, match="matplotlib"):
        draw_curve(BendersResult())
