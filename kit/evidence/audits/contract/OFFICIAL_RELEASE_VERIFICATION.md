# Official release byte verification

Status: **PASS**, verified on 2026-12-03. This is an independent strengthening
of the earlier comparison with fingerprints supplied in the pilot bundle.
It does not replace or relabel that earlier historical observation.

## Source and acquisition

- Official project page: <https://pypi.org/project/anytree/2.13.0/>
- Official package index: <https://pypi.org/simple>
- Official metadata API: <https://pypi.org/pypi/anytree/2.13.0/json>
- Exact wheel URL:
  <https://files.pythonhosted.org/packages/7b/98/f6aa7fe0783e42be3093d8ef1b0ecdc22c34c0d69640dfb37f56925cb141/anytree-2.13.0-py3-none-any.whl>
- Wheel acquisition: 2026-12-03 02:14:40.973785 to 02:14:48.511298 UTC
  (10:14:40 to 10:14:48 in UTC+08:00).
- Metadata acquisition: 2026-12-03 02:16:03.657450 to 02:16:09.166221 UTC.

The package was downloaded using ordinary `python3 -m pip download`, with
`--index-url https://pypi.org/simple`, `--no-deps`, `--only-binary=:all:` and
`--no-cache-dir`. No package was installed, imported or executed. The verifier
reads ZIP members and local candidate files with the Python standard library.

## Results

| Check | Result |
|---|---|
| Wheel filename | `anytree-2.13.0-py3-none-any.whl` |
| Wheel length | 45,077 bytes, equal to official metadata |
| Wheel SHA-256 | `4cbcf10df36b1f1cba131b7e487ff3edafc9d6e932a3c70071b5b768bab901ff` |
| Official digest equality | Matches official PyPI webpage and independently fetched JSON metadata |
| ZIP members / CRC | 38 members, no duplicate member names, no CRC failure |
| RECORD hashes | 37/37 match; only the RECORD self-row is unhashed |
| RECORD sizes | 37/37 match |
| RECORD coverage | Every archive member listed once, no missing or extra paths |
| Runtime source comparison | All 33 Python files byte-identical to the original Candidate ZIP extraction |
| License comparison | Official wheel `licenses/LICENSE` byte-identical to candidate `LICENSE` |
| Metadata comparison | Official wheel `METADATA` byte-identical to candidate `UPSTREAM_METADATA.txt` |
| All mapped source files | 35/35 byte-identical, zero differences |
| Core metadata digest | Matches the additional SHA-256 published in official PyPI JSON |

The official wheel itself has distribution metadata version `2.13.0` and a
runtime `__version__` literal of `2.12.1`. Both were read as text. This verifies
that the documented version discrepancy is present in the release artifact;
it is not a local patch introduced by this sample.

## Evidence and reproducibility

- `official_release_check.json`: complete source URLs, timestamps, wheel
  fingerprints, all 38 RECORD rows, and all 35 candidate file comparisons.
- `verify_official_wheel.py`: offline verification script. Its inputs are a
  wheel, candidate directory, downloaded official metadata, and pip receipt.
- `downloads/anytree-2.13.0-py3-none-any.whl`: the downloaded wheel.
- `downloads/pip_download_receipt.json`: exact command, timestamps, exit
  status and download output.
- `downloads/official_pypi_metadata.json`: relevant official release-file
  metadata and retrieval receipt.

The candidate used for this comparison is the immutable original extraction at
`/workspace/scratch/8442fee1fb5a/brix_source/extracted_candidate/candidate`.
No v4 release files were modified by this check.

## Release wording supported by this evidence

> On 2026-12-03, the sample's unmodified source snapshot was independently
> compared with the anytree 2.13.0 wheel downloaded from official PyPI. The
> wheel's SHA-256 matched PyPI's published digest, all 37 hashed RECORD
> entries passed verification, and all 33 runtime source files plus the
> upstream license and distribution metadata were byte-identical.

This comparison authenticates equality to the retrieved official release
artifact. It does not independently verify the separate frozen upstream
test tree against a fresh Git archive, authenticate a Git tag or commit,
establish authorship or novelty of the new task, demonstrate model difficulty,
or imply customer acceptance. Those claims require separate evidence.
