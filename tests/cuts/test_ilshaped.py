from unittest.mock import Mock

from benderslib import BendersParams, IntegerLShapedFCGen
from tests.support.assertions import assert_separates


def test_exclude_infeasible_integer_decision():
    master = Mock(complicating_vars=["x"])
    master.get_var_values.return_value = {"x": 0}
    cut, = IntegerLShapedFCGen(master, Mock(complicating_vars=["x"]), BendersParams()).generate()
    assert_separates(cut, {"x": 0}, [{"x": 1}])
