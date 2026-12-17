# Echo Aperture 509 v3 · reference method

The task is to find **one** explanation of the archived powers and, for that explanation, a certified design. This is a synthetic, exact inverse problem. An answer need not match any hidden file. The receiver and phase plate are calibrated on separate test benches and interact through all 78 amplitude gates.

Run `python3 -B replay.py` at the root of the Oracle package. It builds a temporary working directory with six Python source files and four public input files. The reference estimator has no argument for a seed, wiring diagram, stored answer or generation log. The grader and stored answer enter the replay only after a candidate has been produced. The local copy step makes the dependency list inspectable. The process shares the host filesystem.

## 1. Remove the unrecorded clock strides

Use the field of order $p$, separately for $p=509$ and $p=61$. Given path weights $g_i$ and phase-response vectors $x_i$, write

$$
 F_{2j}(z)=\sum_{i<l}g_i g_l\langle x_i-x_l,z\rangle^{2j},
 \qquad y_{2j}=\sum_{r=1}^{(p-1)/2} r^{2j}D_r.
$$

Each unordered pair contributes exactly once to a positive folded bin, or vanishes at zero. Its sign drops out. Within one frame,

$$
 y_{2j}=h^{2j}\Delta F_{2j},\qquad \Delta f=f(u)-f(v).
$$

Although the two command responses are unavailable separately, the pair shares one clock stride. Eliminate that stride between the second and fourth moments.

$$
 y_4 (\Delta F_2)^2-y_2^2\Delta F_4=0.
$$

The 36 coefficients of a homogeneous quadratic give 666 distinct symmetric products. Together with 330 quartic coefficients this is a homogeneous **linear** system with 996 columns. In each bank the first 1,400 rows give nullity one. The solver checks the null vector on all remaining frames and checks its quadratic block has rank one after dividing off-diagonal terms by two. Any nonzero row of this block gives a scaled quadratic.

Choose the square class of the common scale so the recovered $h^2$ values are squares. The remaining scale corresponds to multiplying all vectors by a common nonzero scalar and applying its inverse to all strides, up to sign. The bare array fixes this scale with its anchors. The plate gate tests equality to zero, which is invariant under this operation.

Whenever $y_2\ne0$, divide out the inferred clock factors. Interpolate all four homogeneous differential responses by solving the monomial systems on the usable rows.

| Bank | Usable frames | Exceptional frames | Ranks for orders 2, 4, 6 and 8 |
|---|---:|---:|---|
| Bare array | 6,689 | 11 | 36, 330, 1,716, 6,435 |
| Plate | 17,664 | 336 | 36, 330, 1,716, 6,435 |

For memory efficiency, the plate interpolation uses the first 6,800 usable rows, projected to the first bank of eight coordinates. This is valid under the full-line hypothesis in Section 3. Every row is tested by the final integer replay. Divide each monomial coefficient by its multinomial multiplicity to obtain a symmetric tensor entry. For the 11 exceptional array frames use exact sweep comparison after identification. On the plate, the higher moments resolve 330 exceptional frames. The six remaining steps are fitted from the complete responses at the end. No zero division or arbitrary fill value enters grading.

The modular elimination in `field.py` and `f61.py` uses binary64 for blocked integer products. Input residues are bounded, dot products are short, and the small panels are reduced during elimination. For example, a dot product of 7,000 residues bounded by 508 has magnitude below $1.81\times 10^9$, far below the binary64 exact integer limit. All interpolated systems are checked against their original right-hand sides.

## 2. Recover 26 labeled array elements

Treat each of the 325 unordered differences as one point modulo sign with weight $g_i g_l$. For the constant moment use the known sum of these weights, excluding self-pairs. Index the moment matrix by monomials of degrees 0, 2 and 4. Its $(a,b)$ entry is the moment of the product $ab$. The factorization is $H=E^T W E$, where $E$ evaluates the monomials on the point set and $W$ is diagonal.

Here $H$ has size 367 and rank 325. Consequently its 42 kernel polynomials vanish on every point. Multiply them by the 128 odd monomials of degrees 1 and 3. The resulting matrix has size $5376\times4352$ and rank 4,027. Its nullspace gives evaluations of odd monomials through degree seven, up to an invertible change of basis.

