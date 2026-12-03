# Brix pilot v4: contract and provenance audit

Date: 2026-12-03. Scope: file and source inspection, independent read-only hash
calculation, and proposed wording. This audit did not execute submitted
patches, rerun the grading suite, or establish model difficulty.

## Findings requiring release action

### 1. The task and rubric need the same observable contract

The old `candidate/TASK.md` says the hierarchy comes from a lazy adapter and
requires cheap first output and active-path bookkeeping. `reviewer/rubric_v3.md`
adds a precise one-sibling renderer bound and exception distinctions that are
not as explicit in the candidate brief. The intended requirement is reasonable,
but v4 should give prospective solvers the contract they are judged against.

Use `TASK_v4_proposed.md` as a concise, self-contained clarification. Keep the
old task and v3 records intact. Do not call historical submissions prospective
v4 trials, or retroactively assert they saw this expanded brief.

### 2. Builtin `list` has a deliberate new role

The original signature is `RenderTree(node, style=CONT_STYLE, childiter=list,
maxlevel=None)`. With that signature, the implementation cannot distinguish
an omitted argument from the caller explicitly passing the builtin `list`.
Reference v2 skips calling `list` in both cases.

The parent has chosen to preserve that signature and define both cases as the
order-preserving streaming path. This is fair if stated before evaluation.
Keep custom callables, including `lambda xs: list(xs)`, executable with their
normal effects; do not count their deliberate buffering against the default
path guarantee. Describe this as an integration requirement and a documented
side-effect change, not complete historical semantic equivalence. Verify
default, explicit builtin list, and explicit materializing wrapper separately.

### 3. Adapter and lifetime assumptions need a boundary

The current fixtures accept node-like objects with a one-shot `children`
iterable. That is an extension beyond ordinary `Node.children`, which returns
a tuple. The candidate should know that children may have no length or indexing,
that each operation owns a fresh stream, and that inputs are finite acyclic
trees. Do not introduce requirements for replaying an exhausted stream,
concurrent mutation, cyclic graphs or arbitrary unsupported node objects.

The lookahead count measures successful sibling items consumed, not every
`next()` call: a one-item stream can legitimately require a second call to
discover exhaustion. Opening a sibling's subtree is a separate effect from
obtaining the sibling reference.

### 4. Compatibility must be precise

The original postorder implementation checks a batch of siblings before
descending. The new task intentionally allows demand-driven `stop` calls and
requires no duplicate reporting for considered DFS nodes. State this change.

Do not require BFS/ZigZag feature expansion merely because a shared base class
is modified. Do check for newly introduced regressions. Keep `maxlevel`
conventions per API: DFS and rendering have different historical root behavior
at nonpositive limits. Scope review should assess causal need, not a fixed
number or exact list of changed files.

### 5. Automatic gates do not complete acceptance

Retain separate B1-B8 technical results and E1-E4 review. In particular:

- A finite wide-stream probe is evidence of an eager-read bug, not an asymptotic
  space proof. E1 needs retained-state reasoning.
- A changed test file and a passing suite do not prove regression quality.
  E3 needs inspection and a meaningful baseline failure; skipped cases and
  original public failures cannot be counted as new coverage.
- A reasonable alternative implementation must be able to pass without
  matching reference structure or private helper names.
- Human/upstream maintainer review and customer suitability remain distinct
  from AI-assisted engineering review.

### 6. Delivery rights must not be overstated

`candidate/LICENSE` is the full upstream Apache-2.0 text. It should remain
with redistributed upstream source. Its modification-notice provisions are
relevant when distributing modified source; mark newly changed reference
files and retain original notices rather than attaching a blanket new license
to everything in the kit.

No commercial-use agreement for the new pilot material, exclusive ownership,
or customer purchase appears in the inspected artifacts. The source license
does not establish those separate business terms. The sample card should
state that upstream attribution is included and original-pilot commercial
terms are to be agreed with Brix. No license should be invented for third-party
material or promised in the user's name.

## Provenance checks actually completed

The independent script saved `provenance_check.json` alongside this audit.

| Check | Observation | Limit |
|---|---|---|
| Candidate SHA-256 manifest | 35/35 entries match local files | Checks against bundled fingerprints, not a fresh PyPI RECORD retrieval |
| Runtime and frozen upstream Git blobs | 108/108 entries match stored blob IDs | Does not authenticate the remote tag or ownership |
| Standalone candidate ZIP vs candidate inside review kit | No file-content differences | Comparison before any new v4 task edits |
| Runtime source count | 33 Python files are recorded in upstream manifest | This is a runtime snapshot, not the whole upstream git checkout |
| Distribution/runtime versions | METADATA says 2.13.0; runtime constant says 2.12.1 | Existing PROVENANCE already correctly preserves and explains this |
| Upstream license | Apache-2.0 text and metadata present | No new legal conclusion about original pilot commercial terms |

The old `upstream_audit/README.md` names a historically pinned release commit;
the candidate provenance says no git commit was asserted for its original
wheel extraction. Those are different provenance layers, not proof of a fresh
remote check. New documentation should say what was rechecked locally and
leave the historical source statement qualified.

## Historical observations that require current replay before new claims

- Eight calibration controls and separate historical C result.
- Reference v2 vs C sibling reads, including exactly when measurement occurs.
- Original/patch submitted-suite totals.
- Upstream pytest and doctest totals, reported as separate units.
- New tests' failure causes on the original snapshot.

The old report already admits that historical A/B/C shared a filesystem and
did not record independently audited deployment identity, metering or complete
tool trajectories. Preserve that limitation. Replaying these patches does not
create new model attempts or calibrated pass rates.

## Suitable business framing

The strongest concrete claim is the ability to package a real codebase task
with observable integration contracts and an auditable review process. If the
paired demonstration reproduces, it shows why identical output and green
ordinary tests can coexist with an unwanted data-access side effect. This
supports a technical discussion about data usefulness; it does not establish
frontier-level difficulty, training improvement, commercial demand or acceptance.

## Addendum: independent official-wheel verification completed

A subsequent permitted, normal `pip download` from the official PyPI index
completed on 2026-12-03. The downloaded wheel's SHA-256 matches the official
project page and the independently retrieved official JSON API. All 37 hashed
RECORD entries and their sizes verify. All 33 runtime Python sources, LICENSE
and METADATA (35 files total) are byte-identical to the immutable original
candidate extraction; there are no missing or extra runtime source paths.

This strengthens the earlier local-fingerprint observation to a fresh official
release comparison for those 35 files. It also confirms that the 2.13.0
distribution / 2.12.1 runtime-literal discrepancy exists in the official wheel.
It does not authenticate the separate frozen upstream test tree's remote Git
source. See `OFFICIAL_RELEASE_VERIFICATION.md`, `official_release_check.json`
and `verify_official_wheel.py` for sources, acquisition times and per-file data.

