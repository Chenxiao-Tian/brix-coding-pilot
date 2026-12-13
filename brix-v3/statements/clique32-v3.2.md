# Compatibility graph reconstruction

A synthetic undirected compatibility graph contains a complete subgraph on at least 32 vertices. The graph can contain dependencies between edges. Find any such complete subgraph using the supplied data. No optimality proof or uniqueness claim is needed.

The input is /app/data/instance.json and /app/data/graph.bin. The JSON gives n, k, row_bytes, graph_file and its SHA-256 digest graph_sha256. The binary file is a full symmetric adjacency matrix with zero diagonal, no header and n rows. An edge between u and v exists precisely when bit v % 8 in byte u * row_bytes + v // 8 is set. Bit 0 is the least significant bit. Vertices are numbered 0 through n-1.

Write /app/answer.json as a JSON object with "index_base": 0 and "vertices": a list of at least k distinct integer vertex IDs in range. Every unordered pair in your list must be adjacent. Any valid list qualifies. Use only the public data and local computation.
