# Upstream regression audit for the tree traversal pilot

**v4 update (2026-12-03):** Current replay evidence is `../evidence/current/upstream.json`, measured on Linux / Python 3.12.16 for original, reference v2 and historical C. Each passed the separate 163 / 720 / 160 counts. The older 3.12.14 measurements below are historical. This release verified the stored 108 blob identifiers; it did not redownload the frozen test/document tree from Git. Runtime source was independently verified against the freshly downloaded official PyPI wheel.


The owner can grade a fresh snapshot against frozen upstream examples, independently of tests added by a solver. Scripts take the directory containing the snapshot's `anytree/__init__.py`. The target package stays uninstalled. Use only reviewed snapshots in this local execution environment.

## Inputs and provenance

The upstream release [anytree 2.13.0](https://github.com/c0fec0de/anytree/tree/2e0a1b956172654d75aff93277ce3d883355e0bf) resolves to Git commit `2e0a1b956172654d75aff93277ce3d883355e0bf`. The audit contains the complete tagged `tests/` tree with 45 files including fixtures, 27 documentation RST sources, upstream `LICENSE`, `conftest.py`, and `pyproject.toml`. The 33 unmodified Python files in the sibling candidate snapshot match every original release source blob under `src/anytree/`. The Apache-2.0 license is retained. The manifest and offline integrity script cover all 108 pinned blobs. To check the release tag online, consult [the official Git tag](https://api.github.com/repos/c0fec0de/anytree/git/ref/tags/2.13.0).

## Reproduce

Run from the directory containing `candidate/` and `upstream_audit/`. Apply the corresponding candidate patch to a fresh, separate copy before selecting it as the target. The executable verifier, solver regressions, upstream unit tests, and doctests are separate checks.

```sh
python -B upstream_audit/verify_release.py
python -B upstream_audit/package_doctests.py /path/to/applied-snapshot
python -B upstream_audit/package_doctests.py /path/to/applied-snapshot --docs
python -B upstream_audit/upstream_tests.py /path/to/applied-snapshot
```

The second command uses the standard library alone. Docstrings are first collected in a separate process from the untouched sibling candidate. Their frozen text is then executed using the tested snapshot's module globals. Changing an example in the submitted implementation cannot remove it from this audit. The optional `--docs` adds the separate RST examples and requires PyYAML. The last command uses pytest and test2ref. Install the optional Python dependencies in a local virtual environment with `python -m pip install -r upstream_audit/test-requirements.txt`. Have Graphviz's `dot` executable on PATH to exercise the optional image-generation test.

Local measurements used CPython 3.12.14 on Linux and Graphviz 2.42.4. The pytest runner disables external plugin autoload, coverage and the release's default combined discovery so only its complete `tests/` suite is counted. The 720 and 160 are executed doctest statements, not numbers of independent unit tests. Upstream directives skip selected examples; those are omitted from the counts. This audit checks existing behavior. The new deep-traversal feature is evaluated separately in `reviewer/`.

## Observed outcomes

| Snapshot | Tagged unit tests | Frozen runtime examples | Frozen standalone documentation examples |
| --- | ---: | ---: | ---: |
| Original candidate | 163/163 | 720/720 | 160/160 |
| Reference v1 | 163/163 | 720/720 | 160/160 |
| Reference v2 | 163/163 | 720/720 | 160/160 |
| Independent submission A | 163/163 | 720/720 | 160/160 |
| Independent submission B | 163/163 | 720/720 | 160/160 |

`observed_results.json` identifies every measured version with a tree digest. It is SHA-256 over sorted Python paths below `anytree/`. For each file, add its UTF-8 path relative to the snapshot, a NUL byte, and the raw SHA-256 bytes of its content. Each docstring group starts in its own fresh working directory. The 720 runtime examples span 64 docstrings; the 160 standalone documentation examples span 8 RST files with executable examples.
