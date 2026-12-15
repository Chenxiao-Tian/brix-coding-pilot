# Thermal Weave | Recover a heat spreader and certify its cooling layout

A prototype heat spreader is represented by a square thermal network. The perimeter recorder has lost most channel labels. Only high-precision heat-flow statistics from a virtual calibration survive. Recover the recorder crosstalk, wiring, gains and every thermal conductance. Use the reconstructed device to place 36 cooling links under a routing quota, certify the best worst-case steady performance, then compute its periodic response and sensitivity under a switched workload.

This is a deterministic, synthetic engineering experiment. The four read-only inputs are `/app/data/plate.json`, `/app/data/covariance.txt`, `/app/data/dither.txt` and `/app/data/bath.txt`. Work in `/app/work`, creating it if needed. Write only the graded file `/app/output/result.json` in the output directory. No network or other data are needed. All indices start at zero except the explicitly numbered sample ticks. Use SI units throughout with temperature rise in kelvin. All tolerances are absolute. Every check must pass for reward 1, otherwise reward 0.

## 1. Calibration

The n by n internal nodes have n=24. Rows run top to bottom, columns left to right. Node (i,j) has number 24i+j. Adjacent nodes are joined horizontally and vertically. Each outward edge from a perimeter node is a separate leg ending at a temperature-controlled port. A corner has two legs. Each of the 576 internal nodes additionally has a separate link of conductance `ground` = 0.03 W/K to one common isothermal bath. There are no other links, sinks or sources during calibration. In the main experiment the bath floats. Its temperature is unknown and the total heat flow into it must vanish.

Each horizontal or vertical conductance, including each port leg, is an integer from 2 to 31 W/K inclusive. Store H as 24 rows by 25 columns, V as 25 rows by 24 columns. H[i][j] is the edge from (i,j-1) to (i,j), including the left leg at j=0 and right leg at j=24. V[i][j] is the edge from (i-1,j) to (i,j), including the top leg at i=0 and bottom leg at i=24. Coordinates outside the square refer only to the corresponding port. In physical port order the legs are

- 0 to 23 across the top from left to right,
- 24 to 47 down the right from top to bottom,
- 48 to 71 across the bottom from right to left,
- 72 to 95 up the left from bottom to top.

At each corner the first leg in its consecutive clockwise pair has strictly smaller conductance than the second. The four ordered pairs are (23,24), (47,48), (71,72), (95,0).

For given port temperatures solve steady heat balance at each internal node u. Sum g_uv (T_u - T_v) over its neighbors including the bath and set the sum to zero. Impose the same balance at the floating bath. The physical 96 by 96 matrix D for this floating bath maps the port temperature vector to port heat flows, measured **into** the spreader. Thus the flow on a leg is g (T_port - T_adjacent).

The array port is a permutation mapping recorder channel a to physical port port[a]. The two entries of `ports_1_2` are the channel numbers connected to physical ports 1 and 2 respectively. Define L[a,b]=D[port[a],port[b]]. The centered input temperature ensemble has diagonal covariance P in recorder order, with P[a,a]=variance_code[a]/100 in K². There is additive independent heat-flow noise before amplification, with common variance noise/1000 in W². The integer noise code is between 100 and 900. Amplifier G is diagonal, G[a,a]=gain[a]/1000, with integer gain codes from 750 to 1250 and gain[0]=1000.

The pre-crosstalk population covariance in W² is

    C = G (L P L^T + (noise/1000) I) G .

### Recorder electronics

The amplified signals pass through a fixed 96 by 96 crosstalk matrix S before digitization. Recover its integer code matrix Q, where S = Q/10000. Entry Q[r][a] describes the contribution of amplifier channel a to digitizer output r. Every diagonal code is 10001. Off-diagonal codes are signed integers from -96 to 96 inclusive. The permutation `port`, `ports_1_2`, `variance_code` and `gain` all refer to the **amplifier channels**, before crosstalk. There is no additional output noise.

### Main archive

Round each entry of this population covariance to 84 places after the decimal point to obtain C84. The stored population covariance in digitizer order is

    Y = round_94(S C84 S^T).

Both rounding operations use nearest with ties to even. The multiplication between them is exact. Row r of `covariance.txt` gives Y[r,r] through Y[r,95], in order, separated by spaces, with 94 digits after the decimal point. The other triangle follows by symmetry. There is no sampling error. Preserve the supplied digits.

### Dither archive

Three banks of 32 adjacent amplifier channels have indices

    I_b[t] = 32b + t,    b = 0, 1, 2,    t = 0, ..., 31.

In each of six separate measurements, one bank b receives independent, zero-mean test signals after amplification and before crosstalk. These signals are independent of all existing signals and noise. Only the selected bank is driven. In the second setting each consecutive group of four channels shares one variance setting. All test signals remain mutually independent. The variance applied to its local channel t under setting u is

    u = 0     1 × 10^(-4) W²,
    u = 1     (33 + floor(t/4)) × 10^(-4) W².

Each observation is the **increase** in population covariance relative to the undriven recorder, expressed as an exact signed integer in units of 10^(-12) W². The diagonal changes are unavailable. For each pair r < s, the true signed count is

    N_bu(r,s) = sum_{t=0}^{31} h_u(t) Q[r][32b+t] Q[s][32b+t],
    h_0(t) = 1,    h_1(t) = 33 + floor(t/4).

Only the low 12 bits are available. Each counter starts at zero for its measurement, wraps without saturating and records no carry or sign. The stored word d_bu(r,s) is the least nonnegative residue of N_bu(r,s) modulo 4096, also for negative counts.

The 4,560 rows of `dither.txt` list all pairs 0 ≤ r < s < 96 in lexicographic order. Each row contains eight space-separated integers in the following order.

    r  s  d_00  d_01  d_10  d_11  d_20  d_21

