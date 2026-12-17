# Why 3,906 cells in each bank is optimal

**Claim.** Every two-bank realization of these queries uses at least 7,812 data cells in total, counting duplicates. Hence the larger bank has at least 3,906 cells. The Oracle attains both bounds. Under the joint caps each bank must have exactly 3,906 cells.

The proof concerns two local arrays of binary linear masks with one read per array followed by XOR. It does not assert a lower bound for other computational models. The certificate exposes the incidence structure, so keep it out of blind runs.

## 1. A checkable property of the public file

`reference/bound.json` contains 130 binary projection rows and an ordered edge for each query. Each edge connects two of 7,812 distinct nonzero elements of the field with 8,192 elements. Use the basis given by the irreducible binary polynomial `0x201b`. Define

$$T(t)=(t,t^3,t^5,\ldots,t^{19}).$$

Write $P$ for the map whose bit $j$ is the parity of the AND of its input with projection row $j$. The tag entries occupy 13 bits each, low exponent first, starting at the low end. The verifier `tests/lower.py` checks the following finite facts from scratch.

1. The modulus has no monic divisor of degree 1 through 6. All 23,436 input masks are distinct, nonzero and valid.
2. The certificate edges form a simple bipartite graph with degree six and no cycle shorter than twelve. In a bipartite graph a shortest cycle of length at most ten yields two colliding paths of length at most five from one of its vertices. Breadth-first searches from all vertices exclude these collisions.
3. For every input position $i$, with witness edge $(u_i,v_i)$, the equality $P(q_i)=T(u_i)\oplus T(v_i)$ holds.

Suppose a nonempty subset of at most ten **distinct** queries had XOR zero. Take those certificate edges. Their odd-degree vertices form a set $S$ of at most twenty distinct nonzero field elements. Projection and cancellation at even degrees give $\sum_{t\in S} t^j=0$ for all odd $j$ from 1 to 19. Squaring in characteristic two repeatedly gives the same for every $1\le j\le20$.

If $k=|S|>0$, the matrix $(t^j)_{1\le j\le k,\ t\in S}$ annihilates the all-ones vector. Its determinant is a Vandermonde determinant times the product of its nonzero column labels. It is invertible, a contradiction. Thus $S$ is empty. But any finite nonempty even-degree edge set contains a cycle, here of length at most ten. This contradicts the graph check.

**Conclusion.** No nonempty XOR of at most ten distinct queries vanishes. This is a property of the input alone.

## 2. Apply the property to an arbitrary solution

Build a *new* graph with one vertex per submitted cell, in its own bank, including any duplicates or unused cells. For each query choose one witnessing pair. There are 23,436 edges. Distinct queries cannot use the same pair, so the graph is simple. It is bipartite by construction. Along a cycle every mask occurs twice, so the XOR of its edge queries is zero. By Section 1 the graph has girth at least twelve. The graph need not agree with the graph in the certificate.

## 3. The size bound for irregular graphs

Here is the full argument, including why unequal degrees cannot improve the solution. For a simple graph of girth at least twelve and minimum degree at least two, with $n$ vertices, $m$ edges and average degree $d=2m/n$, we show

$$n\ \ge\ 2\sum_{i=0}^{5}(d-1)^i.$$

Take an oriented edge $e$ uniformly from the $2m$ choices. Let $N_i(e)$ count the walks extending the edge by $i$ further steps without immediately reversing the last step. In particular $N_0(e)=1$. The endpoints of extensions through depth five from $e$ and its reverse are all distinct for a fixed underlying edge. A repetition on a walk, a collision within a side, or an intersection between sides would give a cycle of length at most eleven. Thus $n\ge\sum_{i=0}^5(N_i(e)+N_i(\bar e))$.

To bound the expected counts, start with the random oriented edge and choose each allowed next edge uniformly. At every step the oriented edge is uniform. Indeed, a specific next edge out of a vertex of degree $r$ has $r-1$ possible predecessors, each carrying probability $1/(2m)$ and transitioning with probability $1/(r-1)$. For a given starting edge, each path has probability the reciprocal of $\prod_{j=0}^{i-1}(d_{v_j}-1)$, with $v_j$ the current head before step $j+1$. The conditional expectation of that product is exactly the number of continuations. Jensen's inequality for the exponential gives

$$\mathbb E N_i(e)\ \ge\ \exp\left(i\,\frac{\sum_v d_v\log(d_v-1)}{2m}\right)\ \ge\ (d-1)^i.$$

For the last inequality, $x\log(x-1)$ is strictly convex on $[2,\infty)$, with second derivative $(x-2)/(x-1)^2$. Average over **vertices** and divide by $d$. Finally average the two-sided tree count over oriented edges. This proves the bound without assuming regularity.

If the original solution had at most 7,812 cells, its average degree would be at least $2\cdot23436/7812=6$. Delete isolated vertices and leaves until none remain. Each deletion strictly increases this average, since at most one edge is removed. The process cannot empty a graph while its average stays at least six. The remaining graph has minimum degree at least two and inherits the girth condition. Therefore it contains at least

$$2(1+5+25+125+625+3125)=7812$$

vertices. A smaller solution is impossible. At equality no deletions occurred and strict convexity forces all degrees to be six. The explicit Oracle proves attainability.

## 4. Consequences and scope

Every legal full solution uses each cell for exactly six queries. Each query has exactly one witnessing pair in that solution. If it had two, changing just that edge would change at least one degree, contradicting the preceding equality case for the new choice. This also excludes duplicate masks within either bank of a full solution. It does **not** make the answer file unique.

In fact, all $3906^2=15{,}256{,}836$ cross-bank XORs are nonzero and distinct. From any left cell the nonbacktracking paths of lengths 1, 3 and 5 reach $6+150+3750=3906$ distinct right cells by the girth bound. The XOR for each pair telescopes along its path. A zero value contradicts Section 1. Two equal values would give a vanishing XOR on the symmetric difference of two paths, of size at most ten. The difference must be empty, so their endpoint pairs coincide. The same reasoning need not apply to within-bank pairs.

A useful baseline uses the first 3,906 requests verbatim on the right and zero on the left. For the next 3,905 requests, put the query XOR the first right value on the left. It realizes a spanning tree with 7,811 requested edges. Any extra edge would close a cycle of length at most four, which Section 1 excludes. The optimal full graph has $23436-7812+1=15625$ edges beyond a spanning tree. Connectivity follows because the two-sided depth-five tree of any edge already has 7,812 vertices. The 15,625 excess edges quantify how many consistency conditions a tree-only approach leaves open.

## Verification

```sh
python3 -B tests/lower.py public/queries.json reference/bound.json
python3 -B tests/proof_controls.py
```

The first command uses only the standard library. The second uses NumPy and checks independent arithmetic, path-count identities, consistency with the recovered banks, and positive and negative certificate controls. The programs verify the finite premises. The argument above derives the universal lower bound.
