# Quay rail bridge | recover the survey and certify a retrofit

A commissioning archive for a 54 m, two-chord rail bridge has lost its shaker log, channel map and spectrum-to-tone index. Use the complex output spectra to recover the as-surveyed truss. Then rate the bridge for two moving convoys with correlated thermal and axle loads. Select one common order of connection upgrades before the operating state is known. Supply an auditable upper bound over the entire order book, as well as a feasible design.

This is a synthetic numerical investigation. Use only the four read-only files under `/app/data`. Write working files under `/app/work` and your answer to `/app/output/result.json`. Create those directories if needed. Only this UTF-8 JSON file is graded. No network or external data is needed. Use finite real numbers (no booleans, NaN, infinities or duplicate keys). Limit the file to 8 MiB. The reward is 1 if all checks pass, 0 otherwise.

## Structural convention

All indices start at zero. Use m, kN, s and tonnes. In `bridge.json`, `xy` is the ordered list of planar nodes. Full DOFs are x then y for each node. Delete `fixed` DOFs, retaining ascending order. Ignore loads on deleted DOFs. A row of `bars` is [i,j,EA in kN]. Crossings introduce no joints. For length l and unit direction n from i to j, the extension row C has -n at i and +n at j. Use axial springs k = EA (1 - loss/100) / l. Each loss is an integer percentage. Force is positive in tension.

For free displacements u, free extension e and external load f, solve
`N = diag(k)(C u - e), C^T N = f`. All supports are fixed in their specified directions. Use small-displacement, quasi-static elasticity except in the vibration survey. All state systems are stable. No geometric stiffness, buckling check or mass update is part of this idealized rating.

## 1. Recover the survey

The survey preceded every outage and every upgrade. Exactly eight distinct bars have a stiffness loss between 15 and 35 percent inclusive. All others are undamaged. In `survey.json`, mass is the full diagonal of M, Hz lists frequencies, and ports lists possible shaker DOFs in full numbering. Four distinct ports were active at every frequency. For the corresponding four unit-load columns F restricted to free DOFs and w = 2 pi Hz, use

    K = C^T diag(k) C
    H = [ (1 + i w beta) K + (i w alpha - w^2) M ]^(-1) F

The canonical channels at site j are 2j and 2j+1, in the order of `sites` (node IDs). For each site take its x,y rows of H and premultiply by

    exp(-i w tau_j) [[cos(t_j), sin(t_j)], [-sin(t_j), cos(t_j)]].

Here t_j = 0.5 degrees times an integer angle code in [-24,24]. The recording clocks drifted during a stepped-frequency test. Entry f of `elapsed` in survey.json is the acquisition time in seconds of frequency entry f, listed in frequency order. At that entry use tau_j = d_j 10^(-5) + b_j 10^(-6) elapsed[f] seconds. The offset code d_j is an integer in [-7500,7500]. The drift code b_j is an integer in [-40,40] in parts per million. All three codes at site 0 are zero. Use the stated phase model at each acquisition timestamp without any additional frequency rescaling. Channel c is multiplied by g_c / 100, where g_c is a signed integer with 65 <= |g_c| <= 135. Channel 0 is reliable with g_0 = +100. Each site has at least one reliable channel.

A fixed arbitrary permutation maps these 36 scalar channels to 36 recorder rows. Exactly two recorder rows are faulty at all frequencies. Their transfer rows may be arbitrary, and their identities and gains are to be left unassigned. Let A be the resulting recorder transfer. The archive `spectra.npz`, key Y, has axes [archive slot, recorder row, recorder column]. Its 12 matrices are in a single unknown permutation of the 12 tones. The Hz and elapsed arrays remain paired in the survey file. Recover which tone generated each stored matrix. Each tone occurs once. Each matrix is A P A* divided by its trace, to floating-point precision. The star denotes conjugate transpose. The unobserved excitation covariance P is Hermitian positive definite and may change freely with frequency.

Report a consistent integer reconstruction. At each frequency, delete the two rejected rows and corresponding columns of Y. The Frobenius distance from the orthogonal projector onto its leading four eigenvectors to the column-space projector of the reconstructed reliable transfer must be at most 2e-6. Both spaces must have rank four. The same reconstruction must be used for all downstream checks.

## 2. Determine the continuous axial-force envelopes

