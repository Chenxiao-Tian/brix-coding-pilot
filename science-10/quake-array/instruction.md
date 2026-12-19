# Relocate an aftershock from reused phase picks

A temporary seismic array has reported absolute and differential phase arrivals. Several rows reuse the same original timestamp. A single bad timestamp could therefore contaminate many rows, even ones with opposite signs. Estimate where a new event occurred and quantify the uncertainty in fresh arrival predictions. Use the synthetic experiment specified here.

Write a self-contained program at `/app/submit.py`. The verifier runs `python -I -B /app/submit.py INPUT_DIR OUTPUT_DIR` with existing directories. Read `INPUT_DIR/array.json` and write only `OUTPUT_DIR/result.json`. An example input is under `/app/data`.

## Physical and measurement model

Use km, seconds and days. The coordinates are Cartesian with depth positive down. Times are residuals relative to each event's own nominal origin, so differences across events require no extra conversion. All map keys are identifiers. Do not rely on map order.

- `events` gives a known position `xyz` for every calibrator. The one null position belongs to the target. Its location is one of the points in `cells`. The `day` is the fixed epoch for clock drift, independent of the origin correction.
- Choose a common velocity model from `models`. The straight-ray travel time for phase P or S is the Euclidean distance from event to station divided by that phase's speed in km/s.
- Each event e has its own unknown origin correction u_e in seconds. Use independent flat priors of density 1 on the real line in these units. Each station s has a zero-mean bivariate Gaussian clock (a_s,b_s) with marginal standard deviations `offset_sd` and `drift_sd` and correlation `rho`. The clock correction at day d is a_s + d b_s. Clocks of different stations are independent.
- For each primitive pick p from event e at station s, define T_p = travel time + u_e + a_s + day_e b_s + ε_p. Each ε_p is independent centered Gaussian with variance equal to that pick's `sd` squared. In slip state p, add `slip_sd` squared to that one variance. Slip state `none` leaves all variances unchanged. A slip is shared by all references to that pick. It is integrated as random error, never fitted as a free bias.
- For each entry in `rows`, its observed `value` equals T_plus − T_minus + η. A null minus means subtract zero. Each η is independent centered Gaussian with that row's `sd` as standard deviation. Even duplicate or reversed rows have independent η. All families of noises and clocks are mutually independent.
- The three discrete choices are independent a priori. Normalize the positive `weight` values separately over cells, over velocity models, and over slip states. The slip weight is that pick's `weight` or the top-level `none_weight` for `none`.

## Inference

Use the complete finite distribution over (cell, model, slip). Integrate over picks, clocks **and** origin corrections. Include the normalizing constants. To fix the evidence convention, for a discrete triple let r be the observations minus predicted travel-time combinations. Let X map the vector of origin corrections to rows using the same plus/minus signs. V is the observation covariance after integrating the clocks and all measurement errors at fixed origins. The likelihood is

    L = integral over all u of Normal_n(r | X u, V) du

where n is the number of rows and the Gaussian is a normalized n-dimensional density. Compute Z = sum of prior mass times L over all triples. Use the natural logarithm. The origin design always has full column rank. The relative ranking of the top two joint posterior masses is unambiguous.

Each entry in `forecasts` asks about a **fresh** reading of the target at the given station and phase, at the target's day. It shares the existing station clock and target origin but adds a new independent Gaussian noise with standard deviation `sd`, no slip and no row noise. For each reading report its full posterior predictive mean, standard deviation and probability of strictly exceeding `threshold`. Average conditional Gaussian tail probabilities across the posterior. Include within-component and between-component uncertainty in all reported standard deviations.

## Output

Return exactly the following five objects. Angle brackets are placeholders. All maps must cover every indicated ID, including negligible posterior masses. Coordinate order is x, y, z. Use population covariance.

    {
      "joint": {"cell": "<ID>", "model": "<ID>", "slip": "<pick ID or none>",
                "mass": <largest joint posterior mass>, "log_z": <log Z>},
      "marginals": {"cells": {"<cell ID>": <probability>},
                    "models": {"<model ID>": <probability>},
                    "slips": {"none": <probability>, "<pick ID>": <probability>}},
      "location": {"mean": [<x>, <y>, <z>], "cov": <3 by 3 nested array>},
      "origins": {"<event ID>": [<mean>, <standard deviation>]},
      "forecasts": {"<forecast ID>": [<mean>, <standard deviation>, <exceedance probability>]}
    }

Select the three IDs in `joint` together at the joint posterior maximum. Use the full posterior for every other estimate. All numeric results must be finite JSON numbers with absolute error at most 1e-6 + 1e-6 × |reference|. Keys, identifiers and array shapes must match exactly.

## Limits

Inputs may vary in geometry, priors, event epochs (including coincident days), phases, observations, row sharing and order. Across public and unseen inputs there are 3–5 events, 7–12 stations, 35–110 picks, 85–210 rows, 200–750 cells, 4–6 models and up to 12 forecasts. Standard deviations are positive and |rho| < 1. No pick ID is `none`.

Only the regular file `/app/submit.py` transfers to the offline verifier. Use Python 3.12 with the standard library, NumPy 2.3.5 or SciPy 1.17.0. No external data or network. Leave inputs unchanged and exit successfully within 30 seconds per dataset. Write one regular UTF-8 result file of at most 1 MiB with unique keys. Each dataset runs in a fresh process. Reward is binary and requires every section on the public and all unseen inputs to pass.
