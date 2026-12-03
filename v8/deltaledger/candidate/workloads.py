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


def splice_block(number):
    """A variable-size directed SCC with mixed scalar vertex labels."""
    start = 12 * (number // 3) + (0, 3, 7)[number % 3]
    return [value if value % 2 == 0 else f"block:{value}"
            for value in range(start, start + 3 + number % 3)]


def splice_seed(case, size):
    edges = []
    if case == "atomic_path_splice":
        edges.extend((vertex, vertex+1) for vertex in range(size-1))
        edges.extend([(-1, 0), (size-1, -2)])
        for index in range(10 * size):
            a = size + 3*index
            edges.extend([(a, a+1), (a+1, a+2), (a+2, a), (-1, a), (a+2, -2)])
    elif case == "atomic_scc_splice":
        blocks = [splice_block(number) for number in range(size)]
        for members in blocks:
            edges.extend(zip(members, members[1:] + members[:1]))
            if len(members) == 5:
                edges.append((members[0], members[2]))
        edges.extend((left[-1], right[0]) for left, right in zip(blocks, blocks[1:]))
        edges.extend([(None, blocks[0][0]), (blocks[-1][-1], "batch-sink")])
        for index in range(40 * size):
            a, b, c = (f"spectator:{3*index+j}" for j in range(3))
            edges.extend([(a, b), (b, c), (c, a), (None, a), (c, "batch-sink")])
    else:
        raise ValueError("Unknown splice family")
    return edges


def splice_transaction(case, size, step):
    sign = 1 if step % 2 == 0 else -1
    if case == "atomic_path_splice":
        pivot = size//4 + ((step//2)*97) % (size//2)
        edits = [((pivot-1, pivot), -sign), ((pivot, pivot+1), -sign),
                 ((pivot-1, pivot+1), sign), ((pivot, 0), sign)]
        delta = Counter()
        for vertex in range(pivot):
            delta[(vertex, pivot)] = -sign
            delta[(pivot, vertex)] = sign
        delta[(-1, pivot)] = -sign
    elif case == "atomic_scc_splice":
        pivot = size//4 + ((step//2)*47) % (size//2)
        previous, moved, following = (splice_block(pivot-1), splice_block(pivot), splice_block(pivot+1))
        edits = [((previous[-1], moved[0]), -sign), ((moved[-1], following[0]), -sign),
                 ((previous[-1], following[0]), sign), ((moved[-1], splice_block(0)[0]), sign)]
        delta = Counter()
        for number in range(pivot):
            for vertex in splice_block(number):
                for destination in moved:
                    delta[(vertex, destination)] = -sign
                    delta[(destination, vertex)] = sign
        for destination in moved:
            delta[(None, destination)] = -sign
    else:
        raise ValueError("Unknown splice family")
    return [("edges", edge, weight) for edge, weight in edits], delta


def gadget_pair(pair):
    """Two variable-size SCCs; scalar labels intentionally mix strings/ints."""
    def label(number):
        return number * 17 + 3 if number % 2 == 0 else f"vertex:{number}"
    left = [label(16 * pair + j) for j in range(4 + pair % 5)]
    right = [label(16 * pair + 8 + j) for j in range(4 + (3 * pair + 1) % 5)]
    edges = set()
    for members in (left, right):
        edges.update(zip(members, members[1:] + members[:1]))
        edges.add((None, members[0]))
        edges.add((members[-1], "global-sink"))
    # Chords vary alternate-path support without assuming a fixed SCC shape.
    if pair % 2:
        edges.add((left[-1], left[1]))
    if pair % 3:
        edges.add((right[1], right[-1]))
    return left, right, edges


def gadget_edits(pair, phase):
    left, right, _ = gadget_pair(pair)
    forward = (left[1], right[2])
    backward = (right[-1], left[0])
    first, second = (left[0], left[1]), (left[1], left[2])
    shortcut = (left[0], left[2])
    return (
        [(forward, 1)],
        [(backward, 1)],
        [(first, -1)],
        [(second, -1)],
        [(shortcut, 1), (forward, -1)],
        [(first, 1), (second, 1), (shortcut, -1)],
        [(backward, -1), (forward, 1)],
        [(forward, -1)],
    )[phase]


def small_graph_closure(edges):
    """Independent path-search oracle used only on <=18-vertex local cases."""
    outgoing = {}
    for source, destination in edges:
        outgoing.setdefault(source, set()).add(destination)
        outgoing.setdefault(destination, set())
    result = set()
    for source in outgoing:
        pending, reached = list(outgoing[source]), set()
        while pending:
            destination = pending.pop()
            if destination not in reached:
                reached.add(destination)
                pending.extend(outgoing[destination])
        result.update((source, destination) for destination in reached)
    return result


def prepare(case, size, steps, directory=None):
    from ivm import Engine
    if steps < 1 or size <= steps:
        raise ValueError("Require size > steps > 0")
    if case in ("atomic_path_splice", "atomic_scc_splice") and size < 4:
        raise ValueError("Splice workload size must be at least four")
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
    elif case == "hub_locality":
        engine = Engine(graph_plan(), directory=directory)
        edges = []
        for i in range(size):
            a, b, c = 3*i, 3*i+1, 3*i+2
            edges.extend([(a, b), (b, c), (c, a), (-1, a), (c, -2)])
        engine.commit("seed", [("edges", edge, 1) for edge in edges])
        transactions = [[("edges", (3*(i//2)+2, 3*(i//2)), -1 if i % 2 == 0 else 1)] for i in range(steps)]
    elif case == "hub_gadgets":
        engine = Engine(graph_plan(), directory=directory)
        edges = set()
        for pair in range(size):
            edges.update(gadget_pair(pair)[2])
        engine.commit("seed", [("edges", edge, 1) for edge in edges])
        transactions = [[("edges", edge, sign) for edge, sign in gadget_edits(step//8, step%8)] for step in range(steps)]
    elif case in ("atomic_path_splice", "atomic_scc_splice"):
        engine = Engine(graph_plan(), directory=directory)
        engine.commit("seed", [("edges", edge, 1) for edge in splice_seed(case, size)])
        transactions = [splice_transaction(case, size, step)[0] for step in range(steps)]
    else:
        raise ValueError("Unknown workload")
    return engine, transactions


def expected(case, size, step):
    if case in ("atomic_path_splice", "atomic_scc_splice"):
        return {"version": step + 2, "deltas": {"r": splice_transaction(case, size, step)[1]}}
    if case == "hub_gadgets":
        pair, phase = divmod(step, 8)
        edges = gadget_pair(pair)[2]
        # Other unchanged pairs preserve this path throughout every transaction.
        # This virtual edge models their sole possible influence on local paths.
        edges.add((None, "global-sink"))
        for previous in range(phase):
            for edge, sign in gadget_edits(pair, previous):
                if sign > 0:
                    edges.add(edge)
                else:
                    edges.remove(edge)
        before = small_graph_closure(edges)
        for edge, sign in gadget_edits(pair, phase):
            if sign > 0:
                edges.add(edge)
            else:
                edges.remove(edge)
        after = small_graph_closure(edges)
        delta = Counter({row: 1 for row in after - before})
        delta.update({row: -1 for row in before - after})
        return {"version": step + 2, "deltas": {"r": delta}}
    if case == "cyclic_periphery":
        sign = -1 if step % 2 == 0 else 1
        return {"version": step + 2, "deltas": {"r": Counter({(vertex, size+1): sign for vertex in range(size+1)})}}
    if case == "dag_local_changes":
        sign = -1 if step % 2 == 0 else 1
        return {"version": step + 2, "deltas": {"r": Counter({(step//2, step//2+1): sign})}}
    if case == "cyclic_stability":
        return {"version": step + 2, "deltas": {"r": Counter()}}
    if case in ("graph_locality", "hub_locality"):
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
    parser.add_argument("--case", choices=["locality", "min_retractions", "durable", "graph_locality", "cyclic_stability", "cyclic_periphery", "dag_local_changes", "hub_locality", "hub_gadgets", "atomic_path_splice", "atomic_scc_splice"], default="locality")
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
