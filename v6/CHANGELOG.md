# Version history

## v6 / 6.0.0

Adds recursive graph-derived relations to the transaction engine. Cyclic data graphs, removal of alternate paths, component changes, nested recursive views and downstream relational consumers share the same atomic boundary. Four additional graph workloads exercise localized changes against large retained results. The independent evaluator adds graph and exact-string recovery checks. Candidate inputs and the scored evaluator were frozen before the new exploratory batch.

Repairs an exact-string codec defect in the supplied storage infrastructure before giving it to any v6 solver. The defect is disclosed in the private v5 history and is not retroactively used to alter old model grades.

Distributes candidate-only ZIP and tar.gz with SHA-256 manifests. Reference code, private tests and model submissions are kept in the review distribution. Existing v4 repository history remains unchanged.

## v5 / 5.0.0 — superseded exploratory baseline

Introduced an original incremental materialized-view engine with bag semantics, shared query DAGs, joins, grouping, exact transaction retries and recovery. Three fresh-context exploratory final submissions all passed its 29 automatic tests and three resource workloads. The version is retained privately as history and is not claimed to satisfy the intended difficulty target.

## v4 — archived anytree pilot

The earlier traversal/lazy-reading pilot remains under `../kit/` and `../deliverables/`. Feedback from actual model runs showed that its instructions and localized scope made it too easy for the intended use. Its engineering evidence is preserved; it is not relabeled as a v6 model evaluation.
