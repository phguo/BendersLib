# Testing BendersLib

## Run tests

Run commands from the repository root.

**Fast tests** check the core framework, callbacks, cuts and utilities without installing solvers or plotting libraries.

```bash
python -m pip install -e ".[test]"
python -m pytest -m fast
```

**The full suite** includes all fast tests plus plotting, solver integration and end-to-end checks of Benders methods against reference models.

```bash
python -m pip install -e ".[test,plot,all-solvers]"
python -m pytest -ra --durations=20
```

Check the `-ra` summary for skipped tests. Some solvers require licenses or external executables.

## Test suite structure

Tests are organized by component. Keep regression tests with the component they cover.

| Directory | Purpose |
| --- | --- |
| `core/` | Core framework and solver lifecycle |
| `callbacks/` | Callback registration and event handling |
| `cuts/` | Benders cuts and cut generators |
| `solvers/` | Shared solver contracts and backend-specific behavior |
| `benders/` | Correctness of individual Benders methods |
| `models/` | End-to-end comparisons of direct and decomposed solves |
| `utils/` | Numerical utilities, logging and plotting |
| `support/` | Shared test doubles, assertions and model builders |

## Reference models

P01–P08 use [LP files](models/instances/) and `AnnotatedBenders` with the methods listed below.
P09–P18 are defined in [algorithm tests](benders/) and [shared builders](support/problems.py).

| ID | Model | Problem type | Benders method |
| --- | --- | --- | --- |
| P01 | `bd_transport` | Transportation LP | `ClassicalBenders` |
| P02 | `bd_facility` | Capacitated facility location MILP | `ClassicalBenders` with and without branch-and-check |
| P03 | `bd_production` | Production planning MILP with integer capacity | `ClassicalBenders` |
| P04 | `bd_flow` | Fixed-charge network flow MILP | `ClassicalBenders` |
| P05 | `cbd_assignment` | Binary capacitated assignment | `CombinatorialBenders` |
| P06 | `cbd_batch` | Integer batch planning with binary activation | `CombinatorialBenders` |
| P07 | `bd_master_infeasible` | LP with an infeasible master | `ClassicalBenders` |
| P08 | `bd_master_unbounded` | Bounded LP with an unbounded master relaxation | `ClassicalBenders` |
| P09 | Continuous decision | Piecewise-linear recourse | `ClassicalBenders` |
| P10 | Two demand scenarios | Binary first stage with linear recourse | `LShaped` |
| P11 | Unequal scenario sizes | Linear recourse with different row counts | `LShaped` |
| P12 | Binary activation | Single- and multi-scenario integer recourse | `CombinatorialBenders`, `IntegerLShaped` |
| P13 | Single demand | Convex quadratic recourse | `GeneralizedBenders` |
| P14 | Two demand scenarios | Convex quadratic recourse | `GeneLShaped` |
| P15 | Binary selection | Logical constraints, CP or oracle subproblem | `LogicBasedBenders`, `OracleBenders` |
| P16 | Objective offsets | Linear or quadratic models with zero or negative optima | `AnnotatedBenders` (classical and combinatorial), `GeneralizedBenders` |
| P17 | Equal-cost decisions | Two-stage linear recourse with multiple optima | `LShaped` |
| P18 | Capacity limits | Linear recourse with multiple infeasible scenarios | `LShaped` |
