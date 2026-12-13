from contextlib import ExitStack

import pytest


@pytest.fixture
def make():
    gp = pytest.importorskip("gurobipy")
    with ExitStack() as stack:
        def create():
            # Parallel scenarios cannot share a Gurobi environment.
            env = stack.enter_context(gp.Env(params={"OutputFlag": 0, "Threads": 1}))
            return stack.enter_context(gp.Model(env=env))
        yield create