All 27,360 dither words must match exactly after wrapping. The verifier uses the submitted electronics to recover the symmetric 84-place C84 consistent with Y. Every entry of the independently recomputed C from the submitted network, permutation, gains and noise code must differ from C84 by at most 10^(-70) W².

### Clamped bath measurement

A separate auxiliary run clamps the bath to zero temperature rise and sets all 96 port temperatures to a 1 K rise. Solve for the steady internal temperatures with the same physical links. Let a be the physical port flows into the plate in W. Let v be the amplifier-order vector v[i] = a[port[i]]. The digitizer records the noiseless means S G v in W. No dither is applied. The single line in `bath.txt` contains these 96 values in output order, separated by spaces and rounded to 84 decimal places, nearest with ties to even. The verifier recomputes the readings independently and allows at most 1e-70 W absolute error per entry. This auxiliary boundary condition applies only to this measurement.

## 2. Robust placement and proof

During service all 96 ports and the bath have zero temperature rise. Let K be the 576 by 576 grounded thermal matrix from H and V including exactly one `ground` W/K link to the bath at each internal node. Each interior edge contributes g (e_i-e_j)(e_i-e_j)^T, and each exterior leg contributes g e_i e_i^T at the adjacent node. Here e_i is a node coordinate vector.

For group g choose exactly one of the two nodes `sites[g]` to receive a link to ambient. Choice x_g=0 means the first node and x_g=1 the second. Exactly 18 of the 36 choices must equal 1. Write E_i=e_i e_i^T and c=`link` in W/K. Define also the interpolated link matrix for real z in [0,1]^36,

    R(z) = c sum_g ((1-z_g) E_sites[g][0] + z_g E_sites[g][1]),
    A(z) = K + R(z).

For each of four steady heat inputs b_s (column form of row s of `loads`, in W), the performance measure is thermal compliance in mW K,

    f_s(x) = 1000 b_s^T A(x)^(-1) b_s .

Use the **unscaled** load rows here. Minimize F(x)=max_s f_s(x) over all quota-feasible choices. Submit a choice, all four f values in file order to within 2e-7, and a covering proof with at most 2,000 terminal leaves including nulls. You may use any optimization method. The proof must use this representation.

- A branch is [g,left,right]. The integer group g from 0 through 35 must be unfixed on its path. The left child fixes x_g=0, the right child fixes x_g=1. Both children must be present. The root covers all feasible choices.
- A terminal whose path cannot meet the quota must be JSON null. Every other terminal is an object with exactly the two keys `z` and `w`. The vector z has 36 components in [0,1]. It need not match the path or satisfy the quota. The four scenario weights w are in [0,1] and sum to 1 within 1e-8. The grader normalizes w to sum to 1.
- For a non-null terminal, set U_s=A(z)^(-1)b_s. The grader computes the minimum over **all binary completions x on that path satisfying the quota** of

      1000 sum_s w_s (2 b_s^T U_s - U_s^T A(x) U_s).

  This is a lower bound on the minimum of F over that path. For every such leaf the submitted layout's independently recomputed F minus this lower bound must be at most 2e-7. No stored optimal choice is required.

## 3. Periodic duty cycle and derivatives

Use the same binary choice x. Now normalize each load row to p_s=b_s/sum_i b_s[i]. The heat capacities in `capacity` are J/K in node order. Let M be their diagonal matrix. Stages s=0,1,2,3 repeat indefinitely in this order. Each stage lasts quanta[s] times `period_step` seconds. During stage s,

    M dT/dt = watts[s] p_s - (K + flow[s] R(x)) T .

Here flow[s] is a dimensionless multiplier on cooling links only. Temperature is continuous at switches. Use the periodic solution, T(0)=T(3 seconds), with stage 0 beginning at time zero. Use the continuous-time dynamics even between sample ticks.

1. For each of the four stage ends return the full temperature vector T_s in node order. Return the hottest sample [k,node,value] over all 576 nodes and the 40 ticks at times k times `period_step`, k=1,...,40. Choose the lexicographically first (k,node) whose temperature is within 1e-10 K of the maximum and report its value. The two indices must be exact.
2. Return the scalar sensor reading J, the average of the four **next** load patterns applied to the preceding stage-end temperatures,

       J = (1/4) sum_s p_((s+1) mod 4)^T T_s .

3. Compute all 1,200 partial derivatives of J with respect to individual H and V conductances, including every exterior leg. For differentiation, vary one conductance continuously in W/K across all stages while fixing the design bits, heat capacities, input profiles and other conductances. Include the dependence of the periodic initial condition on that parameter. Do not refit the calibration. The derivative unit is K²/W.

The tolerance for every temperature and the sensor is 1e-9 K. Each gradient entry has tolerance 1e-11 K²/W.

## Submission contract

Submit one UTF-8 JSON object of at most 2 MiB. Duplicate keys, booleans, nonfinite values and extra keys are forbidden. Integer codes, choices and indices must be JSON integers. Numerical arrays follow row-major nested shape in the stated order. Use exactly these eight top-level keys.

| Key | Required content |
| --- | --- |
| electronics | Q, shape [96,96], integer codes |
| horizontal | H, shape [24,25] |
| vertical | V, shape [25,24] |
| port | 96 integer channel-to-port assignments |
| gain | 96 integer amplifier codes in recorder order |
| noise | integer variance code |
| design | exactly choice [36], loss [4], tree as defined above |
| cycle | exactly ends [4,576], peak [3], sensor scalar, gh [24,25], gv [25,24] |

The arrays gh and gv are the derivatives in the same order as H and V. Do not round intermediate results to the reporting tolerances.
