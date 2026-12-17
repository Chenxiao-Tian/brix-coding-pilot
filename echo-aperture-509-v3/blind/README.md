[Download the standalone Blind ZIP](https://raw.githubusercontent.com/Chenxiao-Tian/brix-coding-pilot/main/echo-aperture-509-v3/blind/EchoAperture509_v3_Blind.zip)

SHA-256 `78fa0ce104a3f74b56341ca4e8061afd74cfa876855c20781fec1e28943556f4`

Provide the downloaded ZIP alone to an offline solver. The repository also contains solutions. The in-archive specification is authoritative. The text below uses GitHub math formatting.

# Echo Aperture 509 · phased-array commissioning · v3

A synthetic 26-element phased array has eight shared controls. An archive
contains only *differences of power sweeps*. The RF phases and the sweep
stride metadata were discarded. Recover an exact calibration consistent
with this archive, then certify a common amplitude taper that suppresses
an unwanted field even when one element fails.

This is a fixed, noise-free digital test bench. All measurements, controls
and constants needed for grading are provided. Any calibration and design
satisfying the following checks are accepted. No identification with an
unpublished answer is required.

Each arm uses the same balanced phase plate ahead of a time gate.
Calibrate the bare array and a separate copy of the plate on their
respective benches, then use the combined model in Stage II.
The 509-step and 61-step clocks are independent.

## Stage I-A — Reproduce the paired sweeps

Use zero-based indices. Each element has a known calibration amplitude
$g_i=i+1$, for $0\le i<26$. Its response to an eight-entry command
$z$ is given by an unknown row $X_i$ of eight integer phase codes
in $0,\ldots,508$. The 26 rows must be pairwise distinct. Two reference
settings fix the convention. Row 0 is all zero, and $X_{1,0}=1$.

In each frame $m$ the controller sweeps two commands $u_m,v_m$ using
the same unknown integer stride $h_m\in\{1,\ldots,254\}$. It can change
between frames. The k-th power sample for command z is

$$
 P(z,h,k)=\left|\sum_{i=0}^{25} g_i
  \exp(2\pi\mathrm{j}\,k h\langle X_i,z\rangle/509)\right|^2,
 \qquad k=0,\ldots,508.
$$

Subtracting the second sweep from the first cancels a common background.
The instrument stores real lag coefficients of the difference, using
the DFT with negative exponent and a factor of 1/509. They are exact
integers. To avoid any floating-point convention, define

$$
 C(z,h,r)=\sum_{i,j=0}^{25}g_i g_j
 [\,h\langle X_i-X_j,z\rangle\equiv r\pmod{509}\,].
$$

The brackets denote a 0/1 indicator. Both orders of every pair count.
In particular, at lag zero different elements with equal phase add in
both orders. Symmetry gives $C(r)=C(509-r)$ for nonzero r. The stored
values are **not** doubled at positive lags.

* Read `input.json` for `frames` = 6700 and `states` (three operating
  commands, distinct from the calibration archive).
* Load `traces.npz` using NumPy with `allow_pickle=False`. Arrays `u`,
  `v` have shape (6700, 8). Array `D` has shape (6700, 255). Storage
  dtype is signed 16-bit. Widen before computing.
* Match **every** entry
  $D_{m,r}=C(u_m,h_m,r)-C(v_m,h_m,r)$ for $0\le r\le254$.
  No command labels, lag labels or gain labels may be permuted.

## Stage I-B — Characterize the balanced phase plate

A second set of paired sweeps probes a programmable phase plate. It has
its own commands, step settings and phase modulus **61**. Read the total
number of unit-amplitude paths $N$ from the integer field `paths` in
`plate.json`. The plate paths occur in opposite pairs.

Submit these two additional top-level JSON fields.

* `plate` is a list of exactly $N/2$ rows. Each row $B_j$ is a list
  of 24 JSON integers in $0,\ldots,60$. It represents two paths,
  $B_j$ and $-B_j$ modulo 61, each with amplitude 1. No row may be
  the all-zero vector. Distinct rows must be unequal even up to sign
  modulo 61. Either orientation of each pair and any order of the pairs
  are accepted.
* `steps` is a list of 18,000 JSON integers in $1,\ldots,30$, one
  $h_m$ per plate frame in file order. Each step is shared by the two
  commands of its frame. These settings are independent of the Stage I-A
  strides.

Load `plate.npz` with `allow_pickle=False`. Its signed integer
arrays `u` and `v` have shape (18000, 24), and `D` has shape (18000, 31). The two command arrays are int16, and the response array is int64. Widen before multiplying.
Use the full list of paths $Y_{2j}=B_j,\ Y_{2j+1}=-B_j\pmod{61}$.
For a command $z$ and step $h$, the plate power sweep is

$$
  P_B(z,h,k)=\left|\sum_{a=0}^{N-1}
  \exp(2\pi\mathrm{j}\,k h\langle Y_a,z\rangle/61)\right|^2,
  \qquad k=0,\ldots,60 .
$$

As in Stage I-A, the archive holds the normalized DFT of the first
power sweep minus the second. The exact lag convention is

$$
  C_B(z,h,r)=\sum_{a,b=0}^{N-1}
  [\,h\langle Y_a-Y_b,z\rangle\equiv r\pmod{61}\,].
$$

Count **ordered** pairs, including diagonal terms and all collisions at
lag zero. Reversing a pair gives the opposite lag, so the stored half
contains one copy of each positive lag, without doubling. Both members
of a path pair contribute even when their phases coincide.

Match all 558,000 stored integers exactly,

$$
  D_{m,r}=C_B(u_m,h_m,r)-C_B(v_m,h_m,r),
  \qquad 0\le m<18000,\quad 0\le r\le30 .
$$

Any plate and step list satisfying these conditions pass this stage.

### Available manufacturing notes

The plate has three banks of eight controls. The main paths use only the
first bank. Trim circuits can use all three. A scan's neutral offset
has zero third-bank component. Six unused calibration modules from the
same production family were surveyed separately. The six rows of
`coupons` in `plate.json` give their 24-entry scan directions modulo 61.
Each survey direction is known up to an independent nonzero multiplier.
These samples share the plate's control modes and response law. There
is no schematic or label connecting a sample to an installed path.

This information is offered for modeling. No particular decomposition,
fit to the unused samples, or hardware layout enters grading. Only the
submitted paths and steps, the paired recordings and the stated design
conditions are checked.

## Stage II — Design one outage-tolerant taper

Use your submitted calibration matrix $X$ in the order of the physical elements.
The three rows of `states` form $U$. Index states by $s=0,1,2$ and
elements by $i=0,\ldots,25$. Let $g_i=i+1$ and $S=351$.
For the operating band, use **centered** phase codes and the following slopes in cycles.

$$
 b_{si}=\frac{((U_s X_i^\mathsf{T}+254)\bmod509)-254}{509},
 \qquad d_{si}=b_{si}+i-12.
$$

Each element collects only the zero-delay slot of its plate. Use the
$3\times26\times24$ array `gates` from `plate.json`. Denote its
24-entry vectors by $q_{si}$. Let $Y$ be your submitted list of
opposite-pair representatives. A pair contributes two paths exactly
when $q_{si}Y_j^\mathsf{T}\equiv0\pmod{61}$. With fixed amplification
calibrated for a nominal fraction $1/61$ of the paths, the field gain is

$$
 \rho_{si}=\frac{61}{|Y|}\sum_{j=0}^{|Y|-1}
    [\,q_{si}Y_j^\mathsf{T}\equiv0\pmod{61}\,].
$$

Choose one real taper $w$ shared by all states and failures. Its nominal
pre-gate budget is $\sum_i g_i w_i=S$ with $0.25\le w_i\le1.75$.
Write $p_i=g_i w_i/S$. For fractional detuning $-0.1\le t\le 0.1$
and failure $f\in\{-1,0,\ldots,25\}$, the unwanted field is

$$
 A_{sf}(t)=\sum_{i\ne f} p_i\rho_{si}\exp\{2\pi\mathrm{j}(b_{si}+d_{si}t)\}.
$$

The failure code $-1$ means all elements work. There is no reallocation
after a failure. Minimize the worst **magnitude** over all states, all
27 failure codes and the entire continuous band. Certify an absolute
optimality gap of at most $2\times 10^{-6}$ for your calibration.

### The `design` object

Supply exactly two keys.

* `w` is a list of 26 real numbers. The checker permits box roundoff
  of at most $10^{-10}$, clips to the box, then requires
  $e=|\sum_i g_i w_i-S|\le10^{-8}$.
* `dual` is a list of 1 to 100 rows of the form `[s,f,t,theta,lambda]`.
  The first two entries are JSON integers in the ranges above. Use
  $t\in[-0.1,0.1]$, $\theta\in[-7,7]$ radians and
  $\lambda\in[0,1]$. Weights must sum to 1 within $10^{-8}$.
  The checker divides each weight by the submitted sum before use.

All entries must be finite JSON numbers. Booleans do not count as numbers.
There is no slack on dual entry ranges.

### How the certificate is graded

For each dual row form $r_i=\mathbf{1}_{i\ne f}\rho_{si}\cos(2\pi(b_{si}+d_{si}t)-\theta)$.
Let $c$ be the weighted mean of these vectors. The checker minimizes
$c^\mathsf{T}p$ over the normalized amplitude box with sum 1. It starts
with $p_i=0.25g_i/S$ and assigns the remaining 0.75 in order of
increasing $c_i$, with capacity $1.5g_i/S$ per element. This minimum
minus $10^{-11}$ gives the lower bound $L$ because every projected
field is bounded by the worst magnitude for the same taper.

For the upper bound, the checker takes the maximum magnitude $P$ on
8,193 equally spaced points including both endpoints, across all 81 cases,
using the clipped taper. With $h=0.2/8192$ it computes

$$
 B=P+\frac{h^2}{8}\max_s\sum_i p_i\rho_{si}(2\pi d_{si})^2+(e/S)\max_{s,i}\rho_{si}+10^{-11}.
$$

The second term bounds complex linear interpolation error using a uniform
bound on the second derivative. The norm along each straight segment is
at most the larger endpoint norm. Adjusting the clipped amplitudes
monotonically to restore the budget costs at most $(e/S)\max_{s,i}\rho_{si}$ in field magnitude.
The two $10^{-11}$ margins allow for floating-point evaluation. The
checker uses binary64 and accepts Stage II exactly when all format and
feasibility checks pass and $0\le B-L\le2\times10^{-6}$.

## Deliverable and scoring

Write `answer.json` in the working directory. Use a single UTF-8 JSON
object with exactly these keys, no duplicate keys, at most 8388608 bytes.

* `X` is a list of 26 lists of eight JSON integers.
* `strides` is a list of 6700 JSON integers in frame order.
* `plate` and `steps` follow Stage I-B.
* `design` follows Stage II, with `w` and `dual`.

Integer fields require integer literals. No booleans, NaN or infinities.
For a local check from the directory containing `public/`, run
`python3 -B public/check.py answer.json` (Python 3.10+ and NumPy).
The checker returns 0 on acceptance and 1 for a rejected candidate. It
prints JSON, including diagnostic counts where available. Both stages
must pass for a score of 1. The score is 0 otherwise. There is no partial
credit. Use the same submitted X and plate in both stages. The official local copy
of the verifier and inputs is kept separately.

## Local trial conditions

You may use installed offline numerical libraries and compilers. Work alone
in a fresh working directory. Do not access outside solutions or other runs.
Budget per attempt is 3,600 seconds elapsed from the first command,
two logical CPUs and 2 GiB address space per process. The runner retains
`answer.json` at command boundaries. Any on-time accepted submission
counts as success. The public files must stay unchanged.
