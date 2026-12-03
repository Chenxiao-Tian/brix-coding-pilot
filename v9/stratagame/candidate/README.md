# StrataGame candidate

Read [TASK.md](TASK.md), then implement `stratagame.solve(problem)`.
The incomplete scaffold raises `NotImplementedError`.

```bash
python -m unittest public_tests -v
```

For workload inputs, import `make_problem` from `workloads`. Run each full
problem in a fresh process when measuring CPU and peak resident memory.
The execution budget for submitted code is separate from the time or token
budget allowed to a coding agent.

The output is a complete policy certificate for both players. Any correct
policy is accepted; it need not match an example or a preferred reference.
The public checks intentionally use small states so that their assertions can
be independently understood and extended.

This is an original coding benchmark candidate. It is not an unpublished
FrontierCode reconstruction or a claim that a particular model has failed.
