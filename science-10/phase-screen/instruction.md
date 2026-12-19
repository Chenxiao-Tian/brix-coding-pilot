# Wavefront recovery from phase diversity

A laboratory images a point source through a segmented phase corrector. A series of calibration exposures uses known diversity screens to make phase errors observable. Some detector samples are unavailable, and electronics introduce correlated noise across exposures. Use these synthetic readings to recover the residual wavefront and predict the intensity in a separate science exposure. Assess how repeating the fit with small additional read noise would affect the inferred parameters and the predicted image, including the leading nonlinear bias.

Write one Python program at `/app/submit.py`. The verifier runs `python -I -B /app/submit.py INPUT_DIR OUTPUT_DIR`. Both directories exist. Read `INPUT_DIR/optics.json` and write only `OUTPUT_DIR/result.json`. The public dataset is under `/app/data`.

## Diffraction model

The real N by N array `amplitude` gives the nonnegative pupil field amplitude A. Its sum is positive. Each of the p arrays in `modes` is a phase map M_j in radians per unit coefficient at the reference wavelength. In an exposure with phase map D from `diversity`, the phase at this wavelength is

    P = D + sum_j a_j M_j.

The unknown coefficients a are common to every exposure. For each [q,w] pair in the exposure's `band`, q is the reference wavelength divided by the channel wavelength and w is a positive intensity fraction. Weights sum to one. Each spectral image has already been registered in diffraction units, so the frequency indices are common to all channels. At signed row and column frequencies [v,u] use

    E_q(v,u) = sum_{r,c} A[r,c] exp(i q P[r,c] − 2πi (v r + u c)/N) / sum_{r,c} A[r,c]
    I(v,u) = sum_{[q,w]} w |E_q(v,u)|².

Pupil row r and column c each run from 0 through N−1 in file order. Frequencies are periodic modulo N and [0,0] denotes zero frequency.

## Inverse fit

There are F calibration `frames`. Each entry of a frame's `pixels` is [v,u,reading,sigma,loads]. Use these entries only, concatenating in frame order and then pixel order. The prediction for a reading in frame f is g_f I(v,u) + b_f. Fit one real gain and one real offset per frame. All parameters are unconstrained. Form the parameter vector x by concatenating a, all gains in frame order, then all offsets in frame order. Write μ(x) for the vector of predictions and y for the readings.

Stack the `loads` vectors as rows of L, with h columns shared across the entire experiment. The covariance C is diag(sigma²) + L Lᵀ. Negative readings are valid. The prior center m has zero phase coefficients, unit gains and zero offsets. The positive `scales` vector s is in x order. Use the cost

    J(x;y) = ½ (μ(x) − y)ᵀ C⁻¹ (μ(x) − y) + ½ sum_j ((x_j − m_j)/s_j)².

Select the local minimum x* connected continuously to m as the data move along the straight line from μ(m) to y. This branch exists with positive definite Hessian throughout. This specifies which solution to report. You may use any numerical method.

At the observed data define the profile cost as the minimum of J over all gains and offsets for fixed a. Report its exact p by p Hessian with respect to a at the fitted coefficients, including terms from residuals and reoptimization of photometry. The `science` exposure supplies its own diversity, band and list of frequency pairs `bins`. Predict the intensities S(a) there in listed order, with unit gain and zero offset. Science pixels do not enter the fit.

## Noise propagation

Form z by concatenating x* and S at the fitted coefficients. For an additive data change tη, refit **all** components of x on the smooth local branch through x*, then recompute the science intensities. Denote the resulting vector by z(t,η). Keep C, the prior and every other input fixed. Let V(η) and B(η) be its first and second derivatives with respect to the real scalar t at zero.

For mean-zero Gaussian η with covariance C, compute

    covariance = expectation of V(η) V(η)ᵀ
    bias       = ½ expectation of B(η).

These are the coefficients of t² in the small-noise covariance and mean shift. Evaluate the expectations of these derivatives to the required accuracy. They concern fluctuations about the **observed** fit. In particular, the prior is fixed and there is no additional independent noise on science pixels. Also report a response matrix with one row per science bin. Column j contains the science components of V evaluated for the deterministic perturbation η equal to column j of L.

## Result

Use exactly these fields, replacing placeholders with values. All vectors are flat arrays. Each matrix is a list of complete rows, including both triangles for symmetric matrices. Use the indicated parameter, science bin and noise column orders.

    {
      "fit": {"parameters": <x*>, "cost": <J at x*>},
      "science": {"intensity": <S>, "response": <science response matrix>},
      "profile": <profile Hessian>,
      "covariance": <covariance matrix in z order>,
      "bias": <bias vector in z order>
    }

All numerical outputs must be finite JSON numbers with absolute error ≤ 1e−6 + 1e−6 × |reference|. Do not round intermediate results.

## Bounds and execution

N is 7–12, p is 4–8, F is 3–6 and h is 1–5. Each frame has 12–40 readings. There are 1–3 channels per exposure and 5–12 science bins. Amplitudes are at most 1. Absolute phase map entries in modes and diversity are at most 10. Channel ratios are 0.7–1.3. Readings have magnitude at most 2, sigma is 0.003–0.008, loads have magnitude at most 0.005 and prior scales are 0.01–0.4. Inputs and orderings may vary. Columns of L may be dependent.

Only the regular file `/app/submit.py` transfers to the offline verifier. Use Python 3.12 with the standard library, NumPy 2.3.5 or SciPy 1.17.0. Use no other data or network. Leave inputs unchanged, exit with status 0 within 30 seconds per dataset and write one regular UTF-8 `result.json` of at most 1 MiB with unique keys. Each dataset is evaluated in a fresh process. Binary reward requires every section to pass on the public and all unseen datasets.
