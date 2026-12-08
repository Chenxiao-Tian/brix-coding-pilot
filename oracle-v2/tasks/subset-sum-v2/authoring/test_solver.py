#!/usr/bin/env python3
"""Cross-check the C++ search against exhaustive Python arithmetic on small instances."""
import itertools
import json
from pathlib import Path
import random
import subprocess
import tempfile


def main():
    root = Path(__file__).resolve().parent.parent
    rng = random.Random(20261208)
    cases = []
    for case_id in range(18):
        n = 4 + case_id % 9
        k = case_id % (n + 1)
        weights = [rng.getrandbits(512) + 1 for _ in range(n)]
        if case_id % 2:
            picked = rng.sample(range(n), k)
            target = sum(weights[i] for i in picked)
        else:
            target = rng.getrandbits(515)
        cases.append((f"random_{case_id}", weights, k, target))
    # All residues are zero, so many false matches must be rejected by full sums.
    collision_weights = [(1 << 64) * x for x in (1, 2, 5, 11, 23, 47, 97, 199, 401, 809)]
    cases.append(("forced_modular_collisions", collision_weights, 5, sum(collision_weights[i] for i in (1, 3, 5, 7, 9))))
    cases.append(("forced_collisions_unsatisfiable", collision_weights, 5, (1 << 64) * 999999))
    cases.append(("zero_selection", [3, 5, 7], 0, 0))
    cases.append(("all_selected", [2**512-1, 2**512-2, 2**512-3], 3, 3*2**512-6))
    results = []
    with tempfile.TemporaryDirectory(prefix="subset-tests-") as temp:
        binary = Path(temp) / "solver"
        subprocess.run(["g++", "-std=c++20", "-O3", str(root / "solution/solver.cpp"), "-o", str(binary)], check=True)
        for name, weights, k, target in cases:
            possible = any(sum(weights[i] for i in indices) == target for indices in itertools.combinations(range(len(weights)), k))
            data = f"{len(weights)} {k}\n{target}\n" + "\n".join(map(str, weights)) + "\n"
            run = subprocess.run([str(binary)], input=data, capture_output=True, text=True, timeout=15)
            if possible:
                assert run.returncode == 0, (name, run.stderr)
                answer = json.loads(run.stdout)["indices"]
                assert len(answer) == len(set(answer)) == k
                assert all(1 <= i <= len(weights) for i in answer)
                assert sum(weights[i-1] for i in answer) == target
            else:
                assert run.returncode == 2, (name, run.stdout, run.stderr)
            diagnostics = json.loads(run.stderr)
            results.append({"case": name, "n": len(weights), "k": k, "expected_solvable": possible, "passed": True, "solver_diagnostics": diagnostics})
    path = root / "evidence/small_instance_crosschecks.json"
    path.write_text(json.dumps({"all_passed": True, "case_count": len(results), "cases": results}, indent=2) + "\n")
    print(json.dumps({"all_passed": True, "case_count": len(results), "forced_collision_rejections": [r["solver_diagnostics"]["full_sum_rejections"] for r in results if r["case"].startswith("forced")]}, indent=2))


if __name__ == "__main__":
    main()
