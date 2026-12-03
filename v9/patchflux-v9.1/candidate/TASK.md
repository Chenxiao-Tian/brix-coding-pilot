# PatchFlux-N: nonlinear shape-aware inverse porous flow

Implement `solve(problem)` exported from the `patchflux` Python package. It must
return the discrete flux and pressure, physical observations, a scalar loss,
its complete gradient, and Hessian-vector products. Mesh constraints, physical
geometry, prescribed fluxes, pressure gauge and derivatives describe the same
discrete problem. No continuum approximation may replace the specified algebra.

Valid input and output consist only of JSON-compatible dictionaries, lists,
strings and finite numbers. Tested inputs use built-in Python JSON types;
no custom class, subclass, or NumPy scalar/array is passed. Invalid-input probes
also use those built-in types, including expressly invalid NaN/Infinity floats.
Do not mutate the input. Each call is independent;
calls with the same mesh and changed coefficients must not reuse stale values.
Python 3.12, NumPy 2.3.5 and SciPy 1.17.0 are supplied. The standard library is
also allowed. No external service, downloaded answer or other dependency is
required. You may choose any general algorithm satisfying the contract and
published resource profile.

## 1. Input

The top-level fields are exactly:

| Field | Meaning |
|---|---|
| `schema` | The string `patchflux/2` |
| `cells` | A nonempty list of at most 4096 cells |
| `geometry` | Exactly `{"a": a, "b": b}`, each in `[-0.2,0.2]` |
| `boundary` | Exactly `left`, `right`, `bottom`, `top` boundary records |
| `source` | A rectangular coefficient array, from 1×1 through 5×5 |
| `observations` | A list of at most 16384 observation records |
| `regularization` | A scalar β in `[0,10]` |
| `directions` | A list of at most 8 derivative directions |

Each cell has exactly `id`, `level`, `x`, `y`, `degree`, `orientation`, `theta`.
An id matches `[A-Za-z0-9_-]{1,40}` and is unique. Level ℓ is an integer 0–6,
and integer x,y are in `[0,2^ℓ-1]`. The logical cell is
`[x/2^ℓ,(x+1)/2^ℓ] × [y/2^ℓ,(y+1)/2^ℓ]`. These dyadic squares must cover the
unit square without overlaps. Cells meeting along a positive-length face differ
in level by at most one; touching at a point imposes no balance condition.
Degree p is an integer 0–4. `theta` is a list of four finite numbers in
`[-0.75,0.75]`, written (θ₀,θ₁,θ₂,θ₃). Cell order is arbitrary.

`orientation` is an integer 0–7 selecting the following matrix R:

| 0 | 1 | 2 | 3 |
|---|---|---|---|
| `[[1,0],[0,1]]` | `[[0,-1],[1,0]]` | `[[-1,0],[0,-1]]` | `[[0,1],[-1,0]]` |

| 4 | 5 | 6 | 7 |
|---|---|---|---|
| `[[-1,0],[0,1]]` | `[[0,-1],[-1,0]]` | `[[1,0],[0,-1]]` | `[[0,1],[1,0]]` |

For cell centre c and half-width h=2^(-ℓ-1), reference coordinates
(ξ,η)∈[-1,1]² map to logical coordinates `(x,y)=c+h R(ξ,η)` and then to
physical coordinates

`F(x,y) = (x+a x y, y+b x y)`.

Let J be the Jacobian of this composite map, and d=|det J|. In this domain
`d=h²(1+a y+b x)>0`. The absolute determinant is intentional for all eight
orientations. No signed-determinant convention is implicit elsewhere.

A boundary record has exactly `kind` and `coefficients`. Kind is `pressure` or
`flux`. Coefficients `[c0,...,ck]` of length 1–5, each in `[-2,2]`, define
`g(s)=Σ cj s^j`; s is logical y on left/right and logical x on bottom/top.
Pressure data prescribe physical pressure `g(s)`. Flux data prescribe the
**outward logical flux density** `w·n=g(s)`, where
`w=det(DF) DF^(-1) q_phys`. Thus its integral with respect to logical boundary
coordinate is the physical outward flux. For a flux boundary, the nonzero
polynomial degree must not exceed the degree of each adjacent trace space.
Trailing zero coefficients do not increase degree.

The source array defines `f_log(x,y)=Σ source[i][j] x^i y^j`; every coefficient
is in `[-1,1]`. The physical source is `f_log/det(DF)`, not `f_log` itself.
Source and boundary polynomial coefficients are fixed when taking derivatives.

