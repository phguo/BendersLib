import pytest

from benderslib import BendersResult
from benderslib.utils import draw_curve


@pytest.mark.parametrize("lb,obj,gap", [
    ([], [], []), ([1], [2], [.5]), ([-3], [-2], [.5]),
])
def test_convergence(monkeypatch, lb, obj, gap):
    plt = pytest.importorskip("matplotlib.pyplot")
    seen = []

    def show():
        main, secondary = plt.gcf().axes
        assert list(main.lines[0].get_ydata()) == lb
        seen.append(list(secondary.lines[0].get_ydata()))

    monkeypatch.setattr(plt, "show", show)
    with plt.rc_context():
        draw_curve(BendersResult(lb_list=lb, obj_list=obj, ub_list=obj))
    assert seen == [gap]
