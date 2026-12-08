#!/usr/bin/env python3
"""Fail CI unless each official Harbor trial has the required exact reward."""
import argparse
import json
from pathlib import Path


def main():
    p = argparse.ArgumentParser()
    p.add_argument("jobs", type=Path)
    p.add_argument("--expected", type=int, choices=[0, 1], required=True)
    p.add_argument("--count", type=int, default=3)
    args = p.parse_args()
    found = []
    for file in sorted(args.jobs.rglob("result.json")):
        data = json.loads(file.read_text())
        if "verifier_result" not in data:
            continue
        verifier = data.get("verifier_result") or {}
        rewards = verifier.get("rewards") or {}
        found.append({"file": str(file), "task_name": data.get("task_name"),
                      "exception_info": data.get("exception_info"), "rewards": rewards})
    print(json.dumps(found, indent=2))
    assert len(found) == args.count, f"Expected {args.count} completed trials, found {len(found)}"
    for trial in found:
        assert trial["exception_info"] is None, trial
        assert trial["rewards"] and all(float(v) == args.expected for v in trial["rewards"].values()), trial


if __name__ == "__main__":
    main()
