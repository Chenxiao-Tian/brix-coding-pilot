#!/usr/bin/env python3
"""Author-side public-input solver and independent verifier checks.

This validates code and input, not model difficulty or a Harbor execution.
"""
import hashlib
import importlib.util
import itertools
import json
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def check(instance_path, answer):
    meta = json.loads(instance_path.read_text())
    raw = (instance_path.parent / meta["graph_file"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != meta["graph_sha256"]:
        raise ValueError("Input integrity failure")
    vertices = answer.get("vertices") if isinstance(answer, dict) else None
    if answer.get("index_base", 0) != 0 or not isinstance(vertices, list):
        return {"passed": False, "reason": "bad_format"}
    if len(vertices) < meta["k"] or len(set(vertices)) != len(vertices):
        return {"passed": False, "reason": "cardinality"}
    if any(type(v) is not int or not 0 <= v < meta["n"] for v in vertices):
        return {"passed": False, "reason": "vertex_range"}
    missing = 0
    pairs = 0
    for u, v in itertools.combinations(vertices, 2):
        # Independent byte accessor, not the solver's integer-bitset rows.
        byte = raw[u * meta["row_bytes"] + v // 8]
        missing += 1 - ((byte >> (v % 8)) & 1)
        pairs += 1
    return {"passed": missing == 0, "vertices": len(vertices),
            "checked_pairs": pairs, "missing_pairs": missing}


def main():
    spec = importlib.util.spec_from_file_location("clique_reference", ROOT / "solution/solve.py")
    solver = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(solver)
    instance = ROOT / "public/instance.json"
    output = ROOT / "authoring/reference_answer.json"
    stats = ROOT / "authoring/solver_run.json"
    command = [sys.executable, "-B", str(ROOT / "solution/solve.py"), "--instance", str(instance),
               "--output", str(output), "--stats", str(stats), "--seconds", "60"]
    run = subprocess.run(command, capture_output=True, text=True, timeout=70)
    if run.returncode:
        raise RuntimeError(run.stderr or run.stdout)
    good = json.loads(output.read_text())
    positive = check(instance, good)
    if not positive["passed"]:
        raise AssertionError(positive)
    negative = check(instance, {"vertices": good["vertices"][:-1], "index_base": 0})
    nop = check(instance, {"vertices": [], "index_base": 0})
    duplicate = check(instance, {"vertices": good["vertices"][:-1] + good["vertices"][:1], "index_base": 0})
    meta = json.loads(instance.read_text())
    _, adj = solver.load_graph(instance)
    degree_top = sorted(range(meta["n"]), key=lambda v: (adj[v].bit_count(), v), reverse=True)[:meta["k"]]
    top_degree = check(instance, {"vertices": degree_top, "index_base": 0})
    toy = []
    for seed in range(6):
        rng = random.Random(813 + seed)
        n = 11
        rows = [0] * n
        for i in range(n):
            for j in range(i):
                if rng.getrandbits(1):
                    rows[i] |= 1 << j
                    rows[j] |= 1 << i
        maximum = max(len(s) for r in range(n + 1) for s in itertools.combinations(range(n), r)
                      if all((rows[u] >> v) & 1 for u, v in itertools.combinations(s, 2)))
        for target in (maximum, maximum + 1):
            found = solver.CliqueSearch(rows, target, 2).run()
            expected = target <= maximum
            actual = found is not None
            assert actual == expected
            if found is not None:
                assert len(found) >= target
                assert all((rows[u] >> v) & 1 for u, v in itertools.combinations(found, 2))
            toy.append({"seed": seed, "n": n, "true_maximum": maximum,
                        "target": target, "expected_exists": expected,
                        "solver_found": actual, "passed": actual == expected})
    result = {"scope": "Local public-input solver validation; not Harbor and not model trials",
              "original_v1_solved": False, "task_id": meta["task_id"],
              "instance_sha256": hashlib.sha256(instance.read_bytes()).hexdigest(),
              "graph_sha256": meta["graph_sha256"],
              "solver_sha256": hashlib.sha256((ROOT / "solution/solve.py").read_bytes()).hexdigest(),
              "reference_answer_sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
              "solver_command": command, "solver_exit_code": run.returncode,
              "solver_stats": json.loads(stats.read_text()), "independent_positive": positive,
              "negative_short": negative, "negative_duplicate": duplicate,
              "nop_empty": nop, "degree_only_baseline": top_degree,
              "tiny_exhaustive_crosschecks": toy, "all_checks_passed": True,
              "difficulty_calibrated": False, "model_attempts": 0,
              "formal_harbor_oracle_executed": False}
    assert not negative["passed"] and not duplicate["passed"] and not nop["passed"]
    (ROOT / "authoring/local_validation.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"positive": positive, "solver_stats": result["solver_stats"],
                      "negative_passed": not negative["passed"],
                      "duplicate_rejected": not duplicate["passed"],
                      "nop_rejected": not nop["passed"],
                      "toy_crosschecks": len(toy), "all_checks_passed": True}))


if __name__ == "__main__":
    main()
