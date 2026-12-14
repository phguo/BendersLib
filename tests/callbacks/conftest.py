import pytest

from benderslib import CST
from tests.support.fakes import scripted

EVENTS = (
    "on_master_build", "on_sub_build", "on_benders_start", "on_iteration_start",
    "on_before_master_solve", "on_after_master_solve", "on_before_sub_solve",
    "on_after_sub_solve", "on_new_lower_bound", "on_new_upper_bound",
    "on_opti_cut_generated", "on_opti_cut_added", "on_feas_cut_generated",
    "on_feas_cut_added", "on_iteration_end", "on_benders_end",
)


@pytest.fixture(params=EVENTS)
def event(request):
    return request.param


@pytest.fixture
def bd(event):
    if "feas_cut" in event:
        return scripted(sub_status=CST.INFEASIBLE, iter_limit=2)
    return scripted()
