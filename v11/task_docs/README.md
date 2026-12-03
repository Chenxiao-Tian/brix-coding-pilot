# ContactFlux v11 candidate

Implement `solve(problem)` in the `contactflux` package, following `TASK.md`.
Only that package is editable for implementation. You may also add your own
tests under `submission_tests/`; the evaluator does not import them. Public
instructions, tests, requirements and workload inputs are immutable.
The evaluator imports `contactflux` from the submitted tree and records its
resolved module origin. A same-named package outside that tree cannot replace
the submission. Ordinary installed dependencies such as NumPy and SciPy remain
available.

The final submitted files must remain unchanged during evaluation. Runtime
caches and logs may use process memory or a temporary directory outside the
submitted tree. Do not read private reviewer/reference data, other attempts,
or private expected-output files. The public examples and their expected
outputs are available for inspection and testing. Implement the general
contract rather than returning memorized fixture answers. No network access
or external service is required.
Input objects must remain unchanged throughout the entire batch, including
after later calls; retaining a reference does not permit a later mutation.
Any correct algorithm is allowed; there is no required solver, differentiation
method or source-code shape.

Run the public examples after implementing the API:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python -B -m unittest public_tests.py
```

The complete fixed performance inputs and their hashes are under `workloads/`.
Section 9 of `TASK.md` states the exact runtime, resource accounting and
failure-attribution rules. The published component comparisons are the only
numerical acceptance criteria.
