# Frozen exact factorization candidate

Task: `brix-certified-integer-factorization-v1.0`.

Read `candidate/TASK.md` and `candidate/instance.json`. This solver-facing
archive contains the original public task, full supplied mathematical library,
runtime and public checker. The reference answer and private review material
are excluded. The frozen task identity is SHA-256
`c028e24722a70251f70ab00609fa6b628c33846f57c117ce76ac70a8b42ed737` for the actual pre-dispatch `FREEZE.json`.

On the recorded Linux / Python 3.12 environment, preserve the executable bit
on `capsule/deny_network`, then the generic launch form is:

```sh
python3 capsule/launch.py --candidate candidate --read-only-project --timeout 30 -- python3 -I -S runtime/python.py runtime/preflight.py
python3 capsule/launch.py --candidate candidate --read-only-project --timeout 60 -- python3 -I -S runtime/python.py check_answer.py answer.json
```

The null initial answer is deliberately not solved. The public mathematical
contract, exact instance and runtime must remain unchanged in a new evaluation.
Registered independent attempts use separate identical candidate copies and
fixed entry points, with their own requested 3,600-second budgets after preflight.
This candidate archive itself makes no claim about any model outcome.
