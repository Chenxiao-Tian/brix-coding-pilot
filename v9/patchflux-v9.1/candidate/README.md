# PatchFlux-N

Implement `patchflux.solve(problem)` according to [TASK.md](TASK.md). The task is
one numerical inverse problem: a nonconforming nonlinear mixed porous-flow discretization whose four
material parameters, moving geometry and full second derivatives must agree
with its converged fields and physical observations.

The editable implementation is `patchflux/`. Add your own tests under
`submission_tests/`. Do not change the contract, supplied tests, workload
generator or dependency declaration. Correct general algorithms and structural
optimizations are welcome. Returned answers selected by a fixture name, seed,
hash, cell identifier or precomputed result are not a solution.

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  python -m unittest public_tests -v
```

The incomplete scaffold raises `NotImplementedError`. A successful import is
not completion. `workloads.py` creates the three timed families at small and
full sizes and also supplies exact manufactured examples. Generic algorithm and
library documentation may be consulted. Reference solutions, private evaluator
contents and previous submissions are outside the solver's task-specific scope.

The numerical process limits in the contract concern execution of submitted
code. They are not a short coding deadline or a model token budget.
