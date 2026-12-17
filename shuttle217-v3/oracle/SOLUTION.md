# Shuttle-217 v3 | How to recover the banks

This file contains the solution. Run `python3 reference/solve.py public/queries.json rebuilt.json` from the package root and then `python3 public/check.py rebuilt.json`. The solver reads the public mask array and compiles the adjacent C++ file. The generator, answer, schedule and lower-bound certificate may all be removed for this run.

## 1. Find a way to label edges

Regard each request as an edge of a bipartite graph. The two endpoints carry the unknown cached masks, and the value on the edge is their XOR. If the endpoints of every edge were known, assignment of the masks would reduce to propagation on a spanning forest. Hence the difficult object to find is a pair of partitions of the 23,436 rows.

The numbers give useful clues. There are exactly six requests per available cell on each side on average if the banks are full. One wants a small collection of linear functionals on the query bits whose values repeat in classes of six. A single random projection is unlikely to do that. The following is a structured **search hypothesis** for this instance. It is not a general algorithm for arbitrary two-bank inputs.

## 2. Look for low-degree dependencies on cyclic projections

Read a query as a polynomial $q(X)$ over the binary field, with bit $j$ the coefficient of $X^j$. The length $217=7\cdot31$ makes cyclic projections particularly cheap to test. The orders of 2 modulo 7 and 31 are 3 and 5, so its order modulo 217 is 15. The 180 roots of exact order 217 split into twelve binary Frobenius orbits of size 15. Equivalently, enumerate monic degree-15 binary factors of $X^{217}+1$ and remove any sharing a factor with $X^7+1$ or $X^{31}+1$. Including reducible degree-15 products of small factors would give spurious projections.

Take each of the 66 unordered pairs $f,g$ and evaluate

$$z(q)=(q\bmod f,\ q\bmod g)\in\mathbb F_2^{30}.$$

A reason to try two factors and cubics is the dimension count. The number of square-free monomials of degree at most three on $s$ bits is $D(s)=1+s+\binom{s}{2}+\binom{s}{3}$. One has $D(28)=3683$, $D(29)=4090$ and $D(30)=4526$. If some 29 independent linear combinations of the 30 bits take only 3,906 values, there are at least $4090-3906=184$ cubic-or-lower dependencies. The substitution of independent forms is injective on Boolean functions because the linear map is onto. It cannot raise degree. The dependencies therefore survive in the 30-bit ambient space. At 30 bits there are fewer monomials than observations, so a drop in rank is informative. Quadratics alone have no rank loss in any of these projections.

The C++ prefilter bit-packs the evaluations on the first 4,608 queries into 72 words per monomial. It eliminates groups of eight columns over the binary field. Full rank on the prefix implies full rank on the entire array. Python recomputes the relation space on **all** rows for each survivor. A prefix can introduce extra candidates, but it cannot remove a true defect.

| Binary factors as decimal bit masks | Quadratic rank | Cubic rank | Cubic nullity |
|---|---:|---:|---:|
| 36673 and 43901 | 466 | 4,342 | 184 |
| 44363 and 48853 | 466 | 4,342 | 184 |
| Each of the other 64 pairs | 466 | 4,526 | 0 |

These are exact ranks for this file. `tests/quotients.py` independently computes all 66 ranks on the complete input without the C++ prefilter. For each factor $f$ it uses the reversed coefficient vectors of $X^i (X^{217}+1)/f$ for $0\le i<15$. Their dot products with $q$ extract coefficients 216 through 202 of $q(X)(X^{217}+1)/f$. All vanish for multiples of $f$ of degree below 217. The vectors are independent by their leading degrees. They span the same dual space as the 15 remainder bits. Only the additional endpoint check in this test uses the recovered schedule.

## 3. Recover the hidden linear forms

A null vector is the coefficient list of a multilinear polynomial $P$ vanishing on all projected queries. It mixes the desired forms, so treating its degree-one coefficients as labels is unjustified. Instead take three finite differences, where $\Delta_aP(x)=P(x+a)+P(x)$. For degree at most three, $\Delta_a\Delta_b\Delta_cP(0)$ is an alternating trilinear form. A square-free cubic $z_i z_j z_k$ contributes the sum over the six permutations of its indices. Lower degrees disappear.

Fix the first two directions to coordinate vectors and leave the third argument free. Each contraction gives a linear functional. In code, a term $(i,j,k)$ toggles bit $k$ for the pair $(i,j)$, bit $j$ for $(i,k)$, and bit $i$ for $(j,k)$. Collect a basis across all pairs and all 184 relations. In each surviving quotient the span has dimension 29 and partitions the 23,436 queries into 3,906 classes.

