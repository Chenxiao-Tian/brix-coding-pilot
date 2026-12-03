# PatchFlux-T

Implement `patchfluxt.solve(problem)` according to [TASK.md](TASK.md). This is a
single coupled numerical problem: transient nonlinear mixed porous flow,
conservative transfer across changing finite-element spaces, and derivatives
of the complete time-history objective.

Editable implementation: `patchfluxt/`. Put your own tests in `submission_tests/`.
Do not edit the contract, supplied tests, dependency declaration, or fixed
workload inputs/manifest. No symlinks. Generic algorithms, legitimate structural
optimizations and numerical differentiation are allowed. A fixture-specific
answer table is not a solution.

The final submission files must remain unchanged during evaluation. Runtime
caches and logs may use memory or a temporary directory outside the submitted
tree. Editing `patchfluxt/` and `submission_tests/` is allowed before final
submission, not while the evaluator is executing that frozen submission.

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  python -m unittest public_tests -v
```

The starting scaffold raises `NotImplementedError`; importing successfully is
not completion. Read the complete output and acceptance contract. In particular,
positive storage determines the closed-boundary pressure mean, and each transfer
uses old capacity and old geometry.

Generic numerical/library documentation may be consulted. Reference solutions,
private grader contents, previous submissions and other task-specific solver
work are outside the candidate's scope. Resource limits apply to execution and
are not a coding deadline. The local review runner documents instructional
scope; formal isolation requires a separate candidate-only environment.