Use `outages` in file order as separate, long-term operating states. A value of -1 means intact. Otherwise completely delete that bar after the survey. Pad its reported forces, residuals and certificate weights with zero. In each state, D is the elastic force from the nodal `dead` array alone, with e = 0. Compute live forces independently of D.

Each entry of `trains` is one convoy of axles. For a convoy let the continuous lead position x range from 0 through (number of deck nodes - 1) h + largest axle offset, inclusive. Each axle row is [offset, Fx0,Fy0, Fxa,Fya, Fxb,Fyb]. At `deck[j]`, apply that axle's vector F0 + a Fa + b Fb times B((x-offset)/h - j). Sum all axles. Use only the listed deck nodes without renormalizing, including when entering and leaving. With t = |z|, B(z) is

    (4 - 6 t^2 + 3 t^3)/6   for 0 <= t <= 1
    (2 - t)^3/6             for 1 < t < 2
    0                       otherwise.

In the same solve take e from `thermal` (one row per bar, in m) times the column [1,a,b]. The SAME pair a,b is shared by every axle and every bar, with a^2 + b^2 <= 1. For every state and bar report the minimum L and maximum U of N over both convoys, all x, the entire disk and the additional all-zero live state (no train and no thermal elongation). Report the full envelope with absolute error <= 2e-5 kN per value. There is no required position grid.

## 3. Optimize and certify shakedown

In `inventory.npz`, base has rows [positive tension capacity T, positive compression magnitude P] by bar, in kN. Purchase exactly one option, 0 through 3, in each of 12 lots. Array add has axes [lot, option, T-or-P, bar]. Sum selected increments into base. These equal-cost packages affect ideal plastic connection limits only. Treat these limits as independent of axial stiffness loss. No package changes elastic forces. Ignore capacities of a deleted bar.

Maximize a single nonnegative live-load factor lambda. The dead force is unscaled. In each state s there must exist ONE residual vector r_s satisfying the following conditions on surviving bars for all live loads in that state. It can depend on the state but cannot change with the convoy, position or disk point.

    C_s^T r_s = 0
    D_s + r_s + lambda U_s <= T
    D_s + r_s + lambda L_s >= -P

Report any globally optimal order and feasible residuals. Supply a finite collection of upper-bound certificates for the order book. A certificate is [state index s, p, q], with p and q nonnegative weights on the tension and compression inequalities respectively. For surviving bars it must satisfy

    p - q belongs to the column space of C_s
    p dot U_s - q dot L_s = 1.

For capacities T,P of any candidate order this gives the upper bound
`p dot (T-D_s) + q dot (P+D_s)`. The largest, over all 4^12 orders, of the smallest submitted bound for that order must be <= your factor + 2e-6. The certificate list is shared across orders. No solver status or claimed objective alone is accepted.

Numerical checks use the verifier's recomputed forces. Residual equilibrium and force inequalities allow 2e-5 kN per component, including after orthogonal projection of r onto the self-stress space. Certificate weights must be in [0,1] in inverse kN, with normalization error <= 2e-7 and infinity norm of the component of p-q perpendicular to col(C_s) <= 1e-9 in inverse kN. For scoring, project that difference onto col(C_s), keep the common part min(p,q) and add the positive and negative parts of the projected difference to the respective weights. Renormalize the resulting pair to unit denominator, which must be positive. Use these corrected bounds in the order-book check. Deleted entries must be exactly zero. Submit 1 to 512 certificates. The factor must also agree with the verified optimum within 2e-6 absolute.

## File schema

Submit exactly the following keys in one JSON object. All codes and indices are JSON integers. Report full-length bar vectors in file order, including deleted entries. Array sizes below refer to this instance.

| Key | Value |
| --- | --- |
| losses | 8 pairs [bar, loss percent] sorted by increasing bar |
| ports | 4 increasing full DOF indices |
| tones | 12 zero-based indices into Hz, in archive slot order (a permutation) |
| angles | 18 angle codes in site order |
| delays | 18 offset codes in site order |
| drifts | 18 drift codes in site order |
| wiring | 36 pairs [canonical channel, signed gain code] in recorder order, using [-1,0] for each faulty row |
| envelope | [7 states, 2 rows L then U, 91 bars] in kN |
| choice | 12 option indices in lot order |
| factor | one dimensionless real number |
| residual | [7 states, 91 bars] in kN |
| cuts | list of [s, p, q] triples, each vector length 91, s is a position in outages |