Select 325 independent columns of degrees at most five. Express their products with each quadratic monomial in the same basis. These commuting operators have common left eigenrows given by point evaluations. The implementation splits repeated eigenvalues recursively using the three values of $(A+sI)^{(p-1)/2}$ on a split eigenspace. Linear and cubic coordinates on a common eigenrow recover a vector up to sign. A final linear solve yields all edge weights.

Only the edge between gains 1 and 2 has weight 2 modulo 509. Place its first endpoint at zero and choose either orientation. For gain $j=3,\ldots,26$, the signed candidate must connect to these anchors by weights $j$ and $2j$. Exactly one candidate survives each time on these data. Check additional edges and make the first component of the second row one. See [UNIQUENESS.md](UNIQUENESS.md) for the finite checks and scope of this statement.

## 3. Recover the plate from many more paths than moments

A direct repeat of the preceding difference reconstruction would involve billions of path pairs. Instead exploit opposite-path symmetry and test a compact model for how a plate could be built. The Oracle uses a structural hypothesis about repeated control circuits. It is optional for solvers. The public checker accepts any response-equivalent list satisfying the stated path rules.

### 3.1 From differences to path moments

Let $M_k(z)=\sum_a\langle Y_a,z\rangle^k$. The full path list is sign symmetric, so odd moments vanish. The positive even orders obey

$$
 F_k=N M_k+\frac12\sum_{r=2,4,\ldots,k-2}\binom kr M_r M_{k-r}.
$$

The leading coefficient is invertible because $95416\bmod 61=12$. Solve successively for $M_2$ through $M_8$. In code, `mul` symmetrizes a product over all splits of the tensor slots.

### 3.2 Search for a repeated two-control pattern

Model a main set of paths using $m$ latent vectors $L_i$. Take all four signs of $L_i\pm b L_j$ for each **ordered** $i\ne j$ (equivalently $\pm L_i\pm b L_j$), and include $\pm c L_i$. The count is $2m(2m-1)$. Permit additional opposite pairs of entire affine lines, each adding 122 paths. A line has the form $a+t d$ for $t=0,\ldots,60$.

An entire line contributes zero to all moments used above. For any probe its projections are either constant 61 times or a permutation of the field. The sum of each power from 1 through 8 in this field is zero. This explains why the finite-field fit alone cannot complete the plate.

With $S_k=\sum_i\langle L_i,z\rangle^k$ the two-control pattern yields

$$
 M_k=\alpha_k S_k +4\sum_{r=2,4,\ldots,k-2}\binom kr b^{k-r}S_r S_{k-r},
$$

$$
 \alpha_k=4m(1+b^k)-2[(1+b)^k+(1-b)^k]+2c^k.
$$

To derive this, first include the diagonal $i=j$, expand using the four signs, remove the two pairs of diagonal contributions and add the single-axis paths. The equations are triangular when the four leading coefficients are nonzero.

The program enumerates compatible counts starting with the densest main set, tests $b,c$ up to signs and interchange, and rejects singular coefficients. For a good hypothesis the 330 × 330 fourth-by-fourth flattening of $S_8$ has rank at most $m$. Small rectangular blocks eliminate poor hypotheses quickly. The first full fit on this instance follows 223 nonsingular coefficient tests and gives

$$
 m=151,\quad b=9,\quad c=23,\quad 90902+37\times122=95416.
$$

These values are **outputs** of `platefit.detect`. Construct the even moment matrix on degrees 0, 2 and 4 of the latent vectors, with constant moment $m$. Its kernel times monomials of degrees 0 and 2 gives the even quotient through degree six. Common eigenrows of the quadratic multiplication operators give $L_i L_i^T$ and hence each $L_i$ up to sign. The solver checks the four recovered moments and explicitly expands the 90,902 main paths.

### 3.3 Identify a response law from the spare modules

