# Dye recovery under reversing circulation

A pilot plant uses a ring of continuously stirred tanks to study recirculation. A controller metered a known mass of conservative dye over a known duration. Its start log is ambiguous and the split across tanks was lost. Composite jars from the discharge lines survived. Recover the release, check the mass budget and evaluate how the inferred split and recovery change under a small pump calibration error. The data are synthetic.

Write one Python program at `/app/submit.py`. The verifier runs `python -I -B /app/submit.py INPUT_DIR OUTPUT_DIR`. Both directories exist. Read `INPUT_DIR/ring.json` and write only `OUTPUT_DIR/result.json`. The public dataset is under `/app/data`.

## Ring experiment

Time stamps and durations in the file are **minutes**. Use hours for integration. Volumes are in m³, all hydraulic rates in m³/h, dye masses in grams and concentrations in g/m³. At minute zero tank i has fixed water volume `volume[i]` and dye mass `initial[i]`. Tank indices run from 0 to n−1 with arithmetic modulo n. Let M_i be current mass and C_i = M_i / volume[i].

The ordered `phases` cover the run from minute 0. Each applies until its `until` time, when the next one takes over. Stop at the final `until`. Mass is continuous across changes. In a phase, apply all these flows simultaneously. A directed flow F from i to j removes F C_i grams per hour from i and adds that same rate to j.

- If `q` is positive, every tank i sends a flow of α |q| to i+1. When negative the destination is i−1. Zero stops this circulation. The nominal dimensionless calibration factor α is 1.
- Each link i joins i and i+1. Its `mix[i]` is an additional flow in **each** direction on that link, irrespective of the sign of q.
- At tank i a bleed of `drain[i]` goes to waste and is replaced at equal flow by clean water. Measure discharge before dilution. There is no other dye loss.
- Choose a start s from `starts`. During [s, s + width) in minutes, add dye at 60 m_i / width grams per hour in tank i with negligible fluid volume. The real numbers m_i are unknown, nonnegative and sum exactly to `dose`. Zero components are allowed.

## Composite observations and fitting

Each entry of `jars` gives an ID, minutes a and b, a list of unique tank indices `ports`, the measured concentration `c` and its positive uncertainty scale `sigma`. The prediction is the flow-weighted concentration in the combined bleed from those ports over [a,b). For the numerator, integrate the sum of drain[i] × C_i over the selected ports in hours. Divide by the integral of the sum of their drain rates over the **same** interval. A jar can span phase changes, overlap another jar or include a period with no flow. Its total sampled volume is positive. Sampling has no effect on dynamics. Baseline-corrected readings may be negative.

For each candidate start at α = 1, minimize χ² = sum over jars of ((prediction − c)/sigma)² subject to the split constraints. Use the printed observations without clipping or further weighting. Select the start with smallest minimized χ². Report predictions and the final tank inventory and cumulative grams lost through **each** drain for the selected fit. The drain totals cover the entire experiment, including times outside the sampling windows.

For the selected start, compute derivatives with respect to α at 1 of the minimized χ², fitted split, final tank masses and cumulative drain masses. **Refit the split** as α changes, holding the start, readings, initial masses, dose and all other data fixed. Only the circulation term scales with α. These derivatives are per unit change of α. Numerical or analytic methods are acceptable. The winning start and optimal splits are unique. At the winner the set of positive components stays constant in a neighborhood of 1.

## Result

Use exactly these fields. Replace placeholders with values. Each vector has n entries in tank index order. Keys of `profile` are ordinary decimal strings without leading zeros, one per candidate. Include each jar ID once. Map order is immaterial.

    {
      "profile": {"<start>": <minimum chi-square at that start>},
      "release": {"start": <winning minute as JSON integer>, "grams": [<m_i>, ...]},
      "predicted": {"<jar ID>": <fitted concentration>},
      "balance": {"tank": [<M_i at end>, ...], "drain": [<grams discharged through i>, ...]},
      "slope": {"chi2": <derivative>, "grams": [<derivatives>, ...],
                "tank": [<derivatives>, ...], "drain": [<derivatives>, ...]}
    }

The winning minute must match exactly. All other numerical outputs must be finite JSON numbers with absolute error ≤ 1e−6 + 1e−6 × |reference|. Do not round intermediate results.

## Bounds and execution

There are 4–7 tanks, 4–8 distinct candidate starts, 6–10 phases and 20–55 jars. Times and durations are integers between 0 and 600, with positive durations. All releases and windows fit inside the run. Volumes are 10–40, initial masses 0–2, dose 30–60, |q| ≤ 25, mixing rates 0–5, drains 0–10 and uncertainty scales 0.001–0.01. All inputs, including order of jars and candidates, may vary.

Only the regular file `/app/submit.py` transfers to the offline verifier. Use Python 3.12 with the standard library, NumPy 2.3.5 or SciPy 1.17.0. Use no other data or network. Leave inputs unchanged, exit with status 0 within 30 seconds per dataset and write one regular UTF-8 `result.json` of at most 1 MiB with unique keys. Each dataset is evaluated in a fresh process. Binary reward requires every section to pass on the public and all unseen datasets.
