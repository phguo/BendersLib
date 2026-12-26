Release Notes
===================================

.. note::

    This project uses `Semantic Versioning <https://semver.org/>`_ for version numbering:

    - The version number is in the format of ``MAJOR.MINOR.PATCH``. An increment in the ``MAJOR``
      version indicates incompatible API changes, an increment in the ``MINOR`` version indicates
      added functionality in a backward-compatible manner, and an increment in the ``PATCH`` version
      indicates backward-compatible bug fixes.
    - **Major version zero (0.y.z) is for beta releases. Anything may change at any time.
      The public API should not be considered stable till version 1.y.z.**

v0.6.3 (Beta) - Forthcoming
------------------------------------

**Added**

-   [chore] Add BendersBench as a Git submodule
    (`#118 <https://github.com/phguo/BendersLib/pull/118>`_).
-   [docs] Add a CodSpeed benchmarks link
    (`#115 <https://github.com/phguo/BendersLib/pull/115>`_).
-   [ci] Add CodSpeed benchmarks using BendersBench
    (`#112 <https://github.com/phguo/BendersLib/pull/112>`_,
    `#113 <https://github.com/phguo/BendersLib/pull/113>`_).
-   [ci] Enable weekly Dependabot version updates for GitHub Actions
    (`#103 <https://github.com/phguo/BendersLib/pull/103>`_).

**Changed**

-   [docs] Update logos and unify dark mode styling
    (`#120 <https://github.com/phguo/BendersLib/pull/120>`_,
    `#121 <https://github.com/phguo/BendersLib/pull/121>`_).
-   [ci] Temporarily disable CodSpeed benchmarks on push
    (`#117 <https://github.com/phguo/BendersLib/pull/117>`_).
-   [ci] Update the BendersBench revision used by CodSpeed
    (`#116 <https://github.com/phguo/BendersLib/pull/116>`_).
-   [ci] Remove path filters from the documentation and test workflows
    (`#114 <https://github.com/phguo/BendersLib/pull/114>`_).
-   [docs] Update the Benders customization template
    (`#110 <https://github.com/phguo/BendersLib/pull/110>`_).
-   [docs] Refresh the documentation theme
    (`#108 <https://github.com/phguo/BendersLib/pull/108>`_,
    `#109 <https://github.com/phguo/BendersLib/pull/109>`_,
    `#111 <https://github.com/phguo/BendersLib/pull/111>`_).

**Fixed**

-   Fix invalid SCIP extreme rays caused by variable upper bounds
    (`#124 <https://github.com/phguo/BendersLib/pull/124>`_).
-   Fix dual values for positive lower bounds in SCIP 10.1
    (`#123 <https://github.com/phguo/BendersLib/pull/123>`_).
-   [docs] Fix Benders cut links in solver docstrings
    (`#122 <https://github.com/phguo/BendersLib/pull/122>`_).

v0.6.2 (Beta) - 2026-12-16
------------------------------------

**Highlights**

-   This release focuses on bug fixes and reliability improvements.
    It also refactors the test suite, streamlines CI workflows, and
    improves documentation and contribution guidelines.

**Added**

-   [chore] Add a Highlights section to the pull request template
    (`#91 <https://github.com/phguo/BendersLib/pull/91>`_).
-   [chore] Add Proposed implementation to issue templates
    (`#83 <https://github.com/phguo/BendersLib/pull/83>`_).
-   [chore] Add GitHub issue templates
    (`#71 <https://github.com/phguo/BendersLib/pull/71>`_).
-   [chore] Add a GitHub pull request template
    (`#65 <https://github.com/phguo/BendersLib/pull/65>`_).
-   [docs] Add GitHub-only notices linking to rendered example galleries
    (`#58 <https://github.com/phguo/BendersLib/pull/58>`_).

**Changed**

