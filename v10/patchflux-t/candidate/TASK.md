# PatchFlux-T: inverse transient porous flow across changing finite-element spaces

Task id: **patchflux-t-v10**. Implement `solve(problem)` exported by the Python
package `patchfluxt`. Return the uniquely specified discrete state history,
conservative transferred pressures, physical observations, loss, full gradient,
and requested Hessian-vector products. The complete finite algebra below is
normative. A continuum approximation does not replace that algebra.

Each call is independent. Do not mutate input, retain stale parameter-dependent
answers, read evaluation answers, contact external services, or require packages
beyond Python 3.12, NumPy 2.3.5 and SciPy 1.17.0. The standard library is allowed.
Any general numerical algorithm meeting the accuracy and resource contract is
allowed, including numerical differentiation. Neither a particular solver nor
any implementation structure is required.

## 1. API and valid input domain

All input containers and scalar objects are exact built-in JSON Python types:
`dict`, `list`, `str`, `int`, `float`. No subclasses or NumPy objects are supplied.
A numeric field permits `int` or `float`, but never `bool`; every numeric value
must be finite and in its specified closed interval. Integer fields require
`type(value) is int`. Reject every malformed or out-of-domain input with
`ValueError`. This includes missing/extra keys, incorrect shapes, NaN/Infinity,
booleans in numeric fields, and arbitrarily large out-of-range integers.

The top-level dictionary has exactly:

| Field | Definition |
|---|---|
| `schema` | The string `patchflux-t/1` |
| `initial` | Exactly `cells` and `geometry` |
| `steps` | A list of 1–8 step records, in time order |
| `regularization` | A number beta in `[0,1]` |
| `directions` | A list of 0–8 derivative-direction records |

`initial.geometry` and every step's `geometry` are lists `[a,b]` with entries in
`[-0.15,0.15]`. Every mesh has 1–4096 cells. Initial plus all step meshes contain
at most 16384 cells in total. Cell order may be arbitrary and may change between
steps. IDs are local to a mesh: they do not establish correspondence across time.

An initial cell has exactly `id`, `level`, `x`, `y`, `degree`, `orientation`,
`capacity`, `pressure`. A step cell instead has exactly `id`, `level`, `x`, `y`,
`degree`, `orientation`, `theta`.

* `id` is a string matching `[A-Za-z0-9_-]{1,40}`, unique within its mesh.
* `level` is an integer ell in 0–6; integer `x`,`y` belong to `[0,2^ell-1]`.
  The logical cell is `[x/2^ell,(x+1)/2^ell] × [y/2^ell,(y+1)/2^ell]`.
* The cells cover the unit square without overlapping interiors. Cells sharing
  a positive-length face differ in level by at most one. Point contacts impose
  no balance condition. These requirements hold separately for every mesh;
  there is no nesting or cross-time balance requirement.
* `degree` is an integer p in 0–4. `orientation` is an integer in 0–7 as below.
* Initial `capacity` is in `[0.5,2]`; initial `pressure` is a list of `(p+1)^2`
  coefficients in `[-2,2]` in the pressure basis defined below. They are fixed
  data under differentiation. The initial state needs no flux or PDE solve.
* Step `theta` is `[theta0,theta1,theta2,theta3,chi]`, each in `[-0.5,0.5]`.

Each step has exactly `cells`, `geometry`, `log_dt`, `boundary`, `source`,
`observations`. Its `log_dt` tau is in `[-0.8,0.4]`, and `dt=exp(tau)`.
Step source, boundary and observation records are fixed per-step data, not
functions to be reevaluated at a perturbed physical time.

`boundary` has exactly `left`, `right`, `bottom`, `top`. Each value has exactly
`kind` (`pressure` or `flux`) and `coefficients`, a list of 1–5 numbers in
`[-2,2]`. This list specifies `sum_j coefficients[j] z^j`, with z increasing
logical y on left/right and logical x on bottom/top. Pressure data are physical
pressure at that logical boundary point. Flux data are the **outward logical
relative-flux density** defined in section 2. After ignoring trailing zero
coefficients, a prescribed flux polynomial's degree cannot exceed the degree
of any cell on that boundary. Pressure boundary data have no analogous degree
restriction.

`source` is a rectangular list of lists, of height and width independently
1–5, containing numbers in `[-1,1]`. It defines
`f_log(x,y)=sum_ij source[i][j] x^i y^j`, a logical source density.

