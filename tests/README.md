# Testing BendersLib

Run commands from the repository root. For day-to-day development, use Python 3.12.

For integration tests, install the backend you use, or install the complete set of extras.

```bash
python -m pip install -e ".[test,plot,all-solvers]"
python -m pytest -ra --durations=20
python -m pytest --cov=benderslib --cov-branch --cov-report=html --cov-report=term-missing
```

Open `htmlcov/index.html` to inspect uncovered lines and branches. The `coverage-html` artifact is available for seven days.

Use `pytest tests/cuts`, `pytest tests/benders`, or another directory to focus on a component.
Use `pytest --collect-only -q` to inspect the selected cases.

## Where a test belongs

| Layer | Directory | Evidence of correctness |
| --- | --- | --- |
| Unit | `cuts/`, `utils/` | Hand calculations, enumeration, boundary values, saved output and plotted data |
| Framework | `core/`, `callbacks/` | Scripted master and subproblem responses, public events, state changes and exceptions |
| Adapter | `solvers/` | Common contracts and backend-specific capabilities |
| Algorithm | `benders/` | Independent optimum, feasible returned decisions, bound history and gap |
| End to end | `models/` | Native solve and decomposition of separate copies of the same model |

Each public Benders method has a standalone model, solve and result check under `benders/`.
The logic-based tests pair a Gurobi master with custom subproblems, OR-Tools or CPLEX CP.

## Mathematical checks

Start with a hand calculation, a small enumeration, or a direct solve independent of the method under test.
Use [assertions.py](support/assertions.py) to check a lower support over the domain and equality at the generating point.
A feasibility cut must exclude the rejected decision and preserve every known feasible decision.
Enumerate all assignments for small binary domains. Include breakpoints and endpoints for piecewise linear functions.

For minimization, check the lower bound against the reference optimum and recompute the objective from the returned variables.
The current candidate (`ub_list`) can get worse. The incumbent (`obj_list`) is the running minimum.
Compare alternative optima by feasibility and value. Avoid exact iteration counts, elapsed times and solver-dependent cut order.
Use [scripted solves](support/fakes.py) for deterministic event counts and failure paths.

| Case | Definition and reference | Tests |
| --- | --- | --- |
| P01–P04 | Transport 22, facility 21, production 19, flow 10 | Classical, native and annotated solves |
| P05–P06 | Assignment 12, batch 9 | Combinatorial decomposition |
| P07–P08 | Infeasible master, unbounded relaxation of an original problem with optimum 0 | Proof status and error context |
| P09 | Minimize x + 2 max(0, 3 − x) over [0, 4]. Minimum 3 at x = 3 | Classical, manual entry and normalization |
| P10–P11 | Binary x, cost 3x, demands 2 and 6, recourse d(1 − x). Compare 3 with the weighted demands | L-shaped single/multiple cuts, parallel, unequal row counts |
| P12 | Integral recourse on the same binary domain, with optional capacity or fixed cost | Integer L-shaped, combinatorial and IIS |
| P13–P14 | Square the recourse, compare opening cost 3 with weighted squared demands | Generalized and generalized L-shaped, convex supports |
| P15 | Complementary binary choices cost 5 or 3. The oracle variant requires opening and costs 3 + 2 | Logic-based, CP, function and class oracles |
| P16 | Zero objective and an optimum of 3 shifted by −4 | Zero and negative objectives, gaps, serialization |
| P17 | Weights 0.75 and 0.25 give 3 at either binary choice | Multiple optima |
| P18 | Cap each scenario at 1 so both fail at x = 0 | Feasibility cut selection and parallel evaluation |

P01–P08 live in [instances](models/instances/). [Problem builders](support/problems.py) create fresh small models for the remaining cases.
The model contracts check all original rows, bounds, integrality and objective offsets.

## Backend coverage

| Marker | Contract and specific checks |
| --- | --- |
| `gurobi` | MP, LP, IIS, decomposition, branch-and-check, node objectives, QP and QCP certificates |
| `copt` | MP, LP, IIS, decomposition, branch-and-check, ranges and nonlinear certificates |
| `cplex` | MP, LP, IIS, decomposition, branch-and-check, LP, MILP and interval rows |
| `scip` | MP, LP, IIS, decomposition, branch-and-check, native bounds and invalid duals |
| `pyomo` | Available solver plugins, active objectives, variable domains, dual restrictions, MIS and model dispatch |
| `ortools`, `cplexcp` | CP satisfaction, optimization, conflict extraction, fixing and unsupported MP operations |

CP Optimizer needs the `cpoptimizer` executable on PATH. Pyomo tests check individual solver availability.
A solver package may require a license even for small models. The full CI job verifies all seven Python packages.
Inspect `-ra` for unavailable dependencies and version-specific skips.

## Maintaining the suite

- Add a minimal regression test alongside the affected component when fixing a bug. Verify it fails before the fix and passes afterwards.
- Add new adapters by selecting the relevant groups in [solver contracts](solvers/contracts.py). Provide fresh model fixtures and explicit backend checks. Test documented unsupported operations with the expected exception.
- Add a small independent reference problem for every new method. For a new cut, check validity, tightness where applicable, variable order and generator behavior.
- Check the existing function, class and instance forms and the 16 callback events.
- Keep package tests relocatable. Release jobs copy the tests and pytest configuration to a directory outside the checkout and import the installed wheel there.

Pull requests, pushes to develop and main, manual runs and release checks run the full macOS suite on Python 3.10–3.14.
Only Python 3.12 uploads coverage. Track branch coverage, unexpected skips and slow cases alongside line coverage.
Long-term line coverage targets are 95% for core, callbacks, cuts and solver interfaces, 90% for algorithms and the project overall, and 85% for each adapter and utilities. Codecov checks for regressions while these targets remain advisory.
