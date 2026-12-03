# DeltaLedger — Brix v8 candidate

An original synthetic software-engineering task: upgrade a working materialized-view batch service for incremental, recoverable transactions with recursive graph views.

**Start with [TASK.md](TASK.md).** The starter uses full recomputation and treats transaction IDs as diagnostic labels. It supports small valid batches, source/view snapshots, framed journaling, and restart. The target contract adds durable exact retry behavior and a demanding localized-update resource envelope while preserving all relational semantics.

## Run

Python 3.11+ with the standard library is sufficient; the release verification uses CPython 3.12 on Linux. No installation, API key, model access or service is required.

```bash
python -m unittest discover -s tests -v
python workloads.py --case locality --size 80000 --steps 600
python workloads.py --case min_retractions --size 120000 --steps 1000
python workloads.py --case durable --size 12000 --steps 150
python workloads.py --case graph_locality --size 12000 --steps 600
python workloads.py --case cyclic_stability --size 701 --steps 400
python workloads.py --case cyclic_periphery --size 701 --steps 300
python workloads.py --case dag_local_changes --size 1200 --steps 300
python workloads.py --case hub_locality --size 12000 --steps 300
python workloads.py --case hub_gadgets --size 3000 --steps 320
python workloads.py --case atomic_path_splice --size 1200 --steps 300
python workloads.py --case atomic_scc_splice --size 300 --steps 240
```

Resource commands can take much longer on the legacy full-recomputation implementation. Use a small size while developing; final acceptance uses the frozen sizes in TASK.md.

Only `ivm/` and added `submission_tests/` are solver-editable. The storage helper is usable infrastructure; keep its documented external frame compatibility even if you replace its implementation. Nothing in the task requires a particular internal data structure or propagation algorithm.

## Package boundary

Give this export alone to a fresh solver. Do not mount a reviewer bundle, private grading files, previous solver attempts or the historical v4 repository. The v4 repository includes published solutions. A directory-name convention alone is not an access control.

There is one task here. Passing public tests is not the full acceptance result. Model difficulty has to be measured under the evaluator's recorded configuration and budget.
