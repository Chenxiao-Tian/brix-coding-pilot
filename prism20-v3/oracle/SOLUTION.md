# Prism-20 v3 · Reference construction

**Reviewer copy.** The solver uses the public bytes and an algorithm specialized to the sampling family. A full run starts with two source files and the partial table. It needs neither the generator nor its seed. The grade depends only on the public requirements.

## 1. What has to be constructed

Write q = 1,024 and V = F₂²⁰. A 10-spread partitions the q² − 1 nonzero vectors into q + 1 linear 10-spaces with the origin removed. Give 513 spaces color 0 and 512 color 1. At every nonzero input the color fixes the low output bit. The observation table specifies that bit at 36,000 nonzero positions.

Label the spaces by the q output values, with 0 used twice and all others once, respecting the colors. Set F(0) = 0. For a nonzero output mask a, write sᵢ = (−1)^(a·labelᵢ). Then Σ sᵢ = 1. For a frequency u, summing the character of u on the punctured i-th space gives q·1[u ∈ Uᵢ⊥] − 1. Consequently

    W(a,u) = 1 + Σᵢ sᵢ (q·1[u ∈ Uᵢ⊥] − 1)
           = q Σᵢ sᵢ 1[u ∈ Uᵢ⊥].

For u = 0 this is q. For u ≠ 0, exactly one perpendicular space contains u. Indeed, distinct spread members have direct sum V, so their perpendiculars intersect trivially. Counting gives (q + 1)(q − 1) = q² − 1. Hence |W(a,u)| = q for all masks and frequencies. The checker can verify the certificate without relying on a single proposed labeling or running a probabilistic test.

## 2. Why a solution exists

This section explains the design. The solver does not use the generating coordinates. Identify V with K² for K = GF(1024) in one binary basis, then apply a common invertible binary map. Take a primitive element g. Include the two axes and the graphs

    Lⱼ = { (x, gʲ x^(2^s)) : x ∈ K },
    s = 0, 2, 6 according as j mod 3 is 0, 1, 2.

Each graph is a linear 10-space because Frobenius powers are additive. To locate a point (gⁱ,gᵏ) with both coordinates nonzero, solve k ≡ j + 2^s i mod 1023. Every allowed s is even, hence 2^s ≡ 1 mod 3. First j ≡ k − i mod 3 selects s. Then j is uniquely determined modulo 1023. This proves disjointness off the origin and coverage. The generator uses a 256-bit instance parameter and separate SHA-256 derivations for the basis and probe draws. The reference solver never reads that parameter. The generator uses polynomial 0x409 and checks that the cycle of powers has 1,023 distinct nonzero elements.

The design assigns the colors at random with the required totals. Within 135 distinct untwisted graphs, it selects one binary 3-space per graph using the sampling rule in Section 3. All seven nonzero points of each such space are observed. The sample is completed to 36,000 distinct nonzero points by uniform draws without replacement. The input marks all other nonzero positions free. Generation and observation do not constrain which correct solution the checker accepts.

## 3. A small signal in the observation positions

The top-degree tensor available from a full truth table is unavailable here. Search for fully observed monochromatic 3-spaces. There are **6,012** in the frozen instance. The C++ helper iterates over possible smallest members a, forms the list of representatives b < a XOR b of observed pairs of the same color, and joins two such pairs. The representative c of the next coset must be smaller than c XOR b and c XOR a XOR b. The remaining two points must have the same observed color. This enumerates once because a, b and c are the successive least vectors outside the span already chosen. The leading bit of a is lower than that of b, and that of b is lower than that of c.

The following feature uses position numbers in the input, without a learned permutation. Let R be one cyclic shift of the 20 bits. At each distance d = 1,…,9, form the alternating bilinear form

    B_d(x,y) = x · (R^d + R^(−d)) y     over F₂.

These are the nine nonzero paired shifts up to reversal. At distance 10 the two summands cancel. Count how many B_d vanish on a 3-space, which requires only three basis-pair tests per d. The definition is independent of the chosen basis of the 3-space.

| Number of vanishing forms | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Number of spaces | 1,808 | 2,291 | 1,247 | 428 | 91 | 11 | 126 | 9 | 0 | 1 |