Each observation has exactly `cell`, `xi`, `eta`, `field`, `target`, `weight`.
The cell id must exist, ξ and η lie in `[-0.9,0.9]`, field is `p`, `qx` or `qy`,
target lies in `[-10,10]`, and weight in `[0,10]`. The observation is at the
given reference point of that cell, so it moves with the physical geometry.
Pressure is scalar; qx and qy are physical Cartesian flux components.

Each direction has exactly `material` and `geometry`: material is an N×4 list
in the input cell order, and geometry is `[v_a,v_b]`. Every entry is in `[-1,1]`.
Integers are accepted as scalar numbers but booleans are never numbers or
integers for this API. Unknown fields, wrong types, NaN/Infinity, invalid meshes,
incompatible flux data and other invalid inputs must raise `ValueError`.
The exception text is not prescribed.

## 2. Local finite-element functions and coefficient order

Let P_j be the ordinary Legendre polynomial on [-1,1], normalized by P_j(1)=1.
It is not the unit-L² polynomial. The reference flux space is
`Q_(p+1,p) × Q_(p,p+1)` with the following **coefficient basis and order**:

1. W_j = `((ξ-1) P_j(η)/2, 0)`, j=0,...,p.
2. E_j = `((ξ+1) P_j(η)/2, 0)`, j=0,...,p.
3. S_i = `(0, (η-1) P_i(ξ)/2)`, i=0,...,p.
4. N_i = `(0, (η+1) P_i(ξ)/2)`, i=0,...,p.
5. X_ij = `((1-ξ²)P_i(ξ)P_j(η),0)`, i=0,...,p-1 outer, j=0,...,p inner.
6. Y_ij = `(0,P_i(ξ)(1-η²)P_j(η))`, i=0,...,p outer, j=0,...,p-1 inner.

There are `2(p+1)(p+2)` flux coefficients. For p=0 the two interior lists are
empty. Each boundary basis has outward reference-normal trace P_j on its own
face and zero on the other faces. Interior bases have zero normal trace.
Physical flux is **`q_phys = J q_hat / d`**, and its divergence is
`div_ref(q_hat)/d`.

Pressure uses `P_i(ξ)P_j(η)` in i-outer/j-inner order, with i,j=0,...,p;
there are `(p+1)²` coefficients. It maps by scalar composition, with no extra
determinant factor. Return these coefficients, not values at quadrature nodes.

## 3. Global normal continuity on hanging and p-mismatched interfaces

Consider logical cell-face segments. A **master segment** is a segment not
strictly contained in another collinear cell-face segment; duplicate segments
represent one master. Adjacent disjoint segments are not merged. A master may
join one coarse cell to two fine cells. Its degree m is the minimum p over all
cells whose faces are contained in it.

For a vertical master the canonical normal points in positive logical x and
its parameter t increases in logical y; for a horizontal master these are
positive logical y and increasing logical x. If its logical length is L,
write a single canonical density `g_e(t)=Σ_(j=0)^m z_ej P_j(t)` equal to
`(L/2) w·n_canonical`.

For any incident local reference face, let l be its logical length, σ be +1
or -1 according to its logical **outward** normal relative to the canonical
normal, and s its reference tangential coordinate (η on W/E; ξ on S/N).
The master parameter is the affine function t(s) determined by actual logical
coordinates, including reversal caused by R. Impose the polynomial identity

`q_hat·n_reference = σ (l/L) g_e(t(s))`.

This equality determines all p+1 local face coefficients, including zeros and
lower-degree restrictions. Both the length factor and parameter direction are
part of the definition. Interior flux coefficients remain local and independent.
On flux-prescribed outer masters, g_e is fixed by the specified outward density;
on all other masters its coefficients are unknown. All local pressure
coefficients are independent. There are no continuity constraints on pressure.

## 4. The discrete mixed equations

In each cell the **physical inverse permeability** is constant:

`A(θ) = L(θ) L(θ)^T`,
`L(θ) = [[exp(θ₀),0],[θ₁,exp(θ₂)]]`.

The positive cubic drag coefficient is `γ(θ)=exp(θ₃)`. The constitutive
stress at a physical flux q is

`S(q,θ)=A(θ)q + γ(θ)(q·q)q`.

Both A and the cubic law use physical Cartesian components. A does not rotate
with R. The constitutive potential is

