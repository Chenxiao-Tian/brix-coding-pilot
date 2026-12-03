# Historical numerical-worker protocol erratum

Recorded during the PatchFlux-T v10 review on 2026-12-03.

The historical PatchFlux-N v9.1 execution wrapper could mistake an output-encoding ValueError for the required exception from solve on malformed input. Its JSON-based input comparison could also miss a type-only mutation, such as replacing a list with an equal tuple. These are exception-attribution and input-integrity defects.

The completed PatchFlux-N v9.1 submission was directly rechecked on all 50 existing semantic calls with exact recursive type-sensitive comparison and direct observation of solve exceptions. All 23 malformed calls raised ValueError inside solve; every call preserved input types and values; the final submission hashes remained unchanged.

**The recorded PatchFlux-N v9.1 PASS is unchanged.** The freeze, original result and existing review archives remain immutable. This narrow protocol recheck is not a new model attempt, a repeated numerical/resource grade, or proof of historical file-access compliance.

The corresponding v10 protocol findings were resolved before its freeze. The final v10 wrapper passed focused controls and transport of an already-recorded result. Its complete numerical preflight had used an earlier wrapper and was not repeated after those corrections; the [v10 evidence summary](../v10/README.md) keeps that provenance explicit.

Detailed reproduction and review records are provided separately in the private review bundle. No new model-difficulty or formal Brix qualification is inferred from this erratum.
