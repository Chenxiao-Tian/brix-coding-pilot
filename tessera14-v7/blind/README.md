[下载独立盲测 ZIP](https://raw.githubusercontent.com/Chenxiao-Tian/brix-coding-pilot/main/tessera14-v7/blind/Tessera14_v7_Blind.zip)

只向求解者提供下载后的 ZIP。公开仓库其他目录包含完整解法。

盲测包 SHA-256 `0c9c781c83595242c4ec8e7c53afe918f7013104d20d0ddd742df5a59497d575`

---

# Tessera 14 v7 | A pairwise-independent tag engine

Design the public linear maps of a synthetic, one-use authentication
family. For each nonzero message you are given one input plane and
one output plane. Choose the point correspondences and extend them to
linear maps. All maps must work together to give exact two-message
uniformity. This is a finite combinatorial construction with entirely
public data.

## Specification

Let V be the 14-bit words with bitwise XOR as addition. There are
16,384 messages indexed from 0 to 16,383. For each message i, choose
a binary-linear map A_i from V to V. A fresh independent uniform pair
(r,s) in V x V defines the tag of i by

    tag(i) = A_i(r) XOR s.

For any two distinct messages i,j, using the SAME (r,s), each of the
2^28 possible ordered tag pairs must arise exactly once as (r,s)
ranges over V x V. Equivalently, A_i XOR A_j must be invertible over
GF(2) for all i < j. Indeed, the tag difference must determine r
uniquely, after which either tag determines s.

Equivalently again, for EVERY nonzero u in V, the 16,384 values A_i(u)
must form a permutation of V. A collision at u is precisely a nonzero
kernel vector for a difference. Message 0 has A_0 = 0 by convention.
All other maps must therefore be invertible. There is no requirement
of linearity in the message index.

## Plane constraints

Write P(a,b) = {0, a, b, a XOR b}. The two defining words of each plane
are distinct and nonzero. The file planes.txt has 16,383 lines, in
message order i = 1,...,16383. Each line contains four words

    a b c d

and requires equality of sets

    A_i(P(a,b)) = P(c,d).

Here A_i(P) is the set of images of the elements of P. Neither a choice
of basis nor the order in which words are listed specifies a point
correspondence. For example, the identity map sends P(1,2) to P(3,1).
Both sets consist of 0, 1, 2 and 3.

All 16,383 plane constraints are mandatory. The data have algebraic
structure and admit at least one solution. Any valid construction passes.

## Submission

Write answer.txt. List the 14 words

    A_i(1), A_i(2), A_i(4), ..., A_i(8192)

for i = 1,...,16383. Omit the fixed zero map. Do not add headers. Use
one line per message for readability. Only word order matters. There
must be exactly 229,362 words separated by ASCII whitespace. Both files
use four lowercase hexadecimal digits per word, from 0000 through 3fff,
least significant bit worth 1, no prefix. Answer file limit 2,097,152
bytes. For instance, if a row begins 0006 0005 000a then that map sends
0003 to 0003 and 0005 to 000c.

Run the exact checker locally with GCC and C++17.

    g++ -std=c++17 -O3 check.cpp -o check
    ./check planes.txt answer.txt

A score of 1 requires all 16,383 plane matches and all 16,383 nonzero
directions to be permutations. Counts are diagnostics only. There is
no partial credit. Only the answer file is graded. No implementation
of a live authentication system is requested.

Input SHA-256 (planes.txt)

    a484f1a5f4cfbed34168d0bd04fb10b4f0bf96641420860c1d04d7899bd28ac2
