#!/usr/bin/env python3
"""Compile and run an exact solver using only the public JSON instance."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--instance", type=Path, default=Path("/app/instance.json"))
    p.add_argument("--output", type=Path, default=Path("/app/answer.json"))
    p.add_argument("--timeout", type=float, default=120)
    args = p.parse_args()
    instance = json.loads(args.instance.read_text())
    n, k = instance["n"], instance["k"]
    weights = [int(x) for x in instance["weights_decimal"]]
    target = int(instance["target_decimal"])
    if type(n) is not int or type(k) is not int or not 0 <= k <= n <= 46:
        raise ValueError("This resource-bounded solver supports 0 <= k <= n <= 46; v1 n=512 is not supported.")
    if len(weights) != n or any(x <= 0 for x in weights):
        raise ValueError("invalid public weights")
    source = Path(__file__).with_name("solver.cpp")
    with tempfile.TemporaryDirectory(prefix="subset-oracle-") as tmp:
        binary = Path(tmp) / "mitm"
        subprocess.run(["g++", "-std=c++20", "-O3", "-DNDEBUG", str(source), "-o", str(binary)], check=True, timeout=90)
        data = f"{n} {k}\n{target}\n" + "\n".join(map(str, weights)) + "\n"
        run = subprocess.run([str(binary)], input=data, text=True, capture_output=True, timeout=args.timeout)
        if run.stderr:
            print(run.stderr.rstrip(), file=__import__("sys").stderr)
        if run.returncode:
            raise RuntimeError(f"solver exited {run.returncode}; no output answer written")
        answer = json.loads(run.stdout)
        indices = answer["indices"]
        if not (len(indices) == len(set(indices)) == k and all(type(i) is int and 1 <= i <= n for i in indices)):
            raise RuntimeError("solver returned invalid indices")
        if sum(weights[i - 1] for i in indices) != target:
            raise RuntimeError("solver returned a residue collision, not an exact solution")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        temp_output = args.output.with_suffix(args.output.suffix + ".tmp")
        temp_output.write_text(json.dumps(answer, indent=2) + "\n")
        os.replace(temp_output, args.output)
        print(f"Wrote {len(indices)} exact indices to {args.output}")


if __name__ == "__main__":
    main()
