#!/usr/bin/env python3
"""Run references with only public data and solution files; not a Docker sandbox."""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import time


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    results = []
    with tempfile.TemporaryDirectory(prefix="brix-reference-check-") as work:
        work = Path(work)
        for task in sorted((args.root / "tasks").iterdir()):
            if not task.is_dir():
                continue
            area = work / task.name
            app, solution, logs = area / "app", area / "solution", area / "logs"
            shutil.copytree(task / "environment" / "data", app / "data")
            shutil.copytree(task / "solution", solution)
            env = os.environ.copy()
            env.update(APP_DIR=str(app), SOLUTION_DIR=str(solution), PYTHONDONTWRITEBYTECODE="1")
            started = time.monotonic()
            run = subprocess.run(["bash", str(solution / "solve.sh")], cwd=app, env=env,
                                 capture_output=True, text=True, timeout=300)
            wall = time.monotonic() - started
            logs.mkdir(parents=True)
            (logs / "solution.stdout.txt").write_text(run.stdout)
            (logs / "solution.stderr.txt").write_text(run.stderr)
            verify = [sys.executable, "-B", str(task / "tests" / "verify.py"),
                      "--answer", str(app / "answer.json"), "--tests", str(task / "tests")]
            def grade(name):
                log = logs / name
                r = subprocess.run(verify + ["--logs", str(log)], capture_output=True, text=True, timeout=60)
                reward = (log / "reward.txt").read_text().strip() if (log / "reward.txt").exists() else None
                metrics = json.loads((log / "metrics.json").read_text()) if (log / "metrics.json").exists() else None
                return {"exit_code": r.returncode, "reward": reward, "metrics": metrics, "stderr": r.stderr}
            positive = grade("positive")
            if run.returncode != 0 or positive["reward"] != "1":
                raise RuntimeError(json.dumps({"task": task.name, "run": run.stderr, "positive": positive}))
            correct = (app / "answer.json").read_bytes()
            answer_sha = hashlib.sha256(correct).hexdigest()
            (app / "answer.json").write_text("{}\n")
            negative = grade("invalid")
            (app / "answer.json").unlink()
            nop = grade("nop")
            if negative["reward"] != "0" or nop["reward"] != "0":
                raise RuntimeError("Verifier accepted a negative control: " + task.name)
            entry = {"task": task.name, "solution_exit_code": run.returncode,
                     "solution_wall_seconds": wall, "answer_sha256": answer_sha,
                     "positive": positive, "invalid_answer": negative, "nop": nop,
                     "solution_stdout": run.stdout, "solution_stderr": run.stderr}
            results.append(entry)
            print(json.dumps(entry), flush=True)
    report = {"checked_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
              "scope": "Local subprocess recheck, not Harbor or container validation; no model trials.",
              "python": sys.version, "platform": platform.platform(), "results": results,
              "all_local_checks_passed": True, "harbor_oracle_confirmed": False,
              "v1_results_apply_to_v2": False}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
