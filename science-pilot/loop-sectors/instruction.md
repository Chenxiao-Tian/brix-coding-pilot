# Do two probes see the same loop?

A statistical mechanics group uses a cylindrical array of two-way scatterers to model a fully packed loop gas. A snapshot can show long trajectories even when the response of the system to loop weights is quite small. Compute the **exact**, unnormalized joint distribution of two marked bonds and the number of odd loops, plus three response numerators. Results will be used to benchmark a sampler with rare winding events. The supplied data are synthetic.

Create a self-contained Python file at `/app/submit.py`. The evaluator calls `python -I -B /app/submit.py INPUT_DIR OUTPUT_DIR` in a fresh offline process for each dataset. Read `INPUT_DIR/cylinder.json`. Write just `OUTPUT_DIR/result.json`. The directories already exist. A public example is in `/app/data`.

## Geometry and weights

The JSON object contains the following fields. Indices start at zero.

* `L` is the number of columns. `W` is the even number of rows. At each site (column c, row r) there are four distinct ports, north, east, south and west. Join south to the next row's north in the same column, modulo W. The link from row W−1 to row 0 is a seam bond. Join east to the next column's west in the same row for c < L−1.
* `left` and `right` are lists of disjoint pairs of rows covering every row once on each side. For every left pair connect the corresponding west ports of column 0. For every right pair connect the corresponding east ports of column L−1. These cap bonds never count as seam bonds, even if they connect rows 0 and W−1. Crossing drawings of cap bonds do not create junctions.
* `sites[c][r]` is an integer pair [a,b]. Choose one of two routings independently at each site. Routing 0 pairs north with east and south with west, with local factor a. Routing 1 pairs north with west and south with east, with local factor b. Both arcs of a routing are present, with **one** factor for the whole site. A factor of zero forbids that routing.
* After routing, the ports form disjoint undirected cycles. A loop is odd if its cycle contains an odd number of seam bonds. All other loops are even, including those with a positive even number of seam bonds. Write e for the number of even loops and k for the number of odd loops. `plain_weight` (p) and `winding_weight` (q) are positive integers. A configuration's weight M is the product of all its site factors times p^e q^k. Count each routing assignment once, even if several have identical observables. Do not count orientations or choices of a starting port.
* `marks` is an ordered list of two distinct [c,r] pairs. Each refers to the horizontal bond from (c,r) to (c+1,r). They may be in the same column. Their order is the input order.

The width is 4, 6 or 8 and length is 8 through 22. Site factors range from 0 to 9 with at least one positive per site, and both loop weights are in 1 through 9. These parameters, cap pairings, probe locations and forbidden routings may all vary on unseen datasets.

## Required result

Use exactly the JSON structure below, with **arbitrary-precision integer** entries. Angle brackets denote values or dynamic keys. Use decimal JSON integers, never strings, for all numbers except object keys.

    {
      "partition": {"Z": <sum M>, "configurations": <number of positive-weight assignments>},
      "sectors": {"<k>": [<same even>, <same odd>, <EE>, <EO>, <OE>, <OO>]},
      "response": {"plain_first": <sum M e>, "plain_second": <sum M e(e−1)>, "mixed": <sum M e k>}
    }

Each sum runs over all assignments unless restricted by a sector and a probe class. For each attainable k with positive total weight, include one row keyed by its decimal representation without leading zeros. Omit zero-mass rows. Each of the six entries is the sum of M at that k in the indicated class. The first two classes mean both bonds belong to a single even or a single odd loop. The last four mean **different** loops, classified in mark order by even (E) or odd (O). Emit explicit zeros for empty classes of an included row. Response numerators already include the full weight M. Do not divide by Z, p or q.

## Execution contract

Only the regular file `/app/submit.py` transfers to the separate evaluator. Use only the supplied input, Python 3.12 standard library, NumPy 2.3.5 and SciPy 1.17.0. No network. Leave inputs unchanged, exit successfully within 30 seconds per dataset, and write one regular UTF-8 JSON file with unique object keys, at most 1 MiB. Every entry is checked exactly, including integer types. The reward is 1 only if every section passes for the public and all unseen datasets.
