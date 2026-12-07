# Frozen internal evaluation protocol

Three fresh solver contexts will receive the same public candidate bytes.
The task is to find a valid exact solution. Solver dispatches do not inherit
design discussions, retained witnesses, previous solver output, or the
selection objective. The parent will not supply mathematical hints during
an attempt. Neutral timing notices and recovery from platform interruption
within the original clock are allowed and recorded.

Each attempt is registered before dispatch, with an original 3,600-second
elapsed allowance and an immutable UTC deadline. Voluntary early finalization
is allowed. The requested model is the inherited parent configuration
(not independently exported by the serving backend); no model or reasoning override is made.
The environment does not export an independent serving-identity or complete
token-usage attestation. There is no explicit numerical token cap.

The controller captures command arguments, start and end times, exit status,
stdout and stderr bytes with SHA-256 hashes, and before/after writable-file
manifests. Source-like files at most 2 MiB are archived by content hash.
Manifests are observations, not atomic snapshots of every byte a process read.

Controlled commands run in bubblewrap user/PID/IPC/UTS namespaces with only
system libraries, a read-only task, read-only added dependencies, and the
attempt's writable directory. Other attempts, the reference, the parent's
home and its environment variables are not mounted. This filesystem boundary
was checked before trial. A separate network namespace is unavailable on
this host; the host network policy applies. Solver contexts are instructed to
run local commands only through this controller. This is not an attestation
that every possible model tool is physically confined to the process sandbox.

Commands may use all available tools and self-authored algorithms. Libraries
use two threads by default, which the solver can override. No exclusive CPU
or RAM reservation is claimed. The three attempts can run concurrently.
Command timeouts are bounded by the remaining original clock, subject to OS
scheduling latency. Interrupts terminate the controlled process group and
the wrapper attempts to close the receipt. Any unclosed lifecycle is reported.

At finalization, wait for active commands, seal the work directory, hash the
submitted files, and compare pre/post observations. Check every explicit final
coefficient vector with the public checker and a separately written evaluator.
Also check concrete matrices or concrete factors by exact binary rank and
affine-space membership, recovering coefficients by linear algebra when needed.
Review source, reports, final messages, and command output for all other explicit
accepted witnesses. Noncanonical representations are converted if unambiguous.
No extra acceptance condition can be added after the freeze.

An attempted computation ending without any accepted explicit witness (a valid
binary coefficient vector, or a concrete low-rank matrix/factorization whose
affine membership is established)
can be classified as a completed mathematical failure after review. Missing
work, unresolved platform interruptions, a broken environment, or grader
defects cannot by themselves establish a failure. A resumed original context
remains the same attempt. Controls, audits, and regrading create zero attempts.
Any successful attempt disqualifies this frozen instance from the all-three-
failed criterion; success is retained, and results from different versions
are never combined.

This is an internal same-instance test. It does not certify official Brix,
Google, FrontierCode, Harbor, or Terminal-Bench acceptance. Three observed
failures are not a universal hardness theorem, an impossibility proof, or an
equivalence to computing a Ramsey number. Reference construction is not a
solve from public input. The instance may have multiple valid solutions.