-   [ci] Isolate COPT tests and restore Linux CI
    (`#100 <https://github.com/phguo/BendersLib/pull/100>`_,
    `#101 <https://github.com/phguo/BendersLib/pull/101>`_).
-   [chore] Simplify packaging and test configuration
    (`#96 <https://github.com/phguo/BendersLib/pull/96>`_).
-   [test] Re-enable CPLEX tests on Python 3.13
    (`#95 <https://github.com/phguo/BendersLib/pull/95>`_).
-   [ci] Align documentation build triggers with Codecov
    (`#94 <https://github.com/phguo/BendersLib/pull/94>`_).
-   [test] Refactor the test suite and improve CI coverage
    (`#93 <https://github.com/phguo/BendersLib/pull/93>`_).
-   [docs] Use keyword arguments in from_models() examples
    (`#90 <https://github.com/phguo/BendersLib/pull/90>`_).
-   [docs] Clarify cut generator precedence in the annotated Benders method
    (`#79 <https://github.com/phguo/BendersLib/pull/79>`_).
-   [docs] Link SCIP dual-value limitations to tracking issue
    (`#74 <https://github.com/phguo/BendersLib/pull/74>`_).
-   [docs] Fix contributing guide conventions
    (`#72 <https://github.com/phguo/BendersLib/pull/72>`_).
-   [ci] Streamline test coverage workflow
    (`#69 <https://github.com/phguo/BendersLib/pull/69>`_).
-   [ci] Cancel outdated PR checks
    (`#68 <https://github.com/phguo/BendersLib/pull/68>`_).
-   [docs] Move and expand the contributing guide in CONTRIBUTING.md
    (`#60 <https://github.com/phguo/BendersLib/pull/60>`_).
-   [docs] Link example source buttons to local Python scripts
    (`#59 <https://github.com/phguo/BendersLib/pull/59>`_).
-   [docs] Link Oracle Mode in the v0.6.0 release introduction
    (`#57 <https://github.com/phguo/BendersLib/pull/57>`_).

**Fixed**

-   Fix validation of negative and non-finite scenario weights
    (`#81 <https://github.com/phguo/BendersLib/pull/81>`_).
-   Fix missing constant and quadratic terms in Gurobi node objectives
    (`#77 <https://github.com/phguo/BendersLib/pull/77>`_).
-   [docs] Fix placeholder solver descriptions in API documentation
    (`#76 <https://github.com/phguo/BendersLib/pull/76>`_).
-   Fix GitHub API rate limits in documentation builds
    (`#67 <https://github.com/phguo/BendersLib/pull/67>`_).
-   Fix variable queries with empty selections
    (`#66 <https://github.com/phguo/BendersLib/pull/66>`_).
-   Fix Gurobi infeasible-QP ray extraction
    (`#64 <https://github.com/phguo/BendersLib/pull/64>`_).
-   Fix single-subproblem estimators in multi-cut mode
    (`#63 <https://github.com/phguo/BendersLib/pull/63>`_).
-   Fix COPT dependency being skipped on Python 3.15+
    (`#62 <https://github.com/phguo/BendersLib/pull/62>`_).

v0.6.1 (Beta) - 2026-12-09
------------------------------------

**Highlights**

-   This release focuses on bug fixes and reliability improvements.
    Non-finite values in JSON results are now exported as ``null``
    instead of ``NaN``, ``Infinity``, or ``-Infinity`` to comply
    with the JSON standard.

**Added**

-   [ci] Add release wheel tests before publishing to PyPI
    (`#38 <https://github.com/phguo/BendersLib/pull/38>`_).
-   [docs] Add a how-to guide for converting models between solvers
    (`#44 <https://github.com/phguo/BendersLib/pull/44>`_).
-   [docs] Add horizontal and vertical SVG logos to the About page
    (`#48 <https://github.com/phguo/BendersLib/pull/48>`_).

**Changed**

-   [docs] Update the HTML title to "BendersLib: A Benders Decomposition Library in Python"
    (`#49 <https://github.com/phguo/BendersLib/pull/49>`_).