`observations` is a list of at most 16384 records per step, at most 65536 across
all steps. Each has exactly `cell`, `xi`, `eta`, `field`, `target`, `weight`.
`cell` is an ID in that step; `xi`,`eta` lie in `[-0.9,0.9]`; `field` is `p`,
`qx` or `qy`; `target` lies in `[-10,10]`; `weight` lies in `[0,10]`.
An observation moves with its cell reference coordinate as geometry changes.
Zero weights and empty observation lists are valid.

A direction has exactly `initial_geometry` (two numbers in `[-1,1]`) and `steps`
(a list with the same length as the input steps). Each direction step has exactly
`material` (one length-5 row per cell in that step's order), `geometry` (length 2),
and `log_dt` (a scalar). Every direction entry lies in `[-1,1]`.

## 2. Geometry, basis, orientation and normal traces

The orientation matrices, in numerical order, are:

| 0 | 1 | 2 | 3 |
|---|---|---|---|
| `[[1,0],[0,1]]` | `[[0,-1],[1,0]]` | `[[-1,0],[0,-1]]` | `[[0,1],[-1,0]]` |

| 4 | 5 | 6 | 7 |
|---|---|---|---|
| `[[-1,0],[0,1]]` | `[[0,-1],[-1,0]]` | `[[1,0],[0,-1]]` | `[[0,1],[1,0]]` |

For logical cell center c and half-width h=`2^(-ell-1)`, reference coordinates
`(xi,eta)` map to logical coordinates `c+h R(xi,eta)` and then to physical space
by `F_n(x,y)=(x+a_n*x*y, y+b_n*x*y)`.
Write `D_n=det(DF_n)=1+a_n*y+b_n*x`, which is positive in the domain. The
composite Jacobian is `J_n=DF_n*h*R`, with **absolute** determinant
`d_n=abs(det J_n)=h^2 D_n`, including reflected orientations.

`q_n` is physical flux relative to moving logical control volumes, with logical
contravariant flux `w_n=D_n DF_n^(-1) q_n`. A flux boundary polynomial specifies
`w_n·n_logical` outward from the unit square. The physical source is
`f_log,n / D_n`. This is a conservative evolution on the identified logical
square; no additional mesh-advection term is part of the discrete problem.

Let P_j be the ordinary Legendre polynomial normalized by P_j(1)=1. The local
reference flux basis and coefficient order are exactly:

1. `W_j=((xi-1) P_j(eta)/2,0)`, j=0,...,p.
2. `E_j=((xi+1) P_j(eta)/2,0)`, j=0,...,p.
3. `S_i=(0,(eta-1) P_i(xi)/2)`, i=0,...,p.
4. `N_i=(0,(eta+1) P_i(xi)/2)`, i=0,...,p.
5. `X_ij=((1-xi^2) P_i(xi) P_j(eta),0)`, i=0,...,p-1 outer, j=0,...,p inner.
6. `Y_ij=(0,P_i(xi)(1-eta^2) P_j(eta))`, i=0,...,p outer, j=0,...,p-1 inner.

There are `2(p+1)(p+2)` flux coefficients. Empty ranges contribute no functions.
Physical flux is `q=J_n q_hat/d_n`; physical divergence is
`div_ref(q_hat)/d_n`. Pressure has basis `P_i(xi) P_j(eta)` in i-outer/j-inner
order for i,j=0,...,p. It maps by scalar composition, with no determinant factor.
Pressure has `(p+1)^2` coefficients. Return coefficients, not nodal values.

A master face segment is a logical cell-face segment not strictly contained in
another collinear face segment; duplicates represent one master. Adjacent
disjoint segments are not merged. Its degree m is the minimum cell degree among
all faces contained in it. For a vertical master its canonical normal points
in positive logical x and its parameter t increases in logical y. For a
horizontal master these are positive logical y and increasing logical x.
For length L, its canonical polynomial is
`g_e(t)=sum_(j=0)^m z_ej P_j(t)=(L/2) w·n_canonical`.

On an incident reference face of logical length l, let sigma be its logical
outward-normal sign relative to the canonical normal. Let s be the reference
tangential coordinate (eta on W/E, xi on S/N), and t(s) the affine master
parameter from its actual logical coordinates, including orientation reversal.
The required identity is

`q_hat·n_reference = sigma*(l/L)*g_e(t(s))`.

This determines all p+1 face coefficients, including degree restrictions.
On flux-prescribed outer masters g_e is fixed by the outward logical flux data.
On other masters its coefficients are unknown. Interior flux coefficients
remain independent; all cell pressure coefficients are independent.

## 3. Unique discrete time history and conservative transfer

At step n and cell K define

```
L_K = [[exp(theta0), 0], [theta1, exp(theta2)]]
A_K = L_K L_K^T
gamma_K = exp(theta3)
kappa_K = exp(chi)
S_K(q) = A_K q + gamma_K (q·q) q.
```

The material is cellwise constant in physical space. The initial capacity
kappa_0 is the supplied positive constant on each initial logical cell.

For step n let psi_(n,K,i)(x,y) be the logical scalar pressure basis induced by
its orientation. The storage matrix M_n is block diagonal, with

`M_n[K,i;K,j] = kappa_(n,K) ∫_K psi_(n,K,i) psi_(n,K,j) D_n dx dy`.

The cross-time matrix C_n has block entries

`C_n[K,i;L,j] = kappa_(n-1,L) ∫_(K∩L) psi_(n,K,i) psi_(n-1,L,j) D_(n-1) dx dy`.

Thus C uses the **old cell capacity and old geometry**, the **new test basis**,
and the **old pressure trial basis** on the logical intersection. At n=1, the
old pressure and capacity are the initial data and the old geometry is
`initial.geometry`. Disjoint interiors contribute zero. The carried pressure
is uniquely defined by `M_n p_carry,n = C_n p_(n-1)`; it preserves stored
content, not pointwise pressure.

Let V_n be the physical Piola flux space satisfying the normal constraints,
with prescribed fluxes fixed, and V_n^0 its homogeneous test space. For every
v in V_n^0 the constitutive equation is

`sum_K ∫_(F_n(K)) v·S_K(q_n) dX - sum_K ∫_(F_n(K)) p_n div(v) dX
 + ∫_(pressure boundary) p_D v·n dS = 0`.

For every local pressure basis psi_(n,K,i), the storage equation is

`∫_K psi_(n,K,i) div_log(w_n) dx dy
 + [M_n p_n - C_n p_(n-1)]_(K,i)/dt_n
 = ∫_K psi_(n,K,i) f_log,n dx dy`.

All steps use this equation, including the first step. **Positive storage fixes
the pressure mean even when every boundary is flux-prescribed. There is no
steady pressure gauge, Lagrange multiplier, or source/flux compatibility
requirement.** Arbitrary valid initial pressure and a nonzero net source are
allowed with closed boundaries.

All integrals specify the finite algebra as follows:

* Within each reference cell, use tensor Gauss–Legendre with exactly `2p+4`
  points per axis for constitutive, divergence, source, storage and energy terms.
* Pressure-boundary integrals use `2p+4` Gauss–Legendre points on the local face.
* A nonempty old/new logical intersection is a dyadic square. Use tensor
  Gauss–Legendre with `p_new+p_old+3` points per axis over that intersection for
  C_n. These pressure/Jacobian products are polynomials and the rule is exact.
* Exact integration of any of these polynomial terms is equivalent. Changing
  the nonlinear constitutive or energy quadrature is not an equivalent problem.
* Normal trace identities are polynomial identities, not quadrature penalties.

The positive storage and strictly monotone stress define a unique state at
each step. The sequence is therefore unique. Stored contents may be signed;
no positivity-preserving pressure transfer is required.

For each step, let m_n be the sum of the constant test rows of M_n p_n,
F_n the sum of the constant source rows, and Q_n the sum of the constant
outward-divergence rows. Transfer preserves mass and the history obeys

```
sum constant rows(C_n p_(n-1)) = m_(n-1)
m_n - m_(n-1) = dt_n*(F_n-Q_n)
m_N = m_0 + sum_(n=1)^N dt_n*(F_n-Q_n).
```

Here m_0 uses initial capacity, initial pressure, and initial geometry.

## 4. Observations, objective and derivatives

Evaluate each observation in its step's cell at the supplied reference point:
pressure by scalar composition, and qx/qy by the physical Piola field.
Let y_nj be these predictions. Flatten the parameter vector u in this order:

1. Initial geometry `(a_0,b_0)`.
2. For each step in time order: all five material entries for each cell in its
   input order, then that step's `(a_n,b_n,tau_n)`.

The scalar objective is exactly

`J(u)=0.5 sum_n dt_n sum_j weight_nj*(y_nj-target_nj)^2 + 0.5 beta*(u·u)`.

Return every component of the ordinary Euclidean gradient dJ/du and, for each
supplied direction v, the **full** Hessian-vector product `(d²J/du²)v` in the same
structured layout. This includes state-history, nonlinear constitutive,
capacity, cross-time transfer, physical observation, initial geometry and
explicit time-weight dependence. The initial pressure/capacity, topology,
orientation, degree, observation reference locations, source and boundary
polynomials are held fixed. Direction entries do not vary when differentiating.
At parameter-range endpoints derivatives use the smooth local extension of
these same finite equations, with topology fixed; do not clip perturbations.

## 5. Required result

Return an exact built-in dictionary with exactly `schema`, `objective`,
`initial_stored_mass`, `steps`, `gradient`, `hessian_products`.
The schema is `patchflux-t-result/1`. All scalar numbers must be finite built-in
`int` or `float`, never booleans. All containers must be built-in dictionaries
and lists of the specified shape, without extra fields.

`steps` preserves time order. Each step has exactly:

| Field | Definition |
|---|---|
| `cells` | One result per input cell, in the same order |
| `predictions` | Observation values in input order |
| `stored_mass` | m_n, sum of cell stored masses |
| `carry_mass` | Sum of cell carried masses |
| `source_total` | F_n, sum of constant source rows |
| `outward_flux` | Q_n, sum of constant divergence rows |
| `energy` | `sum_K ∫[0.5 q·A_K q + 0.25 gamma_K (q·q)^2] dX` at that step |

Each cell has exactly `id`, `flux`, `pressure`, `carried_pressure`, `stored_mass`,
`carry_mass`, `balance`. The ID matches input. Flux/pressure/coefficient sizes
and order are as section 2. The carried-pressure vector is the local block of
`M_n^-1 C_n p_(n-1)`. Cell stored/carry masses are the constant test rows of
`M_n p_n` / `C_n p_(n-1)`. Cell `balance` is the constant row of
`B_n q_n+(M_n p_n-C_n p_(n-1))/dt_n-F_n`; it is numerically zero for a solution.
`initial_stored_mass` is m_0. Energy excludes pressure-boundary work and storage.

`gradient` has the same keys and list shapes as a direction record:
`initial_geometry`, and `steps` containing `material`, `geometry`, `log_dt`.
Gradient values are not restricted to the input direction interval.
`hessian_products` is one such structure for each input direction, in order.

## 6. Numerical acceptance and independent state checks

Every returned numeric component except HVP entries is compared with its
expected finite discrete value e using `abs(actual-e) <= 2e-7*(1+abs(e))`.
HVP entries use `2e-6*(1+abs(e))`. Shapes, strings and types must match exactly.
Expected small-case answers use an independent all-time dense oracle; full
workloads use a preflighted reference and independent state checks.

Output comparison and the explicitly declared direct checks below define
numerical acceptance. All listed direct normalized residuals must be `<=2e-7`.
Hessian bilinear symmetry is recorded only as a diagnostic, with **no additional
acceptance threshold**.

In these definitions `||.||_inf` is maximum absolute entry (zero for an empty
vector). Every direct check recomputes quantities from the input and returned
local flux/pressure coefficients, independently of the candidate implementation.

1. **Constitutive equation.** On cell K let f_K be the integrated stress-test
   vector, r_K=`B_K^T p_K`, b_K the pressure-boundary vector, and
   s_K=`1+||f_K||_inf+||r_K||_inf+||b_K||_inf`. Every interior flux residual
   `(f_K-r_K+b_K)_interior` has infinity norm divided by s_K at most the threshold.
   For each free master e, let T_Ke be the exact normal-trace coefficient
   restriction in section 2 and R_Ke the cell residual on that face. The master
   residual is `sum_K T_Ke^T R_Ke`, divided by
   `1+sum_K s_K*max_j sum_i abs(T_Ke[i,j])`.
2. **All pressure modes.** Let d_K=`B_K q_K`, s_K=`M_K p_K/dt`,
   c_K=`(C p_old)_K/dt`, f_K the source-test vector. The normalized residual is
   `||d_K+s_K-c_K-f_K||_inf /
   (1+||d_K||_inf+||s_K||_inf+||c_K||_inf+||f_K||_inf)`.
3. **Normal traces.** A prescribed master is its exact boundary polynomial.
   For a free master, obtain its coefficients by the unique Euclidean
   least-squares fit to the full-length incident face's local coefficients
   through its T matrix. Such a face exists for every dyadic master. Choose the first
   full-length incident face in input cell order; within one cell use reference
   face order W, E, S, N. For each incident face with coefficient vector
   q_face and projected vector T*z, check
   `||q_face-T*z||_inf/(1+||q_face||_inf+||T*z||_inf)`.
4. **Transferred pressure.** With t=`M_K p_carry,K` and c=`(C p_old)_K`, check
   `||t-c||_inf/(1+||t||_inf+||c||_inf)`.
5. **Reported quantities.** Each reported cell mass, carry mass and balance,
   initial mass, step mass/carry/source/outward flux, observation, energy and
   objective is checked against its coefficient-recomputed value e using
   `abs(actual-e)/(1+abs(e))`.
6. **Transfer conservation.** With c_n the total recomputed carry mass, check
   `abs(c_n-m_(n-1))/(1+abs(c_n)+abs(m_(n-1)))`.
7. **Step and cumulative conservation.** Check
   `abs(m_n-m_(n-1)-dt_n*(F_n-Q_n)) /
   (1+abs(m_n)+abs(m_(n-1))+dt_n*(abs(F_n)+abs(Q_n)))`, and for every prefix n,
   `abs(m_n-m_0-sum_(j<=n) dt_j*(F_j-Q_j)) /
   (1+abs(m_n)+abs(m_0)+sum_(j<=n) dt_j*(abs(F_j)+abs(Q_j)))`.

Numerical tolerances are comparison allowances, not permission to change the
specified equations, quadrature, derivative, or positive-storage convention.

## 7. Workload and process envelope

Three exact full-profile inputs are supplied in `workloads/`; their SHA-256
hashes and shapes are fixed in `workloads/MANIFEST.json`:

| Input | Steps | Initial cells | Step cell counts | Parameters | HVP directions |
|---|---:|---:|---|---:|---:|
| `remesh_history.json` | 8 | 64 | 112,112,64,112,112,64,112,112 | 4026 | 8 |
| `closed_storage.json` | 6 | 64 | 112,112,64,112,112,64 | 2900 | 6 |
| `coupled_scale.json` | 6 | 256 | 448,448,256,448,448,256 | 11540 | 8 |

These cases vary cell order, orientation, degree, local capacities, materials,
geometry and time increments. The closed case has nonzero source and evolving
mean pressure. The fixed inputs are workload disclosures, not permission to
return precomputed answers or dispatch on IDs, seeds, file hashes, or fixture
recognition; the implementation must solve the general specified problem.

For each full input, a fresh worker has **600 process CPU seconds**, **4096 MiB
peak resident memory**, and an **8192 MiB address-space ceiling**. Measurement
includes Python startup/imports, one `solve` call and JSON serialization.
BLAS/OpenMP threads are set to one using `OPENBLAS_NUM_THREADS=1`,
`OMP_NUM_THREADS=1`, `MKL_NUM_THREADS=1`. Computation must stay inside this worker
process so its resources are accounted: do not spawn other processes, change
measurement or process limits, inspect private evaluator files, or use a network
service. In-process NumPy/SciPy native routines and other correct general
in-process algorithms are allowed.

The evaluator performs a reference preflight on the same input before assessing
candidate resources. CPU and peak RSS come from operating-system accounting,
with RSS also sampled while running. A 1800-second wall watchdog is an
infrastructure protection, not a task-difficulty metric. Unexplained process
exits or missing reports are infrastructure issues pending attribution. An
explicit address-space `MemoryError` or demonstrated CPU/RSS exceedance after
successful reference preflight is a resource failure on a full workload.
Each semantic fixture batch is also executed in a fresh worker with these same
protective CPU/RSS/AS ceilings and wall watchdog. Exceeding a protective ceiling
on a semantic batch is classified as infrastructure failure, not a new numerical
or timed resource gate. That process includes imports, every call in the batch,
and JSON serialization. Semantic fixtures are not an additional undisclosed
timed resource family.

Public tests are examples, not an exhaustive conformance suite. The full input
API is defined above; numerical process limits are execution limits, not a model
token budget or a short implementation deadline. No tighter undisclosed full
resource workload is used.
