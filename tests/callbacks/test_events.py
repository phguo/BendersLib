from tests.support.fakes import scripted
from .conftest import EVENTS


def test_order_and_absent_feasibility_events():
    bd = scripted()
    seen = []
    for event in EVENTS:
        def record(context, name=event):
            seen.append(name)
        record.__name__ = event
        bd.register(record)
    bd.solve()
    assert seen == [*EVENTS[:12], "on_iteration_end", *EVENTS[3:10], "on_benders_end"]
