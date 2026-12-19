# The eclipse train in the observing gaps

A synthetic eclipsing binary alternates between two eclipse shapes. Its timing residuals persist from one interval to the next. A coarse tracker retained an event count and a coverage tally, but lost the timestamps. The science instrument kept a gappy binary light curve. Reconstruct the timing train, quantify ambiguity between candidate spacings and forecast the start of the next eclipse.

Build one Python program at `/app/submit.py`. For each dataset run as `python -I -B /app/submit.py INPUT_DIR OUTPUT_DIR`, read `INPUT_DIR/survey.json` and write `OUTPUT_DIR/result.json`. The directories already exist. The public input is under `/app/data`. All times and array offsets are zero-based integers.

## Latent train and tracker data

A candidate consists of one alias a, an initial phase h in {0,1} and K = `events` start times s[0] through s[K−1]. The first start indexes `start_weights`. For each j from 1 through K−1 define the jitter

    d[j] = s[j] − s[j−1] − a.period.

Every jitter must be in (−1, 0, +1), in that order for row and column indexing. The prior mass in integer units is

    W = a.weight × phase_weights[h] × start_weights[s[0]]
        × a.initial[d[1]+1]
        × product over j = 2,...,K−1 of a.transition[d[j−1]+1][d[j]+1].

All initial jitter vectors and transition rows sum to 6. A zero factor rules out the train. There is no jitter before the first interval. Use alias-specific weights **before** conditioning on tracker information. Do not normalize within an alias.

Event j occupies the ticks starting at s[j] with successive entries of `a.profiles[(h+j) mod 2]`. Profiles always fit between consecutive starts. A train is admissible if every occupied tick is within the survey, the final **start** is in the inclusive `end_gate`, and exactly `confirmed` events each have at least two occupied ticks with `coverage` equal to '1'. The coverage bitmap belongs to the tracker. Its ticks count even when science data are missing. All K events are modeled, including those in gaps. There are no other survey events or implicit boundary penalties.

## Science likelihood and forecasting

The N-character `photometry` string uses '1' for a dim detection, '0' for no detection and '.' for missing. At tick t use p equal to the active profile entry if occupied, otherwise `baseline[t]`. A detection has probability p/10. Conditional on the train, all retained observations are independent. Let L be the product over all ticks of p for '1', 10−p for '0' and 1 for '.'. This omits the common denominator 10 raised to the number of retained observations. Define U = W × L. All sums below run over admissible positive-prior trains, with each alias and phase distinct.

For follow-up planning, propagate the final jitter by **one more** transition using the same alias. If its next value is e, the predicted start is s[K−1] + a.period + e. Apply no gate, coverage constraint, survey cutoff or likelihood to this future event. The forecast is over start times only.

## Outputs

Use exact integer masses including common factors, without division, scaling, rounding or reduction. Z is the sum of U. Marginal entries are numerators whose denominator is Z, except for the forecast whose denominator is 6Z.

- `normalizers` contains `prior` (sum of W), `evidence` (Z), and `trains` (number of admissible positive-prior trains).
- `alias_phase` maps **every** alias ID to the pair [sum of U for h=0, sum of U for h=1]. Use zero for any unsupported combination.
- `occupancy` is a length-N array. At t sum U over trains occupying tick t, even at missing ticks.
- `joint` is one integer per input `probes` pair [u,v], in input order. Sum U over trains occupying both ticks. They may be occupied by the same eclipse or by different eclipses.
- `forecast` maps each possible future start (ordinary decimal string, no leading zeros) to the sum of U times the corresponding transition entry over trains and next jitters yielding that start. Include only strictly positive totals.
- `map` contains `mass` (largest U), `count` (number of trains attaining that mass), `alias`, `phase`, and `starts` (length K). Among maximizing trains choose the least tuple (alias ID in ASCII order, h, s[0], ..., s[K−1]) using numerical order for integers. The forecast step does not enter this maximization.

Use exactly these six top-level keys and their specified structure, with JSON integers for all numbers. For example, an alias with zero posterior mass still has an entry such as `"p9": [0, 0]`. Object member order is immaterial.

## Scope and runtime

Inputs are valid and admit positive total mass. 140 ≤ N ≤ 450, 12 ≤ K ≤ 35. There are 2–3 aliases with distinct ASCII IDs, periods 8–13 ticks and profiles of length 2–4. All p values are 1–9. There are 3–6 first-start weights. Start, phase and alias weights are 1–4. Jitter weights are nonnegative integers. The gate lies inside the survey. There are 1–3 probe pairs with 0 ≤ u < v < N. All parameters, ordering, observation patterns and tracker data may vary within these bounds.

Only the regular file `/app/submit.py` transfers to the offline verifier. Use Python 3.12 with the standard library, NumPy 2.3.5 or SciPy 1.17.0. Use no external data or network. Leave inputs unchanged. For each dataset, a fresh process must exit with status 0 within 30 seconds and produce one regular UTF-8 `result.json` of at most 1 MiB, with unique keys. Binary reward requires every output section to match exactly on the public input and all unseen inputs.
