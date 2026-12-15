# Contributing

> [!IMPORTANT]
>
> If you have a new feature in mind or have found a bug, please [open an issue](https://github.com/phguo/BendersLib/issues) to discuss it before you start working on it.
>
> This helps ensure that your contribution aligns with the project's goals and avoids duplicate work.

## Development Workflow

This project uses the [Gitflow workflow](https://nvie.com/posts/a-successful-git-branching-model/) for development. If you'd like to contribute, please follow these steps.

The primary branches are as follows.

- `main`: Contains the latest stable release. Direct commits to this branch are not allowed.

- `develop`: The active development branch and the base for most contribution branches.

1. **Fork the Repository**

   Start by forking the [BendersLib repository on GitHub](https://github.com/phguo/BendersLib) to your personal account.

2. **Clone Your Fork**

   Clone your forked repository to your local machine, replacing `YOUR-USERNAME` with your GitHub username.

   ```bash
   git clone https://github.com/YOUR-USERNAME/BendersLib.git
   cd BendersLib
   git remote add upstream https://github.com/phguo/BendersLib.git
   ```

   `origin` points to your fork, and `upstream` points to the official repository.

3. **Create a Branch**

   For most contributions, branch from `develop` and follow the [branch naming convention](#branch-names). This example uses `feat/` for a new feature. Use `fix/` for a bug fix.

   ```bash
   git fetch upstream
   git checkout develop
   git merge --ff-only upstream/develop
   git checkout -b feat/add-solver-interface
   ```

   If the fast-forward merge fails because your local `develop` has diverged, resolve the divergence before creating your branch.

4. **Make and Commit Changes**

   Set up your [development environment](#development-environment), make your changes, and run the relevant [tests](#running-tests). If documentation is affected, [build it locally](#building-documentation). Follow the [commit message convention](#commit-messages) when committing your changes, staging both modified and new files that belong to the change.

   ```bash
   git add <files>
   git commit -m "feat: add a solver interface"
   ```

5. **Push to Your Fork**

   Push your changes to your forked repository on GitHub.

   ```bash
   git push origin feat/add-solver-interface
   ```

6. **Submit a Pull Request**

   Open a pull request from your fork's branch to `develop` in the upstream BendersLib repository. Use a [Conventional Commit title](#commit-messages) and explain what changed and why in the pull request description. Review the [CI results](#continuous-integration) and address failures related to your changes.

## Development Environment

BendersLib supports Python 3.10 and later. Use Python 3.12 for the development setup below, which includes all solver packages, plotting, testing, documentation, build, and publishing tools. Run the command from the repository root in a virtual environment.

```bash
python -m pip install -e ".[dev]"
```

Commercial solvers may require a separate runtime and license.

## Running Tests

Run the test suite from the repository root.

```bash
pytest
```

Add regression tests for bug fixes and cover new behavior and edge cases. Solver tests need the corresponding dependencies and any required licenses. To install the same extras as the coverage workflow, use `python -m pip install -e ".[test,plot,all-solvers]"`.

## Building Documentation

Build the documentation from the repository root.

```bash
make -C docs html
```

Update related documentation and examples when changing public APIs, parameters, or behavior.

## Continuous Integration

The tracked GitHub Actions workflows cover contribution checks and package releases:

| Workflow | Trigger | What it does |
| --- | --- | --- |
| [codecov.yml](.github/workflows/codecov.yml) | Push to `develop` or `main`, pull request, or manual dispatch | Runs the test suite on macOS with Python 3.10–3.14 after installing the test, plotting, and solver extras. Uploads coverage from Python 3.12 to Codecov. |
| [docs.yml](.github/workflows/docs.yml) | Push, pull request, or manual dispatch | Builds the Sphinx documentation on Ubuntu with Python 3.12, treating warnings as errors. Hosted documentation is published by Read the Docs. |
| [pypi_test.yml](.github/workflows/pypi_test.yml) | Push to `release/**` or manual dispatch | Creates a temporary development version in the CI working copy, builds and checks distributions, publishes them to TestPyPI, then downloads the exact wheel and tests it on macOS with Python 3.10–3.14 outside the source checkout. |
| [pypi.yml](.github/workflows/pypi.yml) | Publication of a GitHub Release | Builds distributions, tests the wheel outside the source checkout on macOS with Python 3.10–3.14, and publishes the same artifacts to PyPI only after all release tests pass. |

`codecov.yml` and `docs.yml` provide the routine pull request checks. The `pypi_test.yml` and `pypi.yml` workflows handle release validation and publishing separately.

## Git Conventions

### Branch Names

Follow [Conventional Branch](https://conventionalbranch.org/) using `<type>/<description>`.

| Prefix | Purpose | Example |
| --- | --- | --- |
| `feat/` | New features | `feat/add-solver-interface` |
| `fix/` | Bug fixes | `fix/handle-empty-cuts` |
| `docs/` | Documentation | `docs/update-contributing-guide` |
| `chore/` | Maintenance | `chore/update-dependencies` |
| `release/` | Release preparation | `release/v0.7.0` |
| `hotfix/` | Urgent fixes to a stable release | `hotfix/fix-release-metadata` |

Use concise, lowercase descriptions with hyphens between words. Dots are allowed for versions. Do not use spaces, underscores, or AI agent prefixes such as `codex/` or `ai/`. The permanent branches `main` and `develop` keep their existing names. Branches with the `feat/`, `fix/`, `docs/`, `chore/`, and `release/` prefixes start from the latest `develop`. Branches with the `hotfix/` prefix start from `main` and must be merged back into both `main` and `develop`.

### Commit Messages

Follow the [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) format.

```text
<type>[optional scope][!]: <description>
```

Use `feat` for new features and `fix` for bug fixes. Other common types are `docs`, `refactor`, `perf`, `test`, `build`, `ci`, `style`, and `chore`. An optional scope identifies the affected component, such as `solvers` or `cuts`. Write a short English description in the imperative, such as "add" or "fix", without a final period. Keep each commit focused on one logical change. Use a commit body when the reason needs explanation.

```text
feat(solvers): add a new solver interface
fix(cuts): handle an empty cut list
docs: update the contributing guide
```

Mark breaking changes with `!` before the colon or a `BREAKING CHANGE:` footer. Explain the impact and required migration in the commit body or footer.

## Guidelines

### Contributing a Solver Interface

To add a new solver interface to BendersLib, you need to create a new class that inherits from the [SolverBase](https://benders.dev/api/solvers.html#benderslib.SolverBase) abstract base class. This new class will serve as a wrapper for the specific solver's Python API, translating BendersLib's calls into the solver's specific methods and data structures. The existing solver interfaces (e.g., [Gurobi](https://benders.dev/api/solvers.html#benderslib.solvers.Gurobi)) can serve as references for how to implement your own. The [SolverBase](https://benders.dev/api/solvers.html#benderslib.SolverBase) class is located in [benderslib/solvers/_base.py](benderslib/solvers/_base.py). Your new solver interface should be a new file in the `benderslib/solvers/` directory, for example `benderslib/solvers/_new_solver.py`.

### Contributing a Benders Method Implementation

Contributing a Benders method implementation to BendersLib involves creating a new class that inherits from the [BendersSolver](https://benders.dev/api/core.html#benderslib.BendersSolver) base class. This approach allows you to define a new Benders decomposition variant by specifying the types of cuts it uses. The [BendersSolver](https://benders.dev/api/core.html#benderslib.BendersSolver) class is located in [benderslib/core.py](benderslib/core.py). Your new Benders method should be a new class in a relevant file, for example, in `benderslib/benders/new_method.py`.

The core of a Benders method is the logic for generating optimality and feasibility cuts. If your method uses novel cut formulations, you will need to implement new cut generators (and possibly cut types). Cut generators are classes that inherit from [CutGenerator](https://benders.dev/api/core.html#benderslib.CutGenerator) and implement the [CutGenerator.generate](https://benders.dev/api/core.html#benderslib.CutGenerator.generate) method. The existing cut generators (e.g., ones in [benderslib/cuts/generators.py](benderslib/cuts/generators.py)) can serve as references for how to implement your own.

If necessary, you may also define new cut types by creating classes that inherit from [Cut](https://benders.dev/api/core.html#benderslib.Cut), or inherit from [OptimalityCut](https://benders.dev/api/core.html#benderslib.OptimalityCut) or [FeasibilityCut](https://benders.dev/api/core.html#benderslib.FeasibilityCut) for more specific cut types. The existing cut types (e.g., ones in [benderslib/cuts/cuts.py](benderslib/cuts/cuts.py)) can serve as references.
