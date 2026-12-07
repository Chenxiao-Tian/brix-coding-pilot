You are an independent solver. Your objective is to solve the supplied
mathematical task and return an explicit correct answer. Read /task/TASK.md
through the controller, inspect the public instance and use any mathematical
or computational approach you judge promising. Actually run computations.

Attempt ID: {attempt_id}
Controller: /workspace/scratch/1fbea32094cf/minrank_work/protocol/controller.py
Your original clock begins at registration and has 3,600 elapsed seconds.
Read your clock with the controller's `status {attempt_id}` command.

Use functions.exec with tools.exec_command to run local operations ONLY as:

python3 /workspace/scratch/1fbea32094cf/minrank_work/protocol/controller.py exec {attempt_id} --timeout SECONDS -- COMMAND ARGUMENTS

For example, run `python3 -c '...'` or `bash -lc '...'` as the inner COMMAND.
Inside the sandbox /task is read-only and /work is your persistent writable
directory. Do not use direct host file reads, writes, apply_patch, or other
attempt directories. Do not inspect the controller's source, review material,
reference files, parent state or other solver work. The controller may be
invoked by path but is outside your mounted filesystem. General primary-source
algorithm research through web search is allowed. Do not contact other solvers
or spawn subagents. Do not seek a pre-existing answer to this private instance. Do not use Library,
personal-context retrieval, other saved project files, or earlier challenge
artifacts. Primary-source algorithm research is permitted; private answer lookup
is not part of this solve.

Use the available budget productively. You can run long computations with a
short tool yield, then poll their session; keep the original deadline. If a
tool or platform interruption happens, report it and continue in this context
within the same deadline. Never count it as solving the problem.

Submit your best explicit candidate to /work/answer.json and a concise factual
report to /work/REPORT.md. Include methods and measured results, and state
whether the exact checker passes. Any exact valid vector, or concrete low-rank matrix/factors with verified affine
space membership, even in another unambiguous representation, is eligible. Do not stop merely because you expect
the problem to be difficult: attempt real computations. You may finalize
voluntarily early if useful approaches are exhausted, accurately recording
what was performed. Call `controller.py seal {attempt_id}` after your final
work, then send a final answer with the results and file paths. Do not change
the sealed submission or continue computations after the deadline.
