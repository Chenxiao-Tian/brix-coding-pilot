# ContactFlux v11

Implement the mathematical and API contract below. Published full workloads
and the resource envelope are fixed in Section 9.

## 1. Required result

Implement `contactflux.solve(problem)`. This is a finite, history-dependent
contact computation on independently moving triangular meshes. Return the
unique base displacement at every increment, its right first and right
parabolic second variations along the supplied parameter path, and the same
three quantities for a tracking objective. These are directional limits, not
an ordinary Hessian at a contact switch.

For a scalar input path `[a0,a1,a2]`, its exact meaning is

\[
a(\epsilon)=a_0+\epsilon a_1+\tfrac12\epsilon^2a_2.
\]

All geometric topology, node identities, contact rows and the number of
increments remain fixed. The right variations are

\[
u^{(1)}=\lim_{\epsilon\downarrow0}
 \frac{u(\epsilon)-u(0)}{\epsilon},\qquad
u^{(2)}=\lim_{\epsilon\downarrow0}
 \frac{2[u(\epsilon)-u(0)-\epsilon u^{(1)}]}{\epsilon^2}.
\]

The valid domain below makes these limits well-defined. Every correct method,
including numerical differentiation, is permitted.

## 2. Geometry and finite element space

The physical domain is the fixed square `[0,1]^2`. `grid=[nx,ny]` divides it
into `nx*ny` rectangular patches. Patch `p=j*nx+i` has lower-left corner
`(i/nx,j/ny)` and side lengths `hx=1/nx`, `hy=1/ny`.

Global corner nodes have index `j*(nx+1)+i`, with `j` increasing from bottom
to top and `i` from left to right. They are followed by one interior center
node per patch, in patch order. The total number of nodes is
`N=(nx+1)*(ny+1)+nx*ny`. The center path in `meshes[n][p]` contains its two
**local** coordinates `(cx,cy)`; its physical position is
`((i+cx)/nx,(j+cy)/ny)`. Patch corner positions are fixed.

