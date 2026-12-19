# Storm damage on a three-track railway

Two scheduled freight services share a corridor with crossovers. After a storm, inspectors recovered only a total number of failed links on part of the network. Dispatch also has noisy reports about which terminals can reach each other. Infer the damage pattern and quantify the consequences of repairing or withdrawing each individual link. The railway and observations are synthetic.

Write one Python program at `/app/submit.py`. It runs as `python -I -B /app/submit.py INPUT_DIR OUTPUT_DIR`. Read `INPUT_DIR/corridor.json` and write `OUTPUT_DIR/result.json`. Both directories already exist. The public input is under `/app/data`. All indices are zero-based.

## Building the graph

The three tracks start at three distinct western vertices. For each track i in {0,1,2}, maintain its current end v[i], initially its western vertex. The two entries in `west` give the track indices whose **initial** ends are terminals 0 and 1 respectively.

Visit the arrays in `districts` in order. Visit the records of each array in order, with each record creating one physical edge according to its `rails` array.

- For [i], create a fresh vertex w, add the edge from v[i] to w, then set v[i] = w.
- For [i,j], add a crossover edge between v[i] and v[j]. All current ends stay in place.

For example, after [0], [0,1], [1], the crossover joins the new end of track 0 to the old end of track 1. Every district advances each track exactly once. Crossovers may occur anywhere among the advances, even before the first or after the last. Ends carry across district boundaries. Parallel edges are distinct. Complete all construction independently of the damage. The two entries in `east` give the track indices whose **final** ends are terminals 2 and 3 respectively.

All working edges are undirected. Paths may double back, use any track, and share vertices and edges. There are no other connections or capacity limits. Write i ~ j when the two terminals have a path of working edges. Define S to be 1 if both 0 ~ 2 and 1 ~ 3, and 0 otherwise. Define R as the number of connected pairs among (0,2), (0,3), (1,2), (1,3).

## Probability law and observations

All probability entries in the input are percentages, so divide by 100. The hidden weather state in the first district has distribution `initial`. Weather evolves as a Markov chain along the corridor, with `transition[a][b]` the probability of state b in the next district given state a in the current one. Conditional on the complete weather sequence, edge failures are independent. A record's `fail[a]` gives its failure probability in local state a.

Condition jointly on the following data D.

- Exactly `count` edges among those marked `audit` = 1 have failed. The count is corridor-wide. Edges with `audit` = 0 have no effect on this count.
- Each row [i,j,y,h,f] in `reports` is an independent sensor reading conditional on the realized network. The observed bit y has probability h percent of being 1 when i ~ j, and f percent otherwise. Use the complementary probability when y = 0. Keep every reading, even when the same pair appears repeatedly.

## Interventions and output

For an edge e, superscript + denotes forcing it to work, and superscript − denotes forcing it to fail. Make each change separately in the original realization, keeping all other edges and the weather fixed. Changing an edge already in the requested state does nothing. Evaluate the count and all sensor likelihoods **only on the original network**. Average the changes over its posterior including realizations where the intervention has no effect.

Return a JSON object with exactly these five keys. All probabilities and expectations below are conditional on D except for the evidence itself. Use probabilities on the 0–1 scale.

- `evidence` is an object with `log_probability` equal to the natural logarithm of P(D) and `service` equal to P(S = 1 | D).
- `partitions` maps each four-digit connectivity code to its posterior probability. Scan terminals 0, 1, 2, 3 in order, assigning the next unused digit (starting at 0) to each newly encountered component and reusing its digit on later visits. For example, "0101" satisfies both scheduled services with two separate components. Include all 15 such codes as strings, even those with zero mass.
- `weather` is a matrix with one row per district in order, giving its posterior probabilities in input state order.
- `failures` is an array giving each edge's posterior probability of failure.
- `interventions` is an array with one triple per edge. In order, report the probability that S = 0 and S⁺ = 1, the probability that S = 1 and S⁻ = 0, and the expected value of R⁺ − R.

Both edge arrays follow construction order, concatenating the districts without separators.

## Bounds and execution

There are 14–45 districts, 2–5 crossovers per district, 2–3 weather states, and 0–8 reports. Each terminal pair specified by `west`, `east` or a report uses distinct indices. All percentages are integers. Initial probabilities and transition rows sum to 100 and may contain zeros. Failure and sensor percentages lie between 1 and 99 inclusive. The count is between 0 and 40 inclusive and never exceeds the number audited. Inputs are valid with P(D) greater than 1e-24.

Only the regular file `/app/submit.py` transfers to the offline verifier. Use Python 3.12 with the standard library, NumPy 2.3.5 or SciPy 1.17.0. Use no external data or network. Leave inputs unchanged. Each fresh process must exit with status 0 within 30 seconds and produce only one regular UTF-8 `result.json` of at most 1 MiB. Use unique object keys and finite JSON numbers. Object order is immaterial. Each number must agree with the reference within absolute error `1e-6 + 1e-6 * abs(reference)`. Binary reward requires every section to pass on the public and all unseen datasets.
