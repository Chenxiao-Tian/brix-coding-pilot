# Brix explicit graph clique32 candidate

This package is the solver-facing input for one fixed mathematical search
task: find any clique of at least 32 vertices in the published 16,384-vertex
undirected graph.

## Layout

- `public/TASK.md`: the frozen English problem and acceptance conditions.
- `public/instance.json`, `public/graph.bin`: the entire explicit instance.
- `public/graph.py`: dependency-free Python bitset reader.
- `public/check_answer.py`: public exact verifier.
- `public/FROZEN_PROTOCOL.json`: the recorded internal trial protocol.
- `public/ENVIRONMENT.json`: actual runtime metadata for that trial.
- `TASK_CN.md`: Chinese reading copy, with no extra acceptance conditions.
- `FREEZE.json`: frozen input, controller and dispatch-template identities.
- `controller.py`, `DISPATCH_TEMPLATE.txt`: original trial infrastructure,
  retained for audit; the controller's runtime paths are host-specific.

## Local reading and checking

Python 3.12 is sufficient for the reader and verifier. Optional solving
libraries in the recorded environment are listed in `ENVIRONMENT.json`.
Run, from the unpacked package root:

```bash
python3 public/check_answer.py /absolute/path/to/answer.json
```

Or use `load_graph` from `public/graph.py`. All 33,554,432 graph bytes are
included. There is no external download needed to define or check the
mathematical instance.

The original command controller binds this `public/` directory as `/task`
and one attempt's work directory as `/work`. Reproducing that controller
requires Linux, bubblewrap, taskset, and the recorded Python toolchain.
For a different machine, adapt the orchestration paths in a separately
identified run; do not claim the original environment remained identical.
The graph and acceptance conditions are independent of the orchestration
paths.

No witness, constructor randomness, competing solver output, or private
review material is included in the candidate package. Do not give the
answer-bearing review archive to a fresh solver.

Internal three-attempt results, if supplied separately, are not an
attestation of an official Brix/Google or Harbor/Codex evaluation. The
client brief's four-run requirement is separate from the user's current
three-independent-failures criterion.
