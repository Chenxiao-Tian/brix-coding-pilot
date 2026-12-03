# Upstream source and scope

Upstream is anytree by c0fec0de, https://github.com/c0fec0de/anytree. This is the complete runtime package from the PyPI distribution anytree 2.13.0, not a checkout of its full Git repository. It retains the original Apache-2.0 LICENSE. The module's __version__ constant says 2.12.1 in these shipped bytes; the distribution METADATA says 2.13.0. Both are preserved. This candidate snapshot does not contain upstream's repository test directory, CI or repository history.

UPSTREAM_SHA256.txt records all 33 runtime source files plus the upstream license and distribution metadata. On 2026-12-03 these 35 files were independently compared with the official PyPI wheel and were byte-identical. The wheel SHA-256 was 4cbcf10df36b1f1cba131b7e487ff3edafc9d6e932a3c70071b5b768bab901ff and matched PyPI metadata. Reproduce the included snapshot hashes from this directory using sha256sum -c UPSTREAM_SHA256.txt before making changes. Full offline verification receipts and the original wheel are in the separate reviewer package.

The task statement and public reproductions were prepared for this pilot. It is a new engineering task on an existing open-source runtime snapshot. No upstream issue, Git commit, official FrontierCode task, merged PR or maintainer endorsement is asserted.
