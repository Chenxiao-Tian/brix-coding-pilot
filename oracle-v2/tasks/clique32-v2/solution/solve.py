#!/usr/bin/env python3
"""Find an explicit clique by bitset branch-and-bound and greedy coloring.

Only instance.json and graph.bin are read. No construction seed or saved
reference vertices are inputs to this program.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path


def load_graph(instance_path: Path):
    directory = instance_path.parent
    meta = json.loads(instance_path.read_text())
    n = meta["n"]
    width = meta["row_bytes"]
    raw = (directory / meta["graph_file"]).read_bytes()
    if width != (n + 7) // 8 or len(raw) != n * width:
        raise ValueError("Wrong adjacency-matrix byte length")
    if hashlib.sha256(raw).hexdigest() != meta["graph_sha256"]:
        raise ValueError("Graph checksum mismatch")
    adj = [int.from_bytes(raw[i * width:(i + 1) * width], "little") for i in range(n)]
    mask = (1 << n) - 1
    if any(row & ~mask or (row >> i) & 1 for i, row in enumerate(adj)):
        raise ValueError("Nonzero padding or diagonal")
    for i in range(n):
        for j in range(i):
            if ((adj[i] >> j) ^ (adj[j] >> i)) & 1:
                raise ValueError("Asymmetric graph")
    return meta, adj


class CliqueSearch:
    def __init__(self, adjacency, required, seconds):
        self.original = adjacency
        self.required = required
        self.deadline = time.monotonic() + seconds
        self.nodes = 0
        self.coloring_calls = 0
        self.color_prunes = 0
        self.cardinality_prunes = 0
        self.best_size = 0
        # Vertex order is computed from the public graph, not supplied by its
        # constructor. Relabeling makes bit operations and coloring cheap.
        self.order = sorted(range(len(adjacency)), key=lambda v: (adjacency[v].bit_count(), v))
        inverse = {v: i for i, v in enumerate(self.order)}
        self.adj = []
        for old in self.order:
            row = 0
            neighbors = adjacency[old]
            while neighbors:
                bit = neighbors & -neighbors
                neighbors ^= bit
                row |= 1 << inverse[bit.bit_length() - 1]
            self.adj.append(row)

    def color_sort(self, candidates):
        """Properly color G[candidates], returning nondecreasing color bounds.

        Each color class is an independent set. A clique contains at most
        one vertex of each color; the prefix ending at color c has clique
        number at most c.
        """
        order, bounds = [], []
        remaining, color = candidates, 0
        while remaining:
            color += 1
            available = remaining
            while available:
                bit = available & -available
                v = bit.bit_length() - 1
                remaining ^= bit
                available ^= bit
                available &= ~self.adj[v]
                order.append(v)
                bounds.append(color)
        self.coloring_calls += 1
        return order, bounds

    def expand(self, clique, candidates):
        self.nodes += 1
        if self.nodes & 1023 == 1 and time.monotonic() > self.deadline:
            raise TimeoutError("Search exhausted its wall-clock budget")
        self.best_size = max(self.best_size, len(clique))
        if len(clique) >= self.required:
            return clique
        if len(clique) + candidates.bit_count() < self.required:
            self.cardinality_prunes += 1
            return None
        vertices, colors = self.color_sort(candidates)
        for i in range(len(vertices) - 1, -1, -1):
            if len(clique) + colors[i] < self.required:
                self.color_prunes += 1
                return None
            v = vertices[i]
            found = self.expand(clique + [v], candidates & self.adj[v])
            if found is not None:
                return found
            candidates &= ~(1 << v)
        return None

    def run(self):
        found = self.expand([], (1 << len(self.adj)) - 1)
        return None if found is None else sorted(self.order[v] for v in found)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--instance", type=Path, default=Path("/app/data/instance.json"))
    parser.add_argument("--input-dir", type=Path, help="Compatibility alias for the instance directory")
    parser.add_argument("--output", type=Path, default=Path("/app/answer.json"))
    parser.add_argument("--stats", type=Path)
    parser.add_argument("--seconds", type=float, default=60.0)
    args = parser.parse_args()
    started = time.monotonic()
    instance_path = args.input_dir / "instance.json" if args.input_dir else args.instance
    meta, adj = load_graph(instance_path)
    search = CliqueSearch(adj, meta["k"], args.seconds)
    found = search.run()
    if found is None:
        raise SystemExit("Exhaustive search proved no clique of the requested size")
    # Defensive computation of the actual pair relations before output.
    if any(not ((adj[u] >> v) & 1) for i, u in enumerate(found) for v in found[i + 1:]):
        raise AssertionError("Internal search invariant failed")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps({"vertices": found, "index_base": 0}, indent=2) + "\n")
    stats = {"task_id": meta["task_id"], "graph_sha256": meta["graph_sha256"],
             "n": meta["n"], "required_size": meta["k"], "found_size": len(found),
             "checked_pairs": len(found) * (len(found) - 1) // 2,
             "search_nodes": search.nodes, "coloring_calls": search.coloring_calls,
             "color_bound_prunes": search.color_prunes,
             "cardinality_prunes": search.cardinality_prunes,
             "elapsed_seconds": time.monotonic() - started,
             "inputs_used": ["instance.json", meta["graph_file"]],
             "saved_witness_read": False}
    if args.stats:
        args.stats.parent.mkdir(parents=True, exist_ok=True)
        args.stats.write_text(json.dumps(stats, indent=2) + "\n")
    print(json.dumps(stats, sort_keys=True))


if __name__ == "__main__":
    main()
