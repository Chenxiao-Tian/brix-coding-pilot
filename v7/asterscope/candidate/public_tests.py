#!/usr/bin/env python3
"""Public semantic examples. Does not certify the full scale requirement."""
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
source = (HERE/"sample.jsonl").read_text()
expected = [json.loads(line) for line in (HERE/"sample.expected.jsonl").read_text().splitlines()]
def same(a,b):
    if type(a) is not type(b):
        return False
    if type(a) is dict:
        return a.keys() == b.keys() and all(same(a[k],b[k]) for k in a)
    if type(a) is list:
        return len(a) == len(b) and all(same(x,y) for x,y in zip(a,b))
    return a == b
run = subprocess.run([sys.executable,str(HERE/"main.py")],input=source,text=True,capture_output=True,timeout=20)
assert run.returncode == 0, run.stderr
actual = [json.loads(line) for line in run.stdout.splitlines()]
assert len(actual) == len(expected),(len(actual),len(expected))
for i,(a,b) in enumerate(zip(actual,expected)):
    assert same(a,b),{"line":i+1,"actual":a,"expected":b}
print(f"PASS: {len(expected)} public semantic commands")
