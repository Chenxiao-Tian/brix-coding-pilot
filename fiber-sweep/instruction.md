# Fiber Sweep | identify the line and certify its broadband equalizer

A coherent optical receiver must operate with the same short equalizer throughout a thermal cycle. A laboratory polarization-mode dispersion emulator consists of 24 birefringent sections. Only three axis labels survived reassembly. A balanced polarimeter logged **squared** contrast, including detector memory and acquisition errors. Recover the ordered line from the survey. Recover the in-service thermal compensation table from damaged controller telemetry. Then characterize its differential group delay (DGD) and certify the best equalizer at each allowed latency over the entire specified bands.

This is a synthetic numerical experiment. Use the three read-only inputs in `/app/data`. You may create and edit scratch files in `/app/work` and write your only graded artifact to `/app/output/result.json`. Create those directories as needed. No external data are needed. Use zero-based indices. Return UTF-8 JSON, at most 2 MiB, with no duplicate keys, booleans or nonfinite numbers. Use JSON integers for codes, counts, indices and the chosen latency. Every check must pass for reward 1, else reward 0.

## 1. Calibration sweep

`line.json` contains constants. `sweep.npz` contains 9,100 shots in acquisition order. Its keys are `x` (commanded dimensionless angular detuning in radians), `analyzer` and `launch` (real unit Stokes vectors, one row per shot), and `log` (dimensionless recorder samples). The acquisition order matters. All expressions below use column vectors.

Each section j has a fixed oriented axis

    n_j = [sin(t_j) cos(p_j), sin(t_j) sin(p_j), cos(t_j)]^T.

The codes t and p are integer **degrees** with 15 <= t <= 164 and 0 <= p <= 359. Every [j,t,p] in `anchors` is mandatory. Section 0 acts first. Let R(n,u) rotate a Stokes vector by angle u radians using the right-hand convention, so the infinitesimal action is n cross v. Define

    S(u) = R(n_23,u) ... R(n_0,u)
    T(x) = A S(x + 2 pi k/4096) B^T.

The encoder zero k is an integer from 0 through 4095. A and B are unknown constant proper rotations in SO(3), for the receiver and source fixtures respectively. The fixtures and zero error occur only during calibration.

For the real coefficient vector c of length seven, set

    f(c,x) = c[0] + sum over m=1,2,3 of
             c[2m-1] cos(m x) + c[2m] sin(m x).

Every gain and dark coefficient is in [-2,2]. The gain must be positive for every x. Enforce the instrument specification c[0] - sum_m hypot(c[2m-1],c[2m]) >= 0.2 on the gain vector. For shot i let a and b be its analyzer and launch. The clean samples obey

    power_i = f(dark,x_i) + f(gain,x_i) (a^T T(x_i) b)^2
    y_i = rho y_(i-1) + (1-rho) power_i,     y_(-1) = initial.

The common memory coefficient is in [0.1,0.6]. Exactly `n_bad` logged samples suffered independent additive readout errors **after** filtering. A bad record never changes the clean recursion. The absolute discrepancy between the predicted y and log must be at most 2e-6 on every retained shot and at least 0.04 on each rejected shot. For A and B the absolute error of each entry of M^T M relative to I and of det(M) relative to 1 must be <= 2e-7. Any reconstruction meeting all criteria is admissible.

## 2. Controller recovery

The thermal controller stores a table of 72 unsigned trim codes, one per state and section. Its direct readback failed. A redundant linear monitoring bank recorded 140 modular check words. The file `controller.json` contains the complete readback matrix `matrix` (140 rows by 72 columns), the received vector `words`, the prime `modulus` q = 65537 and the number `faults` of damaged words. No other controller information is available. Work in exact modular arithmetic here.

Let h be the 72-vector obtained by concatenating the 24 entries of state 0, then state 1, then state 2. Each entry is an integer in [0,65536]. The ideal reading on row r is

    sum_{j=0}^{71} matrix[r][j] h[j]  modulo q.

It differs from words[r] in exactly 29 rows. The remaining words are exact. The bank was designed to tolerate readback errors. Distinct tables give ideal readings differing in at least 64 positions. Recover the trim table and the sorted list of mismatching row indices. These failures are independent of the survey recording errors.

