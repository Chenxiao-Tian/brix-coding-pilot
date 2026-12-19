# Does temporary shade cool the street?

A consortium randomized retractable shade canopies in matched pairs of street segments. Each pair has sites A and B. Exactly one received shade during the post period. The planning office reports a large drop using all raw records. Audit the logger export, estimate the effect on midday air temperature and assess how strongly the **actual restricted randomization** supports a cooling effect. This is a synthetic field study. Treat the observation mask as assignment-independent and fixed under every sharp null.

Create a self-contained Python program at `/app/submit.py`. We run `python /app/submit.py INPUT_DIR OUTPUT_DIR` once per dataset. Both directories exist. Read the three input files there, and write just `OUTPUT_DIR/result.json`. The public dataset is in `/app/data`. Use no network or other data. Python's standard library, NumPy and SciPy are available. Each invocation must finish within 30 seconds.

## Data and audit

- `design.json` gives two disjoint lists of local ISO dates (`pre`, `post`), local target hours (`hours`, integer hours at minute and second 00), `min_hours`, `min_days`, a map `quota_a` giving how many A sites must receive shade in each district, and `balance_limit`.
- `pairs.csv` has one row per pair. `pair` is a unique string, `district` a stratum, `treated` either A or B, `weight` a positive integer pedestrian count, `gap` the signed A-minus-B baseline greenness index (integer), and `offset_min` the fixed minutes to **add** to UTC for both sites. No daylight saving changes occur.
- `readings.csv` has columns `pair,site,utc,revision,flag,temp_centi`. Site is A or B. For each (pair, site, UTC instant) keep **only** the highest integer revision, even if invalid. Revisions for a key are distinct and may arrive out of order. Timestamps have format YYYY-MM-DDTHH:MM:SSZ. Keep a winner only if its flag is OK, its temperature in integer hundredths of a degree Celsius is in [1000, 5500] inclusive, and its local timestamp is exactly a requested date and target hour. Other flags can have blank temperatures. Count rows before any matching.
- Within a pair and local day use only target hours where **both** sites have a kept reading. Retain the day if at least `min_hours` such hours exist. Count retained days separately for each pair and period, including pairs subsequently excluded. Include a pair in the estimator if both counts reach `min_days`. Do not impute.

## Analysis

For each retained day take the arithmetic mean of A minus B temperature across the common hours, in degrees Celsius. Average these daily differences with **equal day weights** within each period. Let D_i be the post mean minus the pre mean. Encode observed assignment as s_i = +1 for A treated and -1 for B treated. The pair effect is d_i = s_i D_i. The primary estimate is the pedestrian-weighted mean of d_i among included pairs. Also give the unweighted mean and the weighted estimate after omitting each included pair separately. Negative means cooling.

The field team drew uniformly from all full sign vectors z satisfying both rules below. Keep **all** original pairs in this draw, including excluded pairs. Count distinct full assignments even when they agree on every included pair.

1. The number of +1 signs in each district equals its quota.
2. The absolute value of the sum of z_i times gap_i over all pairs is at most `balance_limit`.

Test sharp constant additive effects t (degrees Celsius on the treated site's post readings). For each candidate t, subtract the hypothesized effect of the observed treatment first. Define

    S(z,t) = sum over included pairs of weight_i * z_i * (D_i - s_i * t).

Report the **lower-tail** p-value at zero, counting S(z,0) <= S(s,0), and the two-sided p-value at zero, counting |S(z,0)| >= |S(s,0)|. Divide each inclusive count by the full number of permitted assignments, with no corrections. Invert the two-sided test on the grid t = k/10 for every integer k from -20 through 20. Return every k with two-sided p-value **strictly greater than** 0.05 in ascending order. Use exact comparisons, including ties. Rational arithmetic or clearing denominators can help.

## Required JSON

Use exactly these keys. Angle brackets describe values or dynamic keys and are not literal. Maps keyed by pair ID have one entry for every pair in the indicated set.

    {
      "audit": {
        "raw_rows": <integer>, "winning_rows": <integer>, "kept_rows": <integer>,
        "days": {"<each original pair>": [<pre count>, <post count>]},
        "excluded": [<excluded pair IDs in lexicographic order>]
      },
      "effects": {
        "pair_c": {"<each included pair>": <d_i>},
        "weighted_c": <primary estimate>, "unweighted_c": <unweighted estimate>,
        "omit_c": {"<each included pair>": <estimate omitting that pair>}
      },
      "randomization": {
        "assignments": <integer>, "p_cooling": <lower-tail p-value>,
        "p_two_sided": <two-sided p-value>, "accepted_k": [<integers>]
      }
    }

Winning rows count distinct keys before flag, range or time filters. Kept rows count all winners passing those filters, including unmatched site readings. Return JSON integers for counts and grid indices, finite numbers for other numerical results. Numerical tolerance is 1e-6 absolute or 1e-7 relative. All sections must pass on public and unseen datasets with the same schema. These can vary row order, values, revisions, IDs, assignments, design thresholds, dates and missingness. Expect 6–16 pairs, at least two included, 3–10 dates per period, 2–6 distinct target hours, valid thresholds, at most 10,000 reading rows and a permitted observed assignment. Integer weights are at most 10,000. No assumptions about quota symmetry or contiguity of accepted grid points are needed.

## Execution contract

Only the regular file `/app/submit.py` transfers to the offline verifier. The command uses Python 3.12 in isolated mode (`-I -B`), NumPy 2.3.5 and SciPy 1.17.0. Use the two arguments for all input and output paths. Leave the inputs unchanged, exit with status 0 and write a single regular UTF-8 `result.json` of at most 1 MiB with unique object keys. Each dataset is evaluated in a new process. Reward is binary and requires every section on every dataset to pass.
