# ReplicaTree candidate

Read `TASK.md`, then implement the `replicatree` package. The dense starter
implements semantics but does not meet the published resource workloads.

Run public tests:

```sh
PYTHONPATH=. python -m unittest discover -s tests -v
```

Run a small public workload:

```sh
PYTHONPATH=. python -c "from replicatree import Engine; import workloads; e, run, verify, meta = workloads.prepare(Engine, 'retroactive', small=True); run(); print(verify())"
```

Set `small=False` for full sizes. A trustworthy resource measurement needs a
fresh process and OS accounting; the private evaluator supplies that runner.
Add your own tests under `submission_tests/`, and include a work log describing
your implementation, commands, observed results, and any known limitations.

This is an original benchmark candidate, not a compatibility claim for an
existing CRDT library or a claim that any target model has failed it.