**Fixed**

-   Fix handling of unbounded master relaxations by raising an error
    (`#39 <https://github.com/phguo/BendersLib/pull/39>`_).
-   Fix scenario weight count validation and estimator weights in Pyomo
    (`#40 <https://github.com/phguo/BendersLib/pull/40>`_).
-   Fix estimator name conflicts with master problem variables
    (`#41 <https://github.com/phguo/BendersLib/pull/41>`_).
-   Fix objective constant handling in annotated decomposition
    (`#42 <https://github.com/phguo/BendersLib/pull/42>`_).
-   Fix binary cut validation to reject non-binary variable values
    (`#43 <https://github.com/phguo/BendersLib/pull/43>`_).
-   Fix objective sense validation in automatic decomposition
    (`#45 <https://github.com/phguo/BendersLib/pull/45>`_).
-   Fix JSON result export by converting non-finite values to null
    (`#46 <https://github.com/phguo/BendersLib/pull/46>`_).
-   Fix propagation of parameters and complicating variables to scenario subproblems
    (`#47 <https://github.com/phguo/BendersLib/pull/47>`_).
-   Fix CP-SAT objective sense validation for integer and floating-point objectives
    (`#50 <https://github.com/phguo/BendersLib/pull/50>`_).
-   Fix loss of Pyomo domain-implied bounds during automatic decomposition
    (`#51 <https://github.com/phguo/BendersLib/pull/51>`_).
-   Fix automatic CPLEX decomposition of unnamed linear constraints
    (`#52 <https://github.com/phguo/BendersLib/pull/52>`_).
-   Fix empty scenario collection handling
    (`#53 <https://github.com/phguo/BendersLib/pull/53>`_).
-   Fix propagation of parallel subproblem exceptions after early infeasibility
    (`#54 <https://github.com/phguo/BendersLib/pull/54>`_).
-   Fix handling of single Pyomo subproblem models
    (`#55 <https://github.com/phguo/BendersLib/pull/55>`_).

v0.6.0 (Beta) - 2026-11-08
------------------------------------

**Highlights**

-   This release introduces :ref:`Oracle Mode <manual_oracle>`, which
    combines custom subproblem solving and cut generation in a single
    interface.

**Added**

-   Add Oracle Mode for combined custom subproblem solving and cut generation
    (`#24 <https://github.com/phguo/BendersLib/pull/24>`_,
    `#27 <https://github.com/phguo/BendersLib/pull/27>`_).
-   Add COPT benchmarks
    (`#15 <https://github.com/phguo/BendersLib/pull/15>`_).
-   [test] Add solution consistency tests
    (`#30 <https://github.com/phguo/BendersLib/pull/30>`_).
-   [ci] Add a GitHub Actions check for documentation builds
    (`#28 <https://github.com/phguo/BendersLib/pull/28>`_).
-   [ci] Add TestPyPI publishing
    (`#37 <https://github.com/phguo/BendersLib/pull/37>`_).

**Changed**

-   Remove the PyYAML dependency
    (`#9 <https://github.com/phguo/BendersLib/pull/9>`_).
-   Require Sphinx 9.0.0 or later
    (`#17 <https://github.com/phguo/BendersLib/pull/17>`_).
-   Extend COPT support to Python 3.14
    (`#19 <https://github.com/phguo/BendersLib/pull/19>`_).
-   [ci] Run tests on macOS 15 to stabilize COPT testing
    (`#25 <https://github.com/phguo/BendersLib/pull/25>`_,
    `#34 <https://github.com/phguo/BendersLib/pull/34>`_).
-   [test] Exclude raise statements from coverage reports
    (`#36 <https://github.com/phguo/BendersLib/pull/36>`_).
