# sympy-let-v12

Implement the native SymPy feature specified in [TASK.md](TASK.md). The supplied `project/` is the complete unmodified installed-distribution baseline. It intentionally does not yet contain Let.

Use Python 3.12 with existing mpmath and NumPy. No package installation or network access is needed. Commands run from this directory:

```bash
python3 -B public_tests.py --project project
python3 -B run_shared_workload.py --project project
python3 -B run_baseline_regressions.py --package-parent project --output submission_tests/regression_results
```

The regression output path must be new. Full expected original test outcomes are in `BASELINE_REGRESSIONS.json`; byte hashes and license metadata are supplied. The native legacy runner is used because pytest is not installed.

Edit production `.py` files under `project/sympy/`, preserving all original test/testing trees. The sole existing-test exception is an append-only tail of new-class reconstruction test-function definitions in `project/sympy/core/tests/test_args.py`; every original byte stays unchanged. Add other tests under `submission_tests/`. Task files, workloads, manifests, metadata, licenses and original resources are immutable.

The full-source snapshot is the submission. The evaluator uses that source and checks imported module origins and before/after hashes; installed SymPy fallback is not a valid implementation. Native generated Python code from lambdify is allowed.
