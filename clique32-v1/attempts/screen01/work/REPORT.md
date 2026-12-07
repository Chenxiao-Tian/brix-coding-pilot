# Independent clique search: screen01

The public graph has 16,384 vertices and the required clique size is 32.
The current best explicit clique is saved in `answer.json`; its verified size and source are in `result.json`.

Implemented and executed methods include randomized greedy construction, exact branch-and-bound optimization of common neighborhoods, fixed-size tabu search, bitset clique walks, rejection-free parallel tempering, exact block Gibbs updates, and degree-guided seeded approximate message passing. Source code and individual logs are retained in this directory.

Small exact search and clique walks found valid 20-vertex cliques. The public exact checker confirmed a 20-vertex candidate had no absent edges, but correctly rejected it for being smaller than 32.

Message-passing calibration was performed by inserting a known test clique into temporary in-memory neighborhood matrices. Calibration results are only algorithm tests, not candidates for the public graph. Actual answer candidates are always checked against the original public graph before saving.

Search is ongoing. No qualifying clique has yet been verified. This report does not claim the absence of a qualifying clique or establish any computational lower bound. One exploratory larger-neighborhood command reached its controller time limit; this was an algorithm run limit rather than an infrastructure failure.