`Ψ(q,θ)=1/2 q^T A(θ)q + 1/4 γ(θ)(q·q)^2`.

This specifies a cubic generalized Darcy–Forchheimer material. Let V
be the global flux space above satisfying prescribed flux boundary values, and
V₀ its homogeneous variation space. Let Q be the product pressure space. Find
q∈V,p∈Q such that for every v∈V₀ and z∈Q,

`Σ_cells ∫ S(q,θ)·v dX - Σ_cells ∫ p div(v) dX = -∫_(pressure boundary) g v·n dS`,

`Σ_cells ∫ z div(q) dX = Σ_cells ∫ z f_phys dX`.

Every volume integral is defined by the tensor Gauss–Legendre rule with **2p+4
points in each reference coordinate for that cell**. Every pressure-boundary
integral uses 2p+4 reference 1-D Gauss points on the local face. Use the same
rule for energy and physical pressure integral. These finite sums, including
their geometry dependence, define the numerical answer; changing quadrature
changes the task. Trace identities are exact polynomial identities, not a
weak continuity test at arbitrary points.

When all four outer sides prescribe flux, require compatibility of total source
and outward flux. Their exact polynomial integrals over the logical square and
boundary must differ by at most `1e-10*(1+abs(source_total)+abs(flux_total))`.
Otherwise raise `ValueError`. In this case impose the **physical** gauge
`Σ ∫ p dX=0`. Algebraically the weak divergence equation is supplemented by
a scalar multiplier λ:

`-Σ ∫ z div(q) dX + λ Σ ∫ z dX = -Σ ∫ z f_phys dX`,
`Σ ∫ p dX=0`.

Use this augmented system to define the differentiable discrete solution even
within the compatibility tolerance. λ is not returned. With any pressure side,
there is no gauge constraint or multiplier. The supplied ranges avoid inverted
geometry and extremely anisotropic coefficients. These finite equations, not a
fixed number of iterations or a linearized state, define the output. On real
inputs the constitutive potential is strictly convex in the flux. Together with
the stated trace constraints, divergence equation and pressure condition this
specifies one discrete answer; the all-flux case uses precisely the augmented
problem above.

## 5. Loss and complete coupled derivatives

Let y_j be the requested physical observation and τ_j,w_j its target and weight.
With parameter vector u containing **all 4N material entries followed by a,b**,
the loss is

`J(u)=1/2 Σ_j w_j (y_j(u)-τ_j)^2 + β/2 (Σ_cells,k θ_ck² + a² + b²)`.

Return ∇J and, for each supplied joint material/geometry direction v, the exact
discrete product `H(u)v = d/dε [∇J(u+εv)] at ε=0`. The converged nonlinear
solution q,p, all four material parameters, geometry mapping, physical flux observations and all-Neumann physical gauge all vary as
defined above. Mesh topology, degree, orientation, source/boundary polynomial
coefficients and reference observation coordinates remain fixed. Hessians are
of this loss, including residual-dependent second derivatives. A first-order
or positive-semidefinite approximation is not the requested Hessian.

Derivatives mean the smooth local extension of these equations; parameter
range checks do not clip or project a derivative at an endpoint. A direction
is a derivative direction, not a request to solve at the finite point u+v.

## 6. Output

Return exactly these top-level keys:

* `schema`: `patchflux-result/2`.
* `cells`: in input cell order, records with exactly `id`, `flux`, `pressure`,
  `balance`. Coefficient lists have the sizes and order in §2. Balance is
  integrated outward physical flux minus integrated physical source in that
  cell, using the defined quadrature.
* `predictions`: y_j in observation order.
* `objective`: the scalar J.
* `gradient`: exactly `{"material": N×4 list, "geometry": [dJ/da,dJ/db]}`.
* `hessian_products`: one record with that same material/geometry shape per
  direction, in direction order. It is empty if no directions are supplied.
* `energy`: `Σ_cells ∫ [1/2 q^T A q + 1/4 γ(q·q)^2] dX`.
* `pressure_integral`: `Σ_cells ∫ p dX`.

