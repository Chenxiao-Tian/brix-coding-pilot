# Sources and evidence scope

Access/review date: 2026-12-03.

## User-provided context

- WeChat screenshots with Katherine Duan and the Brix work group: request for coding samples, Alex's acceptance review and a possible lab sample batch. Statements about customers and timing are attributed to the conversation, not independently verified relationships.
- Brix_AI4S and RSI Data_2026(1).pdf, November 2026, especially page 3: executable tasks, reference solution, grader source, scored model runs and per-model failure analysis. The catalog is supplied background, not evidence that this pilot already meets that full format.
- Brix_Multimodal_Data_2026(1).pdf: sample → agreed pilot threshold → batch QA process. Current work follows Katherine's coding direction; no video/physical-AI assets are included.

## Public primary sources

- Cognition, FrontierCode methodology: https://cognition.com/frontiercode — end-to-end mergeability and a combination of tests and review criteria. Used as a methodological reference only. This pilot is independently authored and is not an official benchmark item.
- Cognition, original methodology: https://cognition.com/blog/frontier-code — blocker criteria, evaluation and review approach.
- anytree 2.13.0 official release: https://pypi.org/project/anytree/2.13.0/ and https://pypi.org/pypi/anytree/2.13.0/json — distribution provenance and published wheel digest.
- Python PEP 479: https://peps.python.org/pep-0479/ — generator StopIteration transformation; used to distinguish callback errors from ordinary iterator exhaustion.

## Measured evidence, shipped in this package

- `evidence/current/replay/summary.json`: recorded prepackage v4 review of bundled controls and independent checks; package-manifest checks were explicitly skipped before the manifest existed. The separately delivered `Brix_Verification_v4.json` records the final archive extraction review with manifest checks enabled.
- `evidence/current/upstream.json`: exact counts and output of full upstream replay on original, reference v2 and historical C.
- `evidence/audits/reference/`: 15 additional independent checks per reference/B, complexity analysis and two v4 harness reproductions.
- `evidence/audits/contract/`: official wheel, metadata, download receipt, 37 RECORD checks and 35 file comparisons.
- `validation/grader_protocol/`: 22 authored evaluator protocol controls and their measured outcomes.
- `validation/current_v3_replay/`: current replay of the earlier v3 protocol, retained separately.
- `history/SOURCE_ARCHIVES.json`: hashes identifying the original artifacts; old task and manifest preserved alongside it.

The official wheel comparison authenticates runtime source and license/metadata. The frozen upstream test/document tree was checked against its stored 108 Git blob identifiers; it was not independently redownloaded from remote Git in this release. No finite test collection proves completeness, no historical convenience controls estimate a model pass rate, and AI-assisted code review is not upstream-maintainer signoff.
