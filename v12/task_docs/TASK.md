# sympy-let-v12 — scoped shared expressions in SymPy

## Feature

Extend the supplied SymPy 1.14.0 source distribution with `Let(bindings, body)`, available from `sympy` and `sympy.core.let`. The feature represents repeated symbolic computation without expanding each use of a local value into another copy of its defining expression. It must work as a native expression through substitution, scalar differentiation, matrix expression operations, serialization, CSE and numerical code generation.

This is one library feature. A standalone evaluator or a separate `solve(problem)` interface does not fulfill the native public API. Internal classes, algorithms, file organization and source length are unrestricted within the editable scope. A concise correct implementation is welcome.

## 1. Construction and lexical scope

`bindings` is an ordered iterable of `(target, rhs)` pairs. Each RHS sees the outer environment and earlier targets in that block. It does not see its own target or later targets. The body sees all targets. Different nested blocks may shadow the same target; targets within one block must be distinct.

```python
from sympy import Let, symbols
x, y, u, v = symbols('x y u v')
e = Let(((x, y), (y, x + 1)), x + y)
assert e.free_symbols == {y}
assert e.doit() == 2*y + 1

nested = Let(((u, x + 1),), Let(((u, u + y),), u**2))
assert nested.doit() == (x + y + 1)**2
```

Expose `bindings`, `body`, and `bound_symbols`. The last property is an ordered list of targets declared by this block. `free_symbols` is syntactic: union the free symbols of each RHS after removing earlier targets, then those of the body after removing every target. Even an unused binding contributes its free RHS symbols. For example, `Let(((u, x),), 3).free_symbols == {x}`. Pure value semantics apply; numerical evaluation may omit unused bindings. Observable callback side-effect order is not specified.

Empty bindings return the sympified body. Nonempty construction must retain explicit sharing rather than immediately expanding the block. Scalar results are `Expr`; matrix results are `MatrixExpr`, have the correct shape, and support native matrix composition and fixed-index entries. The public constructor handles both. If another class is used internally, normal reconstruction and serialization must still work.

Targets may be default-commutative `Symbol` or `Dummy`, or a `MatrixSymbol` with fixed positive integer dimensions. A scalar target's `assumptions0` must equal `{'commutative': True}`; stronger assumptions and noncommutativity on targets are rejected. Free symbols may carry assumptions. Dummy identity is meaningful. Matrix RHS shape must equal its target's shape. Explicit matrices are accepted through normal immutable sympification. Mixed scalar/matrix bindings are supported. Scalar RHS/body must be commutative scalar expressions.

Invalid pair structure, duplicate targets, unsupported target types/assumptions, scalar/matrix mismatches, and incompatible matrix shapes raise `ValueError`.

## 2. Transformations and representation

### Free substitution

Native `subs` must replace free scalar Symbols with scalar expressions and free MatrixSymbols with same-shape matrix expressions. Support a single pair, ordered pairs, mappings, and `simultaneous=True`. Avoid capture by any Let-local target, including nested scopes and targets introduced between RHS positions. A target's own-RHS occurrence remains free. Whole-expression replacement retains normal SymPy precedence.

```python
e = Let(((y, x + 1),), y*x)
assert e.subs(x, y).doit() == (y + 1)*y
# In a simultaneous swap, inserted RHSs are not substituted a second time.
assert e.subs({x: y, y: x}, simultaneous=True).doit() == (y + 1)*y
assert e.subs([(x, y), (y, x)]).doit() == (x + 1)*x
```

`xreplace` remains structural, as in existing SymPy: it may replace declarations and bound occurrences and is not made hygienic. Reconstruction that creates an invalid target or shape raises the constructor's `ValueError`. Do not change global `xreplace` into free substitution.

### Reconstruction and alpha equivalence

Support `obj.func(*obj.args)`, hash/structural equality, copy/deepcopy, pickle, and evaluable `srepr`. For matrix srepr, the evaluation namespace is `vars(sympy)` plus baseline `Str` from `sympy.core.symbol`; include any publicly exposed reconstruction classes. Pickle/reconstruction preserve Dummy identity. Structural equality need not identify alpha variants, but `as_dummy` and `dummy_eq` must correctly handle alpha-equivalent nested Let expressions and distinguish different free variables. Canonical names must not capture free or nested local names.

### Existing binders

Preserve existing Lambda/Sum/Integral conventions. The compatibility surface includes outer `Lambda(t, Let(...))` and its application/beta reduction, `Sum(Let(...), (t, 1, 3))`, and `Integral(Let(...), (t, 0, 1))`. Inner Let blocks may use outer `t` in their own RHS and then shadow it. Substitution for an external free `x` uses RHSs whose free symbols exclude wrapper-bound `t`; substitution of `t` itself retains the existing wrapper's bound-variable behavior. Complementary cases put a numeric finite Sum or definite Integral inside a Let RHS/body with substitutions disjoint from those existing binders' variables. Function-valued Lambda bindings or Let results are outside this scalar/matrix feature's scope. Small explicit evaluation is compared to ordinary expanded SymPy values. This is not a request to repair all historical substitution behavior of existing binders.

## 3. Mathematical operations

The tested scalar grammar is constants, symbols, addition, multiplication, integer powers, `sin`, `cos`, `exp`, and nested Let. Matrix cases additionally use matrix addition/multiplication, transpose, Trace and fixed-index entries, with mixed scalar/matrix intermediate bindings. Symbolic matrix dimensions and differentiation with respect to a whole matrix are outside scope.

