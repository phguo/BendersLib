from unittest.mock import Mock
import pytest
pyo = pytest.importorskip('pyomo.environ')
from benderslib import BendersSolver, SubProblem, SubProblems

@pytest.mark.parametrize('collection', [False, True, 'generator'])
def test_dispatch(collection):
    model = pyo.ConcreteModel()
    model.x = pyo.Var(bounds=(0,1))
    model.obj = pyo.Objective(expr=model.x)
    factory = Mock(side_effect=lambda m: Mock(model=m))
    models = [model] if collection else model
    if collection == 'generator':
        models = iter(models)
    result = BendersSolver.from_models(object(), Mock(return_value=Mock()), models, factory, ['x'], optimality_cut=lambda m,s: [])
    assert isinstance(result.sub_problem, SubProblems if collection else SubProblem)
    factory.assert_called_once_with(model)