-   [docs] Improve documentation
    (`#11 <https://github.com/phguo/BendersLib/pull/11>`_,
    `#16 <https://github.com/phguo/BendersLib/pull/16>`_,
    `#20 <https://github.com/phguo/BendersLib/pull/20>`_,
    `#21 <https://github.com/phguo/BendersLib/pull/21>`_,
    `#22 <https://github.com/phguo/BendersLib/pull/22>`_,
    `#23 <https://github.com/phguo/BendersLib/pull/23>`_,
    `#26 <https://github.com/phguo/BendersLib/pull/26>`_,
    `#29 <https://github.com/phguo/BendersLib/pull/29>`_).

**Fixed**

-   Fix Pyomo constraint offsets, estimator bounds, cut removal, and active objective detection
    (`#34 <https://github.com/phguo/BendersLib/pull/34>`_).
-   Fix SCIP interface bugs in branch-and-check, IIS extraction, and equality constraint handling
    (`#30 <https://github.com/phguo/BendersLib/pull/30>`_).
-   Fix integer rounding when fixing values in CP subproblems
    (`#33 <https://github.com/phguo/BendersLib/pull/33>`_).
-   Fix COPT reoptimization after an infeasible solve when variable bounds change
    (`#30 <https://github.com/phguo/BendersLib/pull/30>`_).
-   Fix missing final solve status in JSON results and reject repeated solves on the same solver instance
    (`#35 <https://github.com/phguo/BendersLib/pull/35>`_).

v0.5.1 (Beta) - 2026-04-29
-------------------------------------

**Highlights**

-   This release makes ``matplotlib`` an optional dependency, simplifies
    installation, and adds citation metadata.

**Added**

-   Add a GitHub Actions workflow for automatic releases on PyPI.
-   Add a ``CITATION.cff`` file for citation metadata.
-   [docs] Add ``.readthedocs.yaml`` for Read the Docs integration.
-   [docs] Add sitemap using ``sphinx_sitemap``.

**Changed**

-   Make ``matplotlib`` an optional dependency.
-   Update the dependencies for benchmarking.
-   [docs] Update the logos in the documentation.

**Fixed**

-   Fix a bug caused by inconsistent placeholder solver names.

v0.5.0 (Beta) - 2026-04-17
-------------------------------------

We are excited to announce the first public beta release of *BendersLib*,
a Python library dedicated to Benders decomposition!
To get started, please see the :doc:`Quickstart <index>` section in our documentation.
We welcome any feedback. Please report any issues
or suggestions on our `GitHub Issues page <https://github.com/phguo/BendersLib/issues>`_.
We also welcome contributions to the library.

**Added**

-   **Benders Decomposition Variants**:
    :doc:`Classical Benders Decomposition <tutorials/classical>`,
    :doc:`Combinatorial Benders Decomposition <tutorials/cbd>`,
    :doc:`Generalized Benders Decomposition <tutorials/gbd>`,
    :doc:`L-shaped Method <tutorials/lshaped>` (linear and convex recourse),
    :doc:`Integer L-shaped Method <tutorials/ilshaped>`, and
    :doc:`Logic-based Benders Decomposition <tutorials/lbbd>`.

-   **Extensibility**:
    :ref:`Annotated Benders Decomposition <manual_decompose_solve>`,
    :ref:`Custom Cut Generation <manual_custom_cut>`,
    :ref:`Custom Subproblem Solvers <manual_custom_sub>`, and
    :doc:`Callbacks </manual/callbacks>`.

-   **Enhancement Options**:
    :ref:`Branch-and-check Method <enhance_branch_and_check>`,
    :ref:`Parallel Subproblem Solving <enhance_parallel>`,
    :ref:`Multi-cut Generation <enhance_multi_cut>`,
    :ref:`Cut Normalization <enhance_cut_normalization>`, and
    IIS-based Feasibility Cut Generation (:attr:`~benderslib.BendersParams.use_iis_cut`).

-   **Solver Agnostic**:
    Built-in interfaces for :ref:`popular solvers <solver-table>`.
