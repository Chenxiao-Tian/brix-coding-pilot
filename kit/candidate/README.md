# Brix Coding Pilot - candidate package

Start with `TASK.md`. This directory contains the task contract, the unmodified anytree 2.13.0 runtime snapshot, and two public reproductions. Those reproductions intentionally expose failures in the starting code.

Run from this directory:

    python -B -m unittest discover -s tests -v

The reference patch and private evaluation materials are not part of this package. Submit a unified Git patch with changes under `anytree/` and `tests/`, plus a short explanation. Keep `tests/test_public.py` unchanged. The reviewer will apply the patch to a fresh copy of this exact candidate package.

`UPSTREAM_SHA256.txt` verifies the original runtime files, license, and distribution metadata before editing. The task and new public reproduction are independent pilot materials. This package is not an upstream-maintainer-approved task or an official FrontierCode dataset item.