Every numerical output must be finite and a Python int or float, never a bool;
NumPy scalar/array objects must be converted to the requested JSON-compatible
containers. Each coefficient, observation, loss, energy, pressure integral and
gradient is compared using `abs(actual-expected) <= 2e-7*(1+abs(expected))`.
For Hessian products the bound is `2e-6*(1+abs(expected))`. A balance recomputed
from the returned coefficients must agree with its reported value within
`2e-7*(1+abs(cell_source_integral))`; for compatible data the recomputed
balance magnitude is also checked against this same bound. Shapes, ids and
fields are checked exactly. Tolerances allow ordinary double-precision roundoff and are
not a license to change equations.

Numerical acceptance uses the componentwise comparisons above and the declared
state consistency checks below. Hessian bilinear symmetry may be recorded as
a diagnostic, but it does not add a separate joint acceptance threshold.

### State consistency checks

The returned coefficients are also checked directly in the stated equations;
these checks use a normalized tolerance of `2e-7`. Define local vectors
`f_K[i]=∫ S(q,θ)·v_i dX`, `b_K[i]=∫_(pressure faces) g v_i·n dS`,
`B_K[j,i]=∫ z_j div(v_i) dX`, `F_K[j]=∫ z_j f_phys dX`, and
`m_K[j]=∫ z_j dX`, using the basis and quadrature above. Write
`r_K=f_K-B_K^T p_K+b_K` and
`c_K=1+||f_K||∞+||B_K^T p_K||∞+||b_K||∞`.

* Interior flux equations use `||r_K,interior||∞/c_K`.
* For each free master, T is its coefficient restriction from §3. The assembled
  trace equation uses `||Σ_faces T^T r_K,face||∞ / (1+Σ_faces c_K ||T||₁)`,
  where the matrix 1-norm is its largest absolute column sum.
* All pressure modes use
  `||B_K q_K-F_K-λm_K||∞/(1+||B_K q_K||∞+||F_K||∞+|λ| ||m_K||∞)`.
  Here λ is zero when any side prescribes pressure; otherwise it equals
  `(flux_total-source_total)/(1+(a+b)/2)`.
* Normal trace polynomial restrictions must hold with coefficient residual
  divided by `1+||local_trace||∞+||restricted_master_trace||∞`. A free master's
  coefficients are reconstructed from the first incident full-length face in
  input cell order by least-squares restriction; a prescribed master's
  coefficients are fixed by its boundary polynomial.

Recomputed observations, potential energy, loss and the physical pressure
integral must also agree with their returned values to
`2e-7*(1+abs(recomputed_value))`. The pressure integral is recomputed from the
returned local pressure coefficients and physical geometry. If all four sides
prescribe flux, its recomputed absolute value must additionally be at most
`2e-7`, enforcing the physical Neumann gauge. These are consistency checks of
the same discrete answer, including the within-tolerance augmented Neumann
problem. They do not prescribe a solution algorithm.

## 7. Public resource families

`workloads.make_problem(family, seed, size)` generates valid inputs. Full sizes
are part of the contract, not optional examples; the evaluator varies seeds,
cell ids/order, orientations, coefficients, observations and directions within
these families. Correctness is also checked on other valid small meshes and
boundary combinations. In particular, source and boundary degrees up to the
stated limits, all p=0..4 and all eight orientations remain required.

| Family | Full mesh | Degrees | Coupled directions |
|---|---:|---|---:|
| `mixed` | 448 cells, hanging interfaces | 0..3 | 8 |
| `derivatives` | 256 cells | 2..4 | 8 |
| `neumann` | 448 cells, hanging interfaces, physical gauge | 2..4 | 8 |

For **each full-family input**, a fresh worker gets 120 process CPU seconds and
3072 MiB peak resident memory. The process includes Python/imports, one call,
and JSON serialization. BLAS/OpenMP threads are set to one:
`OPENBLAS_NUM_THREADS=OMP_NUM_THREADS=MKL_NUM_THREADS=1`. An additional 6144 MiB
address-space guard prevents runaway allocation. A 480-second wall watchdog is
an infrastructure guard, not a target coding-failure threshold. The evaluator
records process CPU/RSS and runs a reference preflight on the same input;
reference or environment failures invalidate that measurement. The expected
runtime is substantially below the cap on the recorded baseline machine.
Computation must stay inside this worker process. Do not spawn other processes,
alter measurement or process limits, inspect evaluator files, or use a network
service. NumPy/SciPy's in-process native routines are allowed.

No requirement is imposed on a particular sparse solver, matrix representation,
factorization strategy, derivative method or number of source files. Passing
requires the coupled numerical result at the declared sizes and resources.
The model's own coding time/token budget is configured separately by Brix.
