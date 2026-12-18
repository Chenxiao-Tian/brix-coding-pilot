# A doublet in a drifting spectrograph

Two nearby emission lines are recorded alongside a reference comb. The team wants the change in their separation, in picometres (pm). A common shift in one exposure, a tilt of the wavelength scale, and repeated use of the same certified standards all correlate errors. Fit the instrument using only reference lines, test transfer to withheld exposures, and propagate calibration uncertainty to the line separation. All observations in this exercise are synthetic.

Write a self-contained Python program at `/app/submit.py`. It will be called as

```
python /app/submit.py INPUT_DIR OUTPUT_DIR
```

Read only the supplied input data and write one UTF-8 file `OUTPUT_DIR/result.json` in the provided empty directory. Use Python's standard library, NumPy and/or SciPy. The example input is in `/app/data`. The same program must handle unseen datasets in the format below, offline, within 30 seconds per dataset.

## Data and physical model

Join the three comma-separated tables by their string IDs. Row order carries no information.

* `exposures.csv` gives unique `exposure_id`, its `night_id` and `temperature_c`.
* `lines.csv` gives unique `line_id`, its `role` (`ref`, `A` or `B`), `nominal_nm` and `certificate_sd_pm`. Exactly one line has each of the roles A and B. Both have zero certificate error.
* `peaks.csv` gives `exposure_id,line_id,observed_nm,centroid_sd_pm,flag`. Keep only `flag=ok`. Exclude all other rows before numeric processing, even if a value is present. An excluded row may have a blank centroid or uncertainty. A line may be missing in some exposures. Each exposure-line pair occurs at most once.
* `instrument.json` supplies the constants below. Treat all variances as known. Do not estimate a residual scale.

For each retained row, use the tabulated nominal wavelength to form

```
x = (nominal_nm - center_nm) / scale_nm
t = (temperature_c - center_c) / scale_c
f = [1, x, x*x, t, x*t]
y = 1000 * (observed_nm - nominal_nm)
```

The measurement model in pm is

```
y = f @ beta + delta_role + n_night + a_exposure + x*b_exposure + c_line + epsilon
```

Here beta has five unknown fixed coefficients in the stated order. The shifts delta_A and delta_B are unknown constants. Set delta_ref to zero. All random terms are zero-mean Gaussian, independent except for sharing the *same draw* for each repeated ID and the within-exposure covariance below.

* Each night has one offset n with standard deviation `night_sd_pm`.
* Each exposure has a pair (a,b) with 2 by 2 covariance `exposure_cov_pm2` in that order. It can have nonzero off-diagonal elements.
* Each reference line has one certificate error c across **all** nights with its stated standard deviation. For A and B take c=0.
* Each retained observation has its own independent epsilon with standard deviation `centroid_sd_pm`.

Use the resulting marginal covariance V, in pm squared, throughout.

## Estimation and validation

1. Fit beta by generalized least squares (GLS) on all retained reference rows. Report its coefficient estimates and marginal standard errors (square roots of diagonal entries of the GLS coefficient covariance).
2. For each exposure in turn, hold out all its retained references H. Fit on the remaining retained references R only. Predict the held-out values using the best linear unbiased predictor (universal kriging) with training set R. Use the full prediction-error covariance S including uncertainty in the fitted trend. Report the **unreduced** joint score `r.T @ inv(S) @ r`, where r is observed minus predicted on H. Keep the original covariance across training and held-out rows, including shared certificate errors. Hold out one exposure at a time, even if several share a night.
3. Now use all retained references as R and all retained A and B observations together as H. Predict the instrument contribution to H with both shifts set to zero. Fit the two constant shifts by GLS to the resulting residual vector r, using S and two role-indicator columns ordered A then B. Keep all off-diagonal terms. Report their full 2 by 2 coefficient covariance. Report the estimated change in separation, delta_B minus delta_A, its standard error and its two-sided normal 95% interval using multiplier 1.959963984540054. Classify as `wider` if the lower bound is positive, `narrower` if the upper bound is negative, or `unresolved` otherwise. Use unrounded values.

For clarity, if F denotes the matrix of f rows, the predictor for any R,H split is `L @ y_R` where L minimizes the prediction-error covariance subject to `L @ F_R = F_H`. Use S equal to the covariance of the random part of `y_H - L @ y_R`, including measurement noise on H. No target data enter the estimate of beta in step 1 or the training folds in step 2.

## Required result

Return a JSON object with exactly these sections and fields. The comments here describe types and are not part of the file.

```text
{
  "audit": {
    "excluded": count of present peak rows discarded by flag,
    "retained": {"ref": count, "A": count, "B": count}
  },
  "calibration": {"beta_pm": length-5 vector, "se_pm": length-5 vector},
  "validation": {exposure_id: joint score for that exposure, ...},
  "shifts": {"estimate_pm": [A, B], "cov_pm2": [[AA, AB], [BA, BB]]},
  "separation": {
    "change_pm": number, "se_pm": number,
    "ci95_pm": [lower, upper], "decision": string
  }
}
```

Use JSON arrays for vectors and matrices, exact integers for counts, and finite numbers for estimates. Object key order is immaterial. Numeric results must satisfy Python's `math.isclose` with absolute tolerance 1e-6 and relative tolerance 1e-7. Do not round before writing.

Datasets can vary in IDs, row order, calibration constants, flags, temperatures, error scales, correlations, line locations and true shifts. Expect 6–18 exposures on 2–6 nights, 6–14 reference lines, positive scales and positive centroid uncertainties on retained rows. All covariance matrices used for fitting are positive definite. Every exposure has at least one retained reference, the reference design has full column rank in every training split, and both targets are represented. No external calibration files are needed.

## Execution contract

Only the regular file `/app/submit.py` transfers to the offline verifier. The command uses Python 3.12 in isolated mode (`-I -B`), NumPy 2.3.5 and SciPy 1.17.0. Use the two arguments for all input and output paths. Leave the inputs unchanged, exit with status 0 and write a single regular UTF-8 `result.json` of at most 1 MiB with unique object keys. Each dataset is evaluated in a new process. Reward is binary and requires every section on every dataset to pass.
