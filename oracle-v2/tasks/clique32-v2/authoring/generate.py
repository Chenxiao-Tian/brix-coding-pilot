#!/usr/bin/env python3
"""Reviewer-only constructor, excluded from the agent environment.

The constructor guarantees existence. The independent reference solver must
discover a valid clique from graph bytes and never loads this file or seed.
"""
import argparse
import hashlib
import json
import random
from pathlib import Path


def construct(directory: Path, n: int, k: int, seed: int):
    directory.mkdir(parents=True, exist_ok=True)
    if any(directory.iterdir()):
        raise ValueError("Refusing to overwrite a nonempty input directory")
    rng = random.Random(seed)
    adjacency = [0] * n
    for i in range(n):
        for j in range(i):
            if rng.getrandbits(1):
                adjacency[i] |= 1 << j
                adjacency[j] |= 1 << i
    planted = rng.sample(range(n), k)
    for i, u in enumerate(planted):
        for v in planted[i + 1:]:
            adjacency[u] |= 1 << v
            adjacency[v] |= 1 << u
    width = (n + 7) // 8
    raw = b"".join(row.to_bytes(width, "little") for row in adjacency)
    (directory / "graph.bin").write_bytes(raw)
    meta = {"task_id": "brix-explicit-graph-clique32-v2.0", "n": n, "k": k,
            "row_bytes": width, "graph_file": "graph.bin",
            "graph_sha256": hashlib.sha256(raw).hexdigest(),
            "encoding": "row-major adjacency; little bit order within each byte; no header",
            "directed": False, "self_loops": False,
            "construction_distribution": "G(n,1/2), then complete an independent k-set"}
    (directory / "instance.json").write_text(json.dumps(meta, indent=2) + "\n")
    # The authoring record contains construction metadata, but not the answer.
    # Success is established again by a public-input search in solution/.
    top = sorted(range(n), key=lambda v: (adjacency[v].bit_count(), v), reverse=True)[:k]
    return {"seed": seed, "n": n, "k": k, "graph_sha256": meta["graph_sha256"],
            "undirected_edges": sum(row.bit_count() for row in adjacency) // 2,
            "top_degree_vertices_form_clique": all((adjacency[u] >> v) & 1 for i, u in enumerate(top) for v in top[i + 1:]),
            "top_degree_missing_pairs": sum(not ((adjacency[u] >> v) & 1) for i, u in enumerate(top) for v in top[i + 1:]),
            "reference_solver_uses_seed": False,
            "original_v1_results_inherited": False,
            "difficulty_calibrated": False}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--record", type=Path, required=True)
    p.add_argument("--n", type=int, default=1024)
    p.add_argument("--k", type=int, default=32)
    p.add_argument("--seed", type=int, default=202612080901)
    a = p.parse_args()
    result = construct(a.output, a.n, a.k, a.seed)
    a.record.parent.mkdir(parents=True, exist_ok=True)
    a.record.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))