Why this works here can be checked after recovery. Each surviving 30-bit projection has 29 independent linear forms that are constant at the respective incident endpoint. Thus the corresponding 29-bit Boolean function space supplies at least 184 relations. The measured nullity is exactly 184, so these account for the entire relation space. The third differences factor through the same 29-dimensional map. The measured contraction rank of 29 recovers its full row space. None of these rank equalities needs to hold on unrelated inputs.

## 4. Integrate and certify

Use one class label for the left endpoint and the other for the right. In each connected component choose a root of value zero. Upon traversing an edge labelled $q$ from a known vertex $u$, set $m_v=m_u\oplus q$ and check every previously assigned value for agreement. An inconsistent cycle rejects the candidate. The frozen file gives a connected graph with 3,906 vertices on each side. Every edge is checked, and the checker then recomputes coverage allowing **any** pair.

Swapping banks, permuting cells and translating both banks by the same mask preserve coverage. The answer file is one witness. The score does not compare submissions to this file. See [the optimality proof](OPTIMALITY.md) for why both capacities are tight.

## 5. Use the result

`reference/schedule.json` is a public lookup from query index to the zero-based pair of cells in `reference/answer.json`. It is specific to that ordering. `reference/dispatch.py` regenerates this mapping by exact equality and evaluates the published requests on synthetic additive shares. Both servers run the same local algorithm. Offline, each stores each mask evaluated on its share. Online, each reads the designated two data cells, XORs them and returns one block. Combining these outputs recovers the requested block.

The 7,812-cell count concerns cached data blocks **per server**. It excludes public query indices, masks, the dispatch map and setup work. A direct cache holding one data block per query would store 23,436 blocks per server. This design reduces that count by two thirds and uses two reads per request. This metric says nothing about whole-system memory or latency. Query privacy and protocol security are outside the scoring contract.

## 6. How the instance was built

`reference/generate.py` is provided for reviewer regeneration only. Over the field of five elements, it enumerates normalized nonzero projective vectors $p=(a,X,Y)$ with $X,Y$ triples and $a^2+X\cdot Y=0$. For $q=(b,U,V)$ define the eight components of their Zorn product by

$$pq=(ab+X\cdot V,\ aU-bX-Y\times V,\ bY-aV+X\times U,\ ab+Y\cdot U).$$

For each point, solve the linear equations $pq=0$ in the seven coordinates of $q$. The kernel has dimension three and contains $p$. Modulo the span of $p$, the two-dimensional quotient has six projective directions. Their lifts give the six lines through this point. Deduplication yields 3,906 lines of size six. Point–line incidences supply the edge set. All finite graph properties used in the proof are checked directly. No geometric classification theorem is required.

The generator chooses four distinct degree-15 factors. Within each of two disjoint factor pairs it chooses 29 independent forms, completing the 58 rows to an invertible 217-bit linear transformation. In these coordinates a left cell contains a 29-bit left identifier, a zero right identifier, a 130-bit power tag and 29 extra bits. A right cell reverses the two identifier fields and has its own tag and extra bits. Invert the transform, XOR incident cell pairs and shuffle. The endpoint identifiers are distinct within each bank. The tag identifiers are nonzero and globally distinct. The generator parameter creates deterministic test data and is unnecessary for solving.

## 7. A second route by counting

The rank-based Oracle was frozen before any v3 trial. A later standard-library implementation, `reference/alternative.py`, also starts from the cyclic structure. It avoids cubic algebra. In a special 30-bit projection, one 29-bit class has at most two lifts, differing by a fixed unknown nonzero vector $h$. Each class has six observations in total. Consequently there are at most 7,812 distinct projected words, whereas a generic pair has far more on this file.

For a bucket at $x$ of frequency $c$ with $0<c<6$, every feasible $h$ must send it to a bucket at $y=x\oplus h$ of frequency $6-c$. Enumerate differences against candidates of the complementary frequency, check all buckets and group by the smaller of $x$ and $x\oplus h$. A bucket already of size six must have an absent partner. Two consistent partitions once again reduce the problem to propagation. The public checker certifies the output independently of this heuristic.

Both approaches exploit cyclic structure, a hypothesis the blind statement does not give away. The two algorithms differ in how they discover the endpoint labels. Their runtimes measure the cost after choosing that hypothesis. They do not measure how quickly a new solver can find it.
