# Sample card — sympy-let-v12

## Task

Implement a native `Let(bindings, body)` feature in the supplied complete SymPy 1.14.0 installed-source distribution. Ordered lexical binding must compose with free substitution, scalar and fixed-shape matrix expressions, alpha handling, reconstruction, compact first/second differentiation, native CSE, and numerical code generation. Existing selected regression behavior must be preserved.

The public contract fixes observable semantics and resource workloads. It permits alternative correct representations and algorithms. Source length and generated AST shape are not acceptance criteria. Numerical namespaces supplied by callers must be honored.

## Candidate input

The ZIP and tar.gz exports each contain the same 1,581 files, including the full unchanged starting library, metadata/license/resources, public tests, a shared-chain workload family, independent expected numeric values, and the selected baseline outcome manifest. Both exports were actually extracted and matched against the frozen candidate manifest.

The baseline is the installed SymPy 1.14.0 distribution, with a complete file inventory. Four source files were matched to the upstream release commit during research; whole Git-tree identity is not asserted. The feature contract and reference work were independently authored; lexical binding itself is an established concept.

## Acceptance

Six public integration tests, 124 independent checks across eight base cases, ten supplemental semantic checks, all 32 shared-chain configurations at three points, and 37 selected native regression files. Original passing and XPASS behavior cannot disappear or be downgraded. Matrix shapes, finite numerical values, capture avoidance, namespace dispatch and repeated-work behavior are checked through public APIs.

The full grade uses a 900-second total CPU budget, a 1,200-second wall budget, a 2-GiB worker RSS ceiling, and a 3-GiB worker virtual-address cap. Numerical libraries run with one BLAS/OpenMP thread. These execution limits are separate from the time available to implement the task. Scope integrity and final artifact review are additional gates.

## Evidence and present status

The final frozen wrapper has now passed a fresh complete six-stage reference replay: 144.838 CPU seconds, 145.051 wall seconds, and 155,716 KiB peak worker RSS. Candidate, reference and reviewer bytes match the original freeze before and after the replay. All loaded SymPy modules came from the captured project; no source or trusted-tool changes occurred. Earlier preflights and seven subsequent tooling/documentation corrections remain in the history. Incorrect-reference controls are engineering checks, never model attempts.

The original 11:44 UTC launch has no recovered final submission and left the candidate unchanged; it is retained as an incomplete record, not a scored model failure. The fresh replacement screen, `sympy_let_screen_02`, requested `gpt-6.2-astra` with `max` reasoning and has now passed all six frozen grading stages and independent artifact review. A user-continuation interruption resumed this same solver and did not add a new independent sample. The final grade used 60.133 CPU seconds, 60.350 wall seconds and 156,204 KiB peak worker RSS. All 1,584 captured files, 16 changed paths and 25 raw grade artifacts were verified; all 1,924 original regression outcomes were preserved. This success is retained and does not demonstrate the requested difficulty. The predeclared failed-screen confirmation trigger was not met. Provider-resolved deployment, token use, enforced isolation and equivalence to Brix's formal runner are unverified. Formal Brix pass@3 is null. Every outcome will be retained.

Freeze SHA-256: `a79893e7b830d170b360e8689635e941c0f04b3d42135544662b609626d34279`.

The public repository contains candidate inputs and status summaries. Full reference code, private grading tools and raw review artifacts are distributed separately. This is not an upstream endorsement, an official FrontierCode result, or a Brix/Google acceptance claim.