`diff(expr, x)` for a free scalar symbol must differentiate the mathematical value, including paths through earlier bindings. First, second and mixed second derivatives must remain usable by the compact numerical workload below. Matrix results are differentiated with respect to scalar parameters. Alternative valid symbolic representations are accepted.

`.doit()` expansion is required only for small cases: at most eight bindings per block and nesting depth at most three. `deep=False` eliminates the current block while retaining nested Let blocks; `deep=True` recursively evaluates supported nested blocks. Large workloads never demand expanded `.doit()` output. Existing eager matrix evaluation may expand small matrix combinations; the resource workload is scalar.

## 4. Existing CSE and numerical backends

Native `cse` must be semantically correct on expressions containing Let and must not hoist an expression that depends on local targets into an invalid outer replacement. It may treat a Let as opaque. Preserve ordinary existing CSE behavior. Default CSE and `lambdify(..., cse=False/True)` are tested; no new optimization algorithm or prescribed number of extracted expressions is required.

Native `lambdify` supports:

- `modules='math'` for scalar outputs;
- `modules='numpy'` for scalar/vectorized and matrix outputs;
- `cse=False/True` and `dummify=False/True` in combination;
- ordinary and documented nested argument lists;
- custom functions supplied by modules dictionaries and existing implemented-function namespaces;
- local names and argument names that need safe generated identifiers, including a Let target named like a numerical function.

It must use the requested numerical namespace. Numerical callbacks are pure; their call order is not specified. Generated code may use `compile`/`exec`, as native lambdify already does. Uninstalled backends are not required.

## 5. Public shared-computation workload

`workloads/shared_chain.py` defines the exact public family. Its sequential recurrence is

```text
u0 = x + y/7
ui = (sin(u[i-1]) + cos(u[i-1]))/2 + x/(i+3) + y/(i+5)
result = uN + x*y
```

The nested variant, every seventh step, uses a nested Let whose local `x` is the unmodified step RHS and whose body adds `y/97`. This tests real shadowing without changing the free-parameter interpretation of that RHS. Lengths are 16, 32, 64 and 128. Numerical points and independent expected values are public in `workloads/shared_expected.json`.

For each family, construct the value, both first derivatives, and all four ordered second derivatives with respect to `(x, y)`; pickle and restore them; then compile and run all four CSE/dummify combinations. Evaluate finite inputs only. Each output must satisfy `abs(actual - expected) <= 2e-10*(1 + abs(expected))`, with exact matrix shape and finite results.

For the combined seven-output scalar function, each evaluation may invoke at most `400*N + 1024` calls to the supplied `sin`/`cos` callbacks. This bound has substantial reference headroom and specifies observable repeated-work behavior, not an internal algorithm or source shape. Generated source/AST inspection is disabled in official grading and its resource accounting. An explicit `--diagnostics` workload option permits separate, best-effort, non-grading measurements; unavailable source never invalidates a correct callable. No large `.doit()` expansion is requested.

The full grading run uses a 900-second total CPU budget, a 1,200-second wall budget and a 2-GiB peak RSS ceiling; subprocess virtual address space is capped at 3 GiB. Numerical libraries run with one BLAS/OpenMP thread. Resource limits apply to the full grading work, not the time available to implement the feature. Exact invocation and stage outcomes are recorded. A harness or infrastructure error is separate from a functional failure.

## 6. Baseline, scope and regression contract

`project/` is the complete fixed installed SymPy 1.14.0 package plus distribution metadata/license/resources, excluding generated bytecode caches. `BASELINE_MANIFEST.json` hashes every supplied original file. This is an installed-distribution baseline; full equality to an upstream Git commit is not asserted. Python 3.12, mpmath and NumPy 2.3.5 are available. No installation or network access is needed. The supplied legacy SymPy regression runner works without pytest.

Editable scope is production Python source under `project/sympy/`, including new modules, and new tests under `submission_tests/`. Existing `tests/` and `testing/` trees, metadata/licenses/resources, task files, workload files and baseline manifests are immutable, with this narrow exception:

`project/sympy/core/tests/test_args.py` may receive an **append-only** tail containing uniquely named new test-function definitions for added Basic subclasses. Preserve every original byte and test. No top-level mutation/import replacement, changed discovery, deleted assertion, or alteration of original tests is permitted. Normal skip/expected-failure decorators require a genuine reason. This supports the native class-inventory test; it does not require any particular internal class name. Do not alter test execution/reporting indirectly from production code. Other new tests belong in `submission_tests/`.

`BASELINE_REGRESSIONS.json` publishes all 37 selected upstream files and their observed test outcomes. Preserve all original passing behavior and the one existing XPASS; existing skips/XFAILs are not additional feature requirements, and a genuine improvement to a pass is allowed. New errors/failures are regressions. The evaluation imports the full submitted source snapshot and rejects installed SymPy fallback. Grader files and source snapshots are hashed before/after execution; ordinary disposable caches and temporary files are allowed outside the immutable source snapshot.

## Deliverable

Implement the feature in this project. Include a concise implementation note and meaningful new tests in `submission_tests/`; append native new-class args tests only where required above. Run the public tests, full workload and preserved regressions available in this environment. State commands and observed results accurately. Do not claim a model difficulty result, private Google specification, upstream acceptance, or novelty of lexical binding itself.