The rise from 11 to 126 is useful. The solver considers the upper tails in descending order, requiring enough triples of equations to support rank 180. At threshold six this produces 136 spaces. Of those, 135 share a common ten-dimensional space of alternating forms. A single incidental match changes the dimension of the nullspace.

This is a **designed sampling signal**. The public task mentions structured sampling and does not name the cyclic statistic. The method depends on this family. It is not a general procedure for reconstructing an arbitrary spread from 3.43% of its values. As controls, 24 unrelated permutations of the same coordinate indices give 0–6 high-scoring spaces and 12 fresh uniform observation sets with the same component and prescribed counts give 0–4. Those counts describe the chosen controls. They are not a hardness proof.

## 4. From partial observations to scalar multiplication

An alternating binary form on V has 190 coefficients. A 3-space with basis (a,b,c) imposes the three linear conditions that the form vanish on (a,b), (a,c), (b,c). The coefficient of entry i < j for (x,y) is xᵢ yⱼ + xⱼ yᵢ. Row reduction is over F₂.

In the coordinates of Section 2 every untwisted graph is a one-dimensional K-subspace. The alternating forms

    D_t((x,y),(x′,y′)) = Tr_{K/F₂}(t (xy′ + x′y)),     t ∈ K

vanish on all such graphs. These forms constitute a ten-dimensional binary space. For t ≠ 0 and a nonzero first argument the determinant functional in the other argument is onto K. The absolute trace is a nonzero linear functional because its polynomial has degree 512 and cannot vanish on all 1,024 elements. Consequently D_t is nonsingular whenever t is nonzero.

The solver samples groups of 67 spaces with a fixed reproducible random sequence, retains rank 180 systems and scores agreement on entire spaces. A sampled rank-180 system whose constraints come from this family leaves exactly the ten trace forms described above. On the frozen instance the fourth draw works. All 6,012 spaces have constraint rank 190. The 136 selected spaces have rank 183. Removing the one outlier by consensus gives rank 180. The final certificate is verified even if an incidental system ever passes the consensus threshold.

Write M_t for a matrix of D_t in the public coordinates. For fixed nonzero u, the matrix M_u⁻¹ M_t acts by multiplication by t/u on both K coordinates. This follows by moving the scalar to the second argument of D_u. The same identity holds after the common binary change of basis by conjugation. Look through the binary linear combinations of the ten matrices until the orbit of a nonzero vector has length 1023. The resulting operator A acts as multiplication by a primitive field element.

## 5. Find the two axes and complete the other graphs

The nonzero orbits under A are exactly the punctured K-lines in this scalar model. Only **343** of these orbits have at least one observation and no conflicting prescribed values. These include the two axes and 341 untwisted graphs. Test pairs of these compatible lines with representatives x,y. For the axes, the points Aⁱx + y lie in compatible lines for an entire residue class i mod 3. This follows because the untwisted nonzero slopes are a coset of the cube subgroup in any rescaled chart. Scanning the three residue classes finds an axis pair.

Set Xᵢ = Aⁱx and Yᵢ = Aⁱy. Test each candidate graph

    {0} ∪ { Xᵢ + Y_{2^k i + j} : 0 ≤ i < 1023 }

for 0 ≤ k < 10 and 0 ≤ j < 1023, reading indices modulo 1023. Stop early on the first color conflict. For the frozen data, exactly 341 graphs survive for each of k = 0,2,6 and none for other k. Reversing axes would replace k by −k modulo 10. The first ten vectors of each graph form a basis because the first coordinate is a power basis of a primitive element. Use the axes as the remaining two rows.

The method assumes the observed instance singles out a suitable axis pair and exactly 1,023 compatible graphs in that chart. No uniqueness claim is needed. The independent checker enforces all conditions for every returned answer. Another chart, another order, different bases or a distinct completion can earn full credit.

## 6. Reproducibility and scope

Run the commands in README.md. The stress test copies only the two solver sources and the public input into a new directory before solving. It then regenerates the fixture, solves ten new seeds and checks rotations by 1, 7 and 19 plus reversal of the bit numbering. Rotation and reversal preserve the cyclic statistic. A general binary change of coordinates after sampling need not preserve it. The public checker is independent of the sampling rule.

The reference is a constructive upper bound on work for the specified family. The timed trials measure whether the tested agents discover any valid construction. A small number of unsuccessful trials cannot certify computational hardness, a negligible future success probability or the security of a cryptosystem.
