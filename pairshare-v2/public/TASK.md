# PairShare 2.0 | Sparse multiplication in linear secret sharing

A multiparty computation service combines local products over the field of integers modulo **1000003**. It has two linear encodings. Party i receives one field element from each, and may return their product. Bandwidth permits responses from **at most 136 of the 6143 parties**. Find a fixed set of respondents and one fixed weight per respondent that reconstructs the target product exactly, for every pair of input vectors.

## Public data

The only instance is `instance.json`. It contains integers `p=1000003`, `n=6143`, `k=16`, `l=16`, `budget=136`, and two matrices `A` of shape 6144 by 16 and `B` of shape 6144 by 16. Row 0 defines the two secret functionals. It is never a respondent. Rows 1 through 6143 are the parties, with matching row numbers on both sides. The published ordering is part of the data.

Use arithmetic in the field throughout. For any column vectors x and y, each of length 16, party i returns

    (A[i] x) (B[i] y).

The answer must obey

    sum_{i=1..6143} w[i] (A[i] x) (B[i] y) = (A[0] x) (B[0] y)

for all x,y. Thus for every r from 0 to 15 and every c from 0 to 15,

    sum_{i=1..6143} w[i] A[i][r] B[i][c] = A[0][r] B[0][c]   (mod p).

At most 136 of the weights may be nonzero. These are the complete mathematical conditions. This fixed synthetic instance has a solution. You need not prove optimality or uniqueness. No distributional assumption, privacy proof, or online interaction is required.

## Submission

Submit an explicit `answer.json` with this structure (illustrative values only).

    {"terms":[[1,5],[16,-2],[160,7]]}

Each pair consists of a party index from 1 to 6143 and an integer weight. Omitted parties have weight zero. Duplicate indices are combined and all weights are reduced modulo p before counting nonzero entries. A bare list of pairs or a bare dense list of 6143 integer weights in party order is also accepted. Use JSON integers, excluding booleans. Extra object fields are ignored. Include your solver source and a short note for reproducibility. The mathematical witness determines the score.

Check your answer from the directory that contains `public/`.

    python3 public/check.py public/instance.json answer.json

Exit code 0 means success. A support violation fails even if all 256 equations hold. A single wrong equation fails even when the support fits. Partial results do not earn a pass.

## Toy example

Over the field modulo 7, let both matrices have rows (1,0), (1,1), (1,2), (1,3), in that order. With a budget of 3, the terms [[1,3],[2,-3],[3,1]] work. The constant coefficient is 3−3+1=1. The two mixed coefficients are 3−6+3=0, and the final coefficient is 3−12+9=0. Only the full instance above is scored.
