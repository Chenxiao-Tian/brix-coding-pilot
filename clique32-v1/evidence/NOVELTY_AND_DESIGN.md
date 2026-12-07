# Novelty and design review

## Scope of the duplication check

The prior conversation search, saved-file title search on 2026-12-07, and
the public repository at commit
`b1678f8bc083859cd6f036fc91680a41c20f00e0` were checked before generation.
The review included work that was saved but not yet published to GitHub.

Existing mathematical families excluded from this round:

| Family | Main output / verification |
|---|---|
| Certified integer factorization | Nontrivial divisor of a 2048-bit integer; exact divisibility |
| Fixed-cardinality subset sum | 256 of 512 integer weights; exact additive target |
| P-256 elliptic discrete logarithm | Curve scalar; point multiplication |
| MQ256 | Solution to a multivariate quadratic system |
| Tripartite matching | Valid tripartite matching |
| Prior symbolic and repository engineering work | anytree, ledgers, interval/query systems, SymPy kernels/Let, DataFusion, Raft, DRAT/LRAT, finite-element kernels |

The new direct object is a set of mutually adjacent vertices in an explicit
simple graph. Its exact acceptance relation checks every pairwise edge.
This is a different search family, not a new random seed or larger instance
of any previous task. General complexity-theoretic reductions between NP
problems do not make their direct computational contracts identical.

The duplication claim is scoped to the materials recovered in this
session, not to every unpublished task in existence. The task is a newly
generated instance of an established mathematical problem; no claim of
inventing the clique problem is made.

## Parameter choice and literature

The design uses n=16,384 and k=32, hence k/sqrt(n)=0.25. This ratio is a
design choice, not a hardness proof, security level, or finite-time lower
bound. The actual three attempts determine the empirical result.

Alon, Krivelevich and Sudakov study the same random-graph-plus-planted-clique
model. Their 1998 paper includes spectral recovery and a method using
common neighborhoods of enumerated vertex sets to reduce the constant in
k=c*sqrt(n). Consequently, saying only that k<sqrt(n) would not justify a
claim of impossibility or even a particular runtime. See their Sections
2.1 and 2.3:

https://people.math.ethz.ch/~sudakovb/hidden-clique.pdf

The author's current publication list also lists Kunisky and Mao's 2026
work, "Improved polynomial-time algorithms for detecting and recovering
planted Theta(sqrt(n))-cliques", arXiv:2609.24780. The root session could
verify the author-hosted listing but could not retrieve the arXiv full
text through its browsing service. No unverified new quantitative
threshold is used as a claimed guarantee in this task:

https://www.kunisky.com/publications/

## Retained witness and fair acceptance

The graph is sampled once from OS randomness, then an independent random
32-set is completed. The constructor retains this witness and verifies
all 496 required edges with two implementations. This establishes that
the frozen task is satisfiable; it is not a public-input recovery result.

The verifier never reads that witness. Any clique with at least 32
distinct in-range vertices passes, even if it differs from the planted
one or has more vertices. There is no optimality or uniqueness condition.

## Execution and inference limits

Three independent model contexts, scoped command filesystems, disjoint
working directories, complete per-command stdout/stderr receipts, and
fixed original deadlines support the internal experiment. The deployment
identity, full model API traces, and model-level access control are not
independently attested. Two logical CPU IDs are assigned per attempt;
system-wide exclusivity and reserved RAM are not promised.

The internal outcome cannot by itself certify customer acceptance, an
official harness score, a general computational lower bound, or difficulty
equivalence to determining a Ramsey number.

## Prior public evidence

https://github.com/Chenxiao-Tian/brix-coding-pilot/blob/b1678f8bc083859cd6f036fc91680a41c20f00e0/factorization-v1/README.md

https://github.com/Chenxiao-Tian/brix-coding-pilot/blob/b1678f8bc083859cd6f036fc91680a41c20f00e0/subset-sum-v1/README.md

https://github.com/Chenxiao-Tian/brix-coding-pilot/blob/b1678f8bc083859cd6f036fc91680a41c20f00e0/subset-sum-v1/LESSONS_CN.md
