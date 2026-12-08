# Find a clique in a compatibility graph

The files `/app/data/instance.json` and `/app/data/graph.bin` describe a fixed
undirected simple graph on 1,024 vertices, numbered 0 through 1,023. Find at
least 32 different vertices such that every pair is connected by an edge.
A clique of the requested size exists. Any set meeting these conditions is
acceptable.

The metadata specifies the graph filename, vertex count `n`, required size
`k`, `row_bytes`, and SHA-256 digest. The binary file stores a row-major
adjacency matrix, with no header. Vertex `u` is adjacent to vertex `v` exactly
when bit `(v % 8)` of byte `u * row_bytes + v // 8` is 1; bit numbering within
each byte starts at the least significant bit. The diagonal is zero.

Write `/app/answer.json` containing a JSON object with `"vertices"` set to
a list of distinct integer vertex numbers and `"index_base": 0`.