The inferred 151 modes are eight-dimensional. The main paths are padded by 16 zeros, so their response is independent of the last two command banks. Scan directions in the trim circuits have 24 components. The six publicly supplied spare-module directions are unlabeled, and each has an arbitrary scalar normalization. The task deliberately leaves the wiring diagram open. The following hypothesis class captures a shared nonlinear response without fixing its orders or labels.

Stack the latent rows into $L$. For a single mode or the sum or difference of two modes, write $x$ for the resulting row. Try the identity metric and the inverse of $L^TL$. Given a metric $J$, form

$$
 R_k(x)=\sum_a (x J L_a^T)^k L_a, \qquad k\in\{1,3,5,7,9,11\}.
$$

This is a gradient of an even projection moment, up to a scalar and the metric factor. Odd powers are useful because reversing an individual recovered mode leaves its term unchanged. For the inverse Gram metric, a common scale on $L$ cancels in the inner product, so the whole vector scales uniformly. Permutation and sign choices on $L$ do not affect the projective dictionary generated by single, sum and difference excitations.

For each metric, first screen the three eight-component blocks of a spare separately. Then require agreement with **all six spares**, allowing one scalar shared across the three blocks of each 24-vector. Search yields the inverse Gram metric and orders **3, 5 and 7**. Normalize each resulting 24-vector by its first nonzero component. The reference method uses this model class as a prior. Other feasible explanations may exist. The integer replay is decisive. The unused spares are evidence for the choice of model and are not required in the submitted list.

### 3.4 Use integer residuals to recover 37 additional line pairs

A line whose direction is not orthogonal to a probe contributes a uniform phase histogram. Start with two uniform counts per phase per line pair. Compare the predicted differential autocorrelations with the actual unstepped integers. Excluding ambiguous steps, 5,215 paired frames agree exactly.

The candidate list comes from the response law in Section 3.3. Exclude any direction orthogonal to either member of any of these agreeing frames. Exactly 37 candidates survive. This is an instance-specific filter. Coincident cancellations could invalidate it for other data, so all final traces are rechecked.

There are 6,537 paired probes with exactly one orthogonality hit. For a hit on offset $a$, let $k=z\cdot a$ and let $H$ be the predicted uniform-background histogram. The histogram change is

$$
 T=61(\delta_k+\delta_{-k})-2\mathbf1.
$$

For the first command the lag change is $2(H\star T)+T\star T$, with the opposite sign for the second command. Here $\star$ denotes circular correlation. The histograms are even. Each of the 31 possible folded $k$ values can be tested directly. Every line pair gets 145 to 209 isolated probes.

Use the manufacturing note that a neutral offset has zero third-bank component. The other 16 entries yield 136 upper-triangular products. For each line pair fit these coefficients from $(z\cdot a)^2=k^2$, undo the factor of two on the cross terms, and take a rank-one square root. The sign merely exchanges the two lines. Expand all the paths, finish the six ambiguous step fits, and compare with the original **integer** archive.

## 4. Certify the continuous-band taper

The zero-delay fraction of the recovered plate gives the 78 factors $\rho_{si}$. Set $p_i=g_iw_i/351$. A real projection of any complex field gives a linear lower constraint on the worst magnitude. Start with the nominal taper. At each iteration find violated local peaks on the specified grid and add real projections in their current phase directions. Solve the resulting linear epigraph program and use its active dual multipliers for a short convex combination. The verifier recomputes the lower bound by filling the available amplitude budget in increasing order of the combined cost. It need not trust the LP solver.

For the upper bound apply the linear-interpolation remainder to the complex field before taking its norm. The uniform bound on the second derivative is $\max_s\sum_i p_i\rho_{si}(2\pi d_{si})^2$. Removing an element can only reduce this bound. A budget repair costs at most the normalized residual times the largest gate factor. The public verifier also applies its stated binary64 margins.

The saved solution uses 11 projections. The certified interval under the specified checker is **[0.3053264986844516, 0.3053267000223225]**. Its width is about $2.013\times10^{-7}$, compared with the limit $2\times10^{-6}$. This is a certificate for the submitted calibration. The verifier uses engineering floating-point margins. Formal directed-rounding interval arithmetic is outside this check.