## 3. In-service optical model

Use precisely your recovered axes. In service the encoder zero is corrected and the polarization fixtures have been removed. Write z = exp(-i x), with i the imaginary unit. In this convention the delayed-mode projector is

    P_j = (1/2) [[1+n_z,       n_x-i n_y],
                 [n_x+i n_y,   1-n_z    ]].

For thermal state s and section j use the **corrected** phase in radians,

    phi_sj = phases[s][j] + trim_unit * signed(trim[s][j]),
    signed(c) = c if c <= 32768, otherwise c - 65537.

Both the nominal phases and trim_unit are in `line.json`. This adjustment is absent during the laboratory survey. Define

    H_sj(x) = I - P_j + z exp(-i phi_sj) P_j
    J_s(x)  = H_s,23(x) ... H_s,0(x)
    Q_s(x)  = i J_s(x)^H dJ_s(x)/dx.

Superscript H denotes the conjugate transpose. Q is Hermitian. The DGD in picoseconds is `step_ps` times its largest minus its smallest eigenvalue, i.e. step_ps times the eigenvalue gap. For every state and every closed interval listed in `bands`, report the continuous minimum and maximum DGD, including endpoints. Tolerance is 2e-5 ps absolute per entry.

## 4. Short equalizer with a checkable lower bound

For each latency d in `delays` separately, find one complex 2 by 2 FIR equalizer X(z) = sum from j=0 to taps-1 of X_j z^j. A filter may depend on d only. It must serve all three thermal states and both closed bands. The normalized loss is

    L_d(X;s,x) = (1/2) ||X(z) J_s(x) - z^d I||_F^2
               + (eta/2) sum_j ||X_j||_F^2 .

Use the squared complex Frobenius norm. The penalty is on tap energy, not sampled frequency response. Minimize the maximum of L over every state s and every x in the union of the bands. No grid is prescribed. The real and imaginary tap entries must each have magnitude <= 10.

For each d provide both an achievable upper bound u and a lower-bound witness consisting of 1 to 256 atoms [s,x,w]. Each x must lie in a closed band. Weights are nonnegative and sum to 1 within 1e-8. The verifier normalizes them to sum to 1 and calculates

    b = min over ALL complex tap matrices Y of sum_atoms w L_d(Y;s,x).

This minimization is unconstrained and includes the energy penalty. The finite probability law supplies a lower bound on the continuous minimax value. The verifier recomputes the continuous worst loss v of the submitted filter. It requires

    -2e-7 <= u - v <= 2e-6,    0 <= u <= 2,
    -2e-7 <= u - b <= 2e-5.

These bounds are absolute. For v the implementation takes the upper end of a numerical enclosure of width at most 2e-9. For DGD it uses the midpoint of an enclosure of width at most 2e-9 ps. These are double-precision computations. Allow a small numerical margin. Finally select one of the allowed latencies by its integer d, not its position in the list. The selected u must be strictly below the recomputed b of every other latency. The instance admits a separated best latency.

## Result schema

Submit exactly these top-level keys. Full real matrices are row-major nested arrays. Do not round intermediate results to reporting precision.

| Key | Meaning |
| --- | --- |
| axes | 24 pairs [t,p] in physical order from input to output |
| zero | integer k |
| receiver, source | real 3 by 3 matrices A and B respectively |
| gain, dark | seven real coefficients each, in the order defining f |
| rho | real memory coefficient |
| bad | strictly increasing list of exactly n_bad rejected shot indices |
| trim | [3 states, 24 sections] unsigned integer codes, in file order |
| faults | strictly increasing list of 29 faulty controller row indices |
| dgd | [3 states, 2 bands, 2 extrema] in file order, minimum then maximum, ps |
| filters | one object per latency in file order, with exactly the four keys below |
| best_delay | selected latency d in units of one section delay |

Each filter object contains `real` and `imag`, both shaped [taps,2,2], holding the real and imaginary parts of the same coefficients in increasing tap order, `upper` equal to u, and `atoms` as specified above. Each state index is a JSON integer.
