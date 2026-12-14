"""Select tests by cost and backend, including parameterized model cases."""
import os
import shutil
from functools import lru_cache

import pytest

pytest.register_assert_rewrite("tests.support.assertions", "tests.models.contracts", "tests.solvers.contracts")

os.environ.setdefault("MPLBACKEND", "Agg")
BACKENDS = {"gurobi", "copt", "cplex", "scip", "ortools", "cplexcp", "pyomo"}


def pytest_configure(config):
    config.addinivalue_line("markers", "bnc: branch-and-check")
    for backend in sorted(BACKENDS):
        config.addinivalue_line("markers", f"{backend}: tests using the {backend} backend")


def pytest_collection_modifyitems(items):
    for item in items:
        directory = item.path.parent.name
        if directory in {"core", "cuts", "callbacks", "utils"} and item.path.stem != "test_plot":
            item.add_marker(pytest.mark.fast)
        if directory in {"models", "solvers"}:
            backend = item.path.stem.partition("_")[2].partition("_")[0]
            if backend in BACKENDS:
                item.add_marker(getattr(pytest.mark, backend))


@lru_cache
def gurobi_license_error():
    gp = pytest.importorskip("gurobipy")
    try:
        with gp.Env(params={"OutputFlag": 0}):
            return None
    except gp.GurobiError as exc:
        if exc.errno != gp.GRB.Error.NO_LICENSE:
            raise
        return str(exc)


def pytest_runtest_setup(item):
    if item.get_closest_marker("cplexcp") and not shutil.which("cpoptimizer"):
        pytest.skip("CP Optimizer executable missing")
    if item.get_closest_marker("gurobi"):
        error = gurobi_license_error()
        if error:
            pytest.skip(error)
