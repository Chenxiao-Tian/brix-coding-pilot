"""Public resource workload families. These specify observable work, not a solver.

Run from this directory: python workloads.py --case locality --size 80000 --steps 600
The reviewer controls timing and limits separately; these values are diagnostics.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import resource
import tempfile
import time


def locality_plan():
    return {
        "sources": {"l": 2, "r": 2},
        "nodes": [
            {"id": "j", "op": "left_join", "left": "l", "right": "r", "left_on": [0], "right_on": [0]},
            {"id": "p", "op": "project", "input": "j", "columns": [0, 1]},
            {"id": "d", "op": "distinct", "input": "p"},
            {"id": "u", "op": "union", "inputs": ["p", "d", "p"]},
            {"id": "g", "op": "group", "input": "u", "keys": [0], "value": 1},
            {"id": "total", "op": "group", "input": "p", "keys": [], "value": 1},
            {"id": "self", "op": "join", "left": "p", "right": "p", "left_on": [0], "right_on": [0]},
        ],
        "outputs": ["j", "g", "total", "self"],
    }


def min_plan():
    return {"sources": {"s": 2}, "nodes": [{"id": "g", "op": "group", "input": "s", "keys": [], "value": 1}], "outputs": ["g"]}


def graph_plan():
    return {"sources": {"edges": 2}, "nodes": [{"id": "r", "op": "reach", "input": "edges"}], "outputs": ["r"]}


def prepare(case, size, steps, directory=None):
    from ivm import Engine
    if steps < 1 or size <= steps:
        raise ValueError("Require size > steps > 0")
    if case in ("locality", "durable"):
        engine = Engine(locality_plan(), directory=directory)
        engine.commit("seed", [("l", (i, i), 1) for i in range(size)] + [("r", (i, 0), 1) for i in range(size)])
        transactions = [[("l", (i, i), -1), ("l", (i, size + i), 1), ("r", (i, 0), -1), ("r", (i, 1), 1)] for i in range(steps)]
    elif case == "min_retractions":
        engine = Engine(min_plan(), directory=directory)
        engine.commit("seed", [("s", (i, i), 2) for i in range(size)])
        transactions = [[("s", (i, i), -2), ("s", (i, size + i), 2)] for i in range(steps)]
    elif case == "graph_locality":
        engine = Engine(graph_plan(), directory=directory)
        edges = [(3*i, 3*i+1) for i in range(size)] + [(3*i+1, 3*i+2) for i in range(size)] + [(3*i+2, 3*i) for i in range(size)]
        engine.commit("seed", [("edges", edge, 1) for edge in edges])
        transactions = [[("edges", (3*(i//2)+2, 3*(i//2)), -1 if i % 2 == 0 else 1)] for i in range(steps)]
    elif case == "cyclic_stability":
        if size % 2 == 0:
            raise ValueError("Cyclic workload size must be odd")
        engine = Engine(graph_plan(), directory=directory)
        edges = [(i, (i+1) % size) for i in range(size)] + [(i, (i+2) % size) for i in range(size)]
        engine.commit("seed", [("edges", edge, 1) for edge in edges])
        transactions = [[("edges", (i//2, (i//2+1) % size), -1 if i % 2 == 0 else 1)] for i in range(steps)]
    elif case == "cyclic_periphery":
        engine = Engine(graph_plan(), directory=directory)
        edges = [(i, (i+1) % size) for i in range(size)] + [(i, (i+2) % size) for i in range(size)] + [(size, 0), (0, size+1)]
        engine.commit("seed", [("edges", edge, 1) for edge in edges])
        transactions = [[("edges", (0, size+1), -1 if i % 2 == 0 else 1)] for i in range(steps)]
    elif case == "dag_local_changes":
        engine = Engine(graph_plan(), directory=directory)
        edges = [(i, i+1) for i in range(size-1)] + [(i, i+2) for i in range(size-2)]
        engine.commit("seed", [("edges", edge, 1) for edge in edges])
        transactions = [[("edges", (i//2, i//2+1), -1 if i % 2 == 0 else 1)] for i in range(steps)]
    else:
        raise ValueError("Unknown workload")
    return engine, transactions


def expected(case, size, step):
    if case == "cyclic_periphery":
        sign = -1 if step % 2 == 0 else 1
        return {"version": step + 2, "deltas": {"r": Counter({(vertex, size+1): sign for vertex in range(size+1)})}}
    if case == "dag_local_changes":
        sign = -1 if step % 2 == 0 else 1
        return {"version": step + 2, "deltas": {"r": Counter({(step//2, step//2+1): sign})}}
    if case == "cyclic_stability":
        return {"version": step + 2, "deltas": {"r": Counter()}}
    if case == "graph_locality":
        a = 3*(step//2); b=a+1; c=a+2
        lost = {(a,a), (b,a), (b,b), (c,a), (c,b), (c,c)}
        sign = -1 if step % 2 == 0 else 1
        return {"version": step + 2, "deltas": {"r": Counter({row: sign for row in lost})}}
    before = size * (size - 1) // 2 + size * step
    if case in ("locality", "durable"):
        return {"version": step + 2, "deltas": {
            "j": Counter({(step, step, step, 0): -1, (step, size + step, step, 1): 1}),
            "g": Counter({(step, 3, 3 * step, step): -1, (step, 3, 3 * (size + step), size + step): 1}),
            "total": Counter({(size, before, step): -1, (size, before + size, step + 1): 1}),
            "self": Counter({(step, step, step, step): -1, (step, size + step, step, size + step): 1}),
        }}
    return {"version": step + 2, "deltas": {"g": Counter({(2 * size, 2 * before, step): -1, (2 * size, 2 * (before + size), step + 1): 1})}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=["locality", "min_retractions", "durable", "graph_locality", "cyclic_stability", "cyclic_periphery", "dag_local_changes"], default="locality")
    parser.add_argument("--size", type=int, default=80000)
    parser.add_argument("--steps", type=int, default=600)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        started = time.process_time()
        engine, transactions = prepare(args.case, args.size, args.steps, directory if args.case == "durable" else None)
        initialization = time.process_time() - started
        started = time.process_time()
        for step, batch in enumerate(transactions):
            actual = engine.commit(f"step-{step}", batch)
            if actual != expected(args.case, args.size, step):
                raise AssertionError(f"Incorrect receipt at step {step}")
        elapsed = time.process_time() - started
        print(json.dumps({"case": args.case, "size": args.size, "steps": args.steps, "initialization_cpu_s": initialization, "commit_and_check_cpu_s": elapsed, "peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}, indent=2))
        engine.close()


if __name__ == "__main__":
    main()
