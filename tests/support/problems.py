"""Tiny recourse problems. Every model is owned by the per-test ExitStack."""
from benderslib import BendersParams
from benderslib.solvers import Gurobi


def params(**options):
    return BendersParams(log_to_console=False, iter_limit=30, time_limit=15,
                         tol_abs=1e-7, tol_rel=1e-8, **options)


def master(make, cost=3, continuous=False):
    model = make()
    x = model.addVar(name="x", ub=4 if continuous else 1, vtype="C" if continuous else "B")
    model.setObjective(cost*x)
    model.update()
    return model


def recourse(make, demand, *, integer=False, quadratic=False, offset=0, extra=False,
             capacity=None, slope=None, price=1):
    # Q(x) = price * max(0, demand - slope*x) ** power + offset.
    model = make()
    x = model.addVar(name="x")
    y = model.addVar(name="y", vtype="I" if integer else "C")
    model.addConstr(y + (demand if slope is None else slope)*x >= demand, name="balance")
    if extra:
        model.addConstr(y <= demand + 2, name="redundant")
    if capacity is not None:
        model.addConstr(y <= capacity, name="capacity")
    model.setObjective(price * (y*y if quadratic else y) + offset)
    model.update()
    return model


def scenarios(make, method, *, weights=(.25, .75), integer=False, quadratic=False,
              heterogeneous=False, limited=False, **options):
    # P10-P12, P14, P18. At x=0 the cost is the weighted recourse, at x=1 it is 3.
    models = [recourse(make, d, integer=integer, quadratic=quadratic,
                       extra=heterogeneous and d == 6, capacity=1 if limited else None)
              for d in (2, 6)]
    bd = method.from_models(master(make), Gurobi, models, Gurobi, ["x"],
                            prob=list(weights), params=params(**options))
    bd.solve()
    return bd.result