Each patch's local vertex list is `[bottom-left,bottom-right,top-right,
top-left,center]`. Its four triangles, in this order, are
`(0,1,4),(1,2,4),(2,3,4),(3,0,4)`. This also defines material-array order:
triangle `4*p+k` is triangle `k` of patch `p`.

Let `phi[n,i](X,epsilon)` be the continuous P1 nodal basis on mesh `n`.
Adjacent patches share corner unknowns. The displacement has two components
and is continuous across all triangle edges. A fixed outer mesh boundary
does **not** prescribe displacement; all displacement constraints are in
Section 4.

Every adjacent old/new pair of local centers lies within closed L-infinity
distance `1/100` of one of these four anchors, or of its old/new reversal:

| Old center | New center |
|---|---|
| `(37/100,43/100)` | `(61/100,58/100)` |
| `(27/100,64/100)` | `(68/100,35/100)` |
| `(42/100,24/100)` | `(65/100,68/100)` |
| `(32/100,52/100)` | `(57/100,28/100)` |

The distance applies jointly to all four base coordinates. These boxes have
positive triangle areas and fixed nonstructural intersection topology.
Shared outer corners, shared outer edges, and spokes meeting their own fixed
corner are structural incidences. No right-sided rule for a changing
intersection topology is needed or admitted. Path coefficients may be
nonzero at a box boundary: the response is the local smooth extension of the
physical geometry, not a clipped path.

## 3. Physical transfer and incremental energy

`density[p]` is one positive scalar path on the fixed physical patch, reused
at **every** time level. Define scalar consistent matrices by exact integrals:

\[
M_n[i,j]=\int_\Omega\rho\,\phi_{n,i}\phi_{n,j}\,dX,
\qquad
C_n[i,j]=\int_\Omega\rho\,\phi_{n,i}\phi_{n-1,j}\,dX.
\]

The latter integral uses actual intersections of old and new physical
triangles. It is not a same-index nodal interpolation. Both matrices act
componentwise on vector displacement. In particular, partition of unity gives
`1^T C_n = 1^T M_(n-1)` and `C_n 1 = M_n 1` at all sufficiently small path
values. These identities concern transfer, not the loaded/contact state.

Use interleaved vector components `(ux0,uy0,ux1,uy1,...)` when writing matrix
formulas. In a triangle, with derivatives taken in physical coordinates, set

\[
r_T(u)=(\partial_x u_x,\partial_y u_y,
               \partial_y u_x+\partial_x u_y),\quad
W=\operatorname{diag}(1,1,1/2),\quad S_T=r_T^TWr_T.
\]

Given the predecessor `u_(n-1)`, the state at increment `n` is the unique
minimizer of

\[
\Phi_n(u)=
 \frac{\frac12u^TM_nu-u^TC_nu_{n-1}}{\Delta t_n}
 +\sum_T |T|\left(\frac{\kappa_{n,T}}2S_T
                         +\frac{\gamma_{n,T}}4S_T^2\right)
 - f_n^Tu.
\]

All coefficients in this formula are evaluated at the same `epsilon`.
`initial` supplies `u_0` as nodal coefficient paths on mesh 0; it need not
satisfy the later contact constraints. Loads are nodal generalized force
coefficients, not values of a field to integrate again.

Positive density and time step make the consistent mass term positive
definite. The strain energy is convex; this yields a unique state, even with
all displacement nodes free. Do not add a mean or rigid-motion gauge.

## 4. Fixed local contact sets

For node `i`, `contact[i]` is a list of two-integer directed rows. Its cone is

\[
K_i=\{y\in\mathbb R^2:G_i y\ge0\}.
\]

The constraint at increment `n` is `u[n,i]-obstacle[n,i] in K_i`.
An empty row list means the whole plane. Oblique, duplicate, redundant and
opposing rows are valid. A cone may be a plane, halfspace, wedge, ray, line,
or point. Do not require a nonempty interior or independent active rows.
Obstacle paths are nodal lifts attached to the declared node identities.
The rows themselves do not move with the geometry or parameter path.

The answer contains no per-row multiplier: such multipliers can be nonunique.
The total energy gradient with respect to displacement is unique.

## 5. Objective in physical coordinates

For each increment, `target` is a `2 by 3` array of scalar paths. For component
`c`, the entries are `(b_c,a_cx,a_cy)`, defining the physical affine field

\[
g_{n,c}(X,\epsilon)=b_{n,c}(\epsilon)
       +a_{n,cx}(\epsilon)X_x+a_{n,cy}(\epsilon)X_y.
\]

The objective is

\[
J(\epsilon)=\sum_{n=1}^{m}\frac{\Delta t_n(\epsilon)}2
 \int_\Omega\rho(X,\epsilon)
       |u_{n,h}(X,\epsilon)-g_n(X,\epsilon)|^2\,dX.
\]

The target is evaluated at physical points. Its nodal values change when a
mesh center moves, even if all its affine coefficients are constant. Density,
time weighting, moving bases and initial-state geometry all belong to the
path response.

## 6. Exact input domain and numerical promise

### 6.1 Containers, rational paths and elementary bounds

The input consists of exact built-in `dict`, `list`, `str`, and `int` objects.
Booleans and subclasses are not accepted as integer fields. Numeric path
coefficients are **strings**, matching
`-?(0|[1-9][0-9]*)(/[1-9][0-9]*)?`, of at most 2048 characters. They denote
exact rationals; no floating interpretation or reduction requirement applies.

All object key sets and list dimensions must be exactly as listed in Section
7. Every violated elementary rule in this subsection, Section 2's adjacent
center-box rule, or Section 7's schema must raise `ValueError`.

| Quantity | Required domain |
|---|---|
| Grid | `1 <= nx,ny <= 20`, `nx*ny <= 256`, `max(nx,ny) <= 4*min(nx,ny)` |
| Increments | `1 <= m <= 8` |
| Center coordinate path | Every coefficient has absolute value at most 2; base pairs obey Section 2 |
| Density path | Base in `[1/2,2]`; every coefficient has absolute value at most 2 |
| Time-step path | Base in `[1/4,2]`; every coefficient has absolute value at most 2 |
| Kappa path | Base in `[1/4,4]`; every coefficient has absolute value at most 4 |
| Gamma path | Either all three coefficients are zero, or base in `[1/8,2]` and every coefficient has absolute value at most 2 |
| Initial, obstacle, target paths | Every coefficient has absolute value at most 4 |
| Nodal load paths | Every coefficient has absolute value at most 100000 |
| Contact rows | At most 8 rows per node; each entry an integer in `[-2,2]`; no zero row |

These strict positive base intervals ensure positivity in a sufficiently small
right neighborhood. A zero gamma path with a negative first or second
coefficient is not allowed.

### 6.2 Caller-guaranteed separation and scale

The following promises are part of the supported numerical domain. They are
guaranteed by the caller and test construction; implementations need not solve
the problem merely to validate them, and behavior outside these promises is
unspecified. They are not additional malformed-input `ValueError` cases.

Define a **finite**, representation-invariant generator set `R(P)` for each
2-D polyhedral cone P. Every direction is converted to a directed primitive
integer pair by clearing denominators and dividing by a positive gcd:

- Plane: the four signed coordinate directions.
- Point: the empty set.
- Line: its two opposite primitive directions.
- Ray: its single primitive direction.
- Full-dimensional pointed wedge: its two extreme-ray directions.
- Halfspace: its primitive inward normal and the two primitive directions of
  its boundary line.

Ordering in these sets is immaterial. Let `H(P)=R(P*)`, where
`P*={q:q dot v >= 0 for every v in P}`. This is a canonical inequality
description of P. This definition removes redundant-row representation from
the numerical promise. Normalize every scalar below by the L-infinity norm
of the relevant directed pair.

At each node and increment let `y=u(0)-z(0)`, let `g0` be that node's block of
the base energy gradient, and let `T` be the tangent cone of `K_i` at `y`.
Every gap `r dot y / ||r||_inf` for `r in H(K_i)`, and every work
`r dot g0 / ||r||_inf` for `r in R(T)`, is either exactly zero or at least
`sigma=1/1000000`.

For the first response, let `d=u^(1)-z^(1)`, let
`P={v in T:g0 dot v=0}`, and let `g1` be the right derivative of the full
energy gradient along the actual trajectory. Every gap
`r dot d / ||r||_inf` for `r in H(P)`, and every work
`r dot g1 / ||r||_inf` for `r in R(T_P(d))`, is also either exactly zero or at
least sigma. The total gradient is used, not individual multiplier labels.
The finite generator definition is essential: the promise is not about all
arbitrary directions inside a cone.

For each increment, all base-state and first-variation components have
absolute value at most 4, all second-variation components at most 64, and
every component of the base element strain `r_T` has absolute value at most
4. No particular active set or exact state is supplied as an input.

## 7. API shape

`solve` takes exactly one problem dictionary:

```text
{
  "schema": "contactflux-v11",
  "grid": [nx, ny],
  "meshes": [mesh_0, ..., mesh_m],
  "density": [path for each patch],
  "initial": [[path_ux, path_uy] for each node],
  "contact": [[[gx, gy], ...] for each node],
  "steps": [
    {
      "dt": path,
      "kappa": [path for each triangle],
      "gamma": [path for each triangle],
      "load": [[path_fx, path_fy] for each node],
      "obstacle": [[path_zx, path_zy] for each node],
      "target": [[path_bx, path_axx, path_axy],
                 [path_by, path_ayx, path_ayy]]
    }, ...
  ]
}
```

Each `mesh_n` is `[[path_cx,path_cy] for each patch]`. Every `path` is a list
of exactly three rational strings. Return exact built-in dictionaries and
lists with these fields, using finite built-in `int` or `float` values for
every numeric output; booleans are not numeric outputs:

```text
{
  "schema": "contactflux-v11",
  "states": [
    {
      "value": [[ux,uy] for each node],
      "first": [[ux_first,uy_first] for each node],
      "second": [[ux_second,uy_second] for each node]
    }, ...
  ],
  "objective": [J0,J_first,J_second]
}
```

There is one state record per increment, excluding the given initial state.
No extra keys, nonfinite numbers, non-JSON containers or arrays are allowed.
Do not mutate any part of the input, including when raising `ValueError`.
Repeated calls in the same process must work independently.

## 8. Accuracy and evaluation

For expected scalar `x` and returned scalar `y`, the comparison is
`abs(y-x) <= tolerance*(1+abs(x))`, independently for every component:

| Output | Tolerance |
|---|---:|
| State value | `2e-7` |
| State first variation | `5e-7` |
| State second variation | `3e-6` |
| Objective value | `5e-7` |
| Objective first variation | `2e-6` |
| Objective second variation | `1e-5` |

These component comparisons define numerical acceptance. Physical residual,
transfer conservation and alternative-oracle diagnostics are used to audit
test construction; they do not add an undeclared joint tolerance to candidate
acceptance. A second-variation symmetry test is not imposed.

Evaluation also checks the exact schema, documented invalid-input behavior,
input immutability, frozen submission files and the published resource limits.

## 9. Published workloads and runtime

The complete full-size input files are included under `workloads/`. Their
exact bytes are bound by `workloads/MANIFEST.json`; evaluation uses those
inputs without secret larger variants.

| File | Grid of patches | Nodes | Increments |
|---|---:|---:|---:|
| `full_16x12_8.json` | 16 by 12 | 413 | 8 |
| `full_16x16_8.json` | 16 by 16 | 545 | 8 |

The environments and base/first responses are connected through shared corner
nodes and the whole prior history. These inputs include nonzero contact gaps,
nonzero reactions, weak contacts unresolved at first order, second-order
release and holding, and mixed geometry/density/time/material/lift/target
paths. Small private cases exercise the same published mathematics, including
degenerate cones, exact rational representations and invalid Python types.

Runtime is CPython 3.12.16, with NumPy 2.3.5, SciPy 1.17.0, SymPy 1.14.0 and
mpmath 1.3.0 available. The standard library is available. Evaluation sets
`OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1`, `MKL_NUM_THREADS=1`,
`PYTHONDONTWRITEBYTECODE=1`, and `PYTHONHASHSEED=0`.

Each full workload is one call in a fresh worker. The limits are **1800 seconds
of OS-accounted worker-process CPU**, **4096 MiB peak resident memory**, and
an **8192 MiB address-space cap**. CPU includes importing the implementation,
input loading/validation, the entire solve, output validation and JSON
serialization. The fixed full inputs are the only performance gates.

Small semantic batches may contain repeated valid and invalid calls in one
worker. They have a protective 600-second CPU limit and the same memory caps;
an exhausted semantic protection limit is treated as infrastructure requiring
attribution, not as an established difficulty failure. Wall watchdogs are
1800 seconds for semantic batches and 5400 seconds for full calls. A watchdog
expiry is infrastructure, not proof of excess CPU work.

Observed CPU/RSS excess and clearly attributed CPU-limit termination can
establish a full-workload resource failure. An unexplained exit, unexplained
kill, missing worker output or a `MemoryError` without evidence of the cause
remains pending attribution; `MemoryError` alone does not prove that the
address-space cap was reached. Such an event is not automatically a failed
mathematical result.

The final submitted files must remain unchanged during evaluation. Caches or
logs may use memory or a temporary directory outside the submitted tree.
The local evaluator records process limits and file hashes; formal execution
requires an externally isolated environment. No network service is needed.
