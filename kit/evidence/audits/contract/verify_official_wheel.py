#!/usr/bin/env python3
"""Offline byte verification of a separately downloaded wheel; imports no wheel code."""

import argparse
import base64
import csv
from datetime import datetime, timezone
from email.parser import BytesParser
import hashlib
import io
import json
from pathlib import Path
import re
from zipfile import ZipFile


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--wheel", required=True, type=Path)
    p.add_argument("--candidate", required=True, type=Path)
    p.add_argument("--pypi-metadata", required=True, type=Path)
    p.add_argument("--download-receipt", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    args = p.parse_args()
    official = json.loads(args.pypi_metadata.read_text())
    receipt = json.loads(args.download_receipt.read_text())
    sources = [f for f in official.get("files", []) if f["filename"] == args.wheel.name]
    if len(sources) != 1:
        raise ValueError("Official metadata must contain exactly one matching wheel")
    source = sources[0]
    wheel_bytes = args.wheel.read_bytes()
    wheel_hash = sha256(wheel_bytes)
    result = {
        "verification_completed_utc": datetime.now(timezone.utc).isoformat(),
        "verification_mode": "Offline archive-byte inspection; no installation, package import, or package execution",
        "source": {
            "project_url": "https://pypi.org/project/anytree/2.13.0/",
            "index_url": "https://pypi.org/simple",
            "metadata_url": official["metadata_url"],
            "metadata_retrieval_started_utc": official["retrieval_started_utc"],
            "metadata_retrieval_completed_utc": official["retrieval_completed_utc"],
            "metadata_http_status": official["http_status"],
            "wheel_url": source["url"],
            "wheel_upload_time_utc": source["upload_time_iso_8601"],
            "download_started_utc": receipt["started_at_utc"],
            "download_finished_utc": receipt["finished_at_utc"],
            "download_exit_code": receipt["returncode"],
            "download_receipt": str(args.download_receipt),
            "official_metadata_record": str(args.pypi_metadata),
        },
        "wheel": {
            "path": str(args.wheel),
            "filename": args.wheel.name,
            "expected_sha256": source["digests"]["sha256"],
            "actual_sha256": wheel_hash,
            "sha256_match": wheel_hash == source["digests"]["sha256"],
            "expected_bytes": source["size"],
            "actual_bytes": len(wheel_bytes),
            "size_match": len(wheel_bytes) == source["size"],
        },
        "candidate_root": str(args.candidate),
    }
    with ZipFile(args.wheel) as z:
        names = z.namelist()
        result["wheel"]["duplicate_member_names"] = sorted({n for n in names if names.count(n) > 1})
        result["wheel"]["first_bad_crc_member"] = z.testzip()
        record_name, = [n for n in names if n.endswith(".dist-info/RECORD")]
        metadata_name, = [n for n in names if n.endswith(".dist-info/METADATA")]
        license_name, = [n for n in names if n.endswith(".dist-info/licenses/LICENSE")]
        record_rows = list(csv.reader(io.StringIO(z.read(record_name).decode("utf-8"))))
        records = []
        for name, expected_hash, expected_size in record_rows:
            entry = {"path": name, "record_hash": expected_hash, "record_size": expected_size}
            data = z.read(name)
            entry["actual_size"] = len(data)
            entry["actual_sha256"] = sha256(data)
            entry["size_match"] = expected_size == str(len(data)) if expected_size else None
            if expected_hash:
                algorithm, expected_digest = expected_hash.split("=", 1)
                actual_digest = base64.urlsafe_b64encode(hashlib.new(algorithm, data).digest()).rstrip(b"=").decode("ascii")
                entry.update({"algorithm": algorithm, "actual_record_digest": actual_digest,
                              "hash_match": actual_digest == expected_digest})
            else:
                entry.update({"hash_match": None,
                              "unhashed_reason": "RECORD self-row" if name == record_name else "Unexpected unhashed member"})
            records.append(entry)
        record_paths = [r["path"] for r in records]
        result["record_validation"] = {
            "record_path": record_name,
            "archive_member_count": len(names),
            "record_row_count": len(records),
            "hashed_rows": sum(r["hash_match"] is not None for r in records),
            "matching_hashes": sum(r["hash_match"] is True for r in records),
            "sized_rows": sum(r["size_match"] is not None for r in records),
            "matching_sizes": sum(r["size_match"] is True for r in records),
            "unhashed_rows": [r["path"] for r in records if r["hash_match"] is None],
            "archive_members_missing_from_record": sorted(set(names) - set(record_paths)),
            "record_paths_missing_from_archive": sorted(set(record_paths) - set(names)),
            "duplicate_record_paths": sorted({n for n in record_paths if record_paths.count(n) > 1}),
            "rows": records,
        }
        runtime_names = sorted(n for n in names if n.startswith("anytree/") and n.endswith(".py"))
        candidate_runtime_names = sorted(p.relative_to(args.candidate).as_posix() for p in (args.candidate / "anytree").rglob("*.py"))
        mappings = [(n, n, "runtime_source") for n in runtime_names]
        mappings.extend([(license_name, "LICENSE", "upstream_license"),
                         (metadata_name, "UPSTREAM_METADATA.txt", "distribution_metadata")])
        comparisons = []
        for archive_name, candidate_name, kind in mappings:
            data = z.read(archive_name)
            path = args.candidate / candidate_name
            candidate_data = path.read_bytes() if path.is_file() else None
            comparisons.append({
                "kind": kind,
                "wheel_path": archive_name,
                "candidate_path": candidate_name,
                "wheel_bytes": len(data),
                "candidate_bytes": len(candidate_data) if candidate_data is not None else None,
                "wheel_sha256": sha256(data),
                "candidate_sha256": sha256(candidate_data) if candidate_data is not None else None,
                "byte_identical": data == candidate_data,
            })
        metadata_bytes = z.read(metadata_name)
        metadata = BytesParser().parsebytes(metadata_bytes)
        runtime_text = z.read("anytree/__init__.py").decode("utf-8")
        runtime_version, = re.findall(r'^__version__\s*=\s*[\'"]([^\'"]+)[\'"]', runtime_text, re.M)
        expected_core = source.get("core-metadata", {}).get("sha256")
        result["distribution"] = {
            "name": metadata["Name"],
            "metadata_version": metadata["Version"],
            "runtime_version_literal": runtime_version,
            "runtime_distribution_version_difference": runtime_version != metadata["Version"],
            "note": "Values were read as text without importing the package; both values are also present in the official wheel.",
            "official_core_metadata_sha256": expected_core,
            "actual_core_metadata_sha256": sha256(metadata_bytes),
            "core_metadata_digest_match": sha256(metadata_bytes) == expected_core if expected_core else None,
        }
        result["candidate_comparison"] = {
            "wheel_runtime_file_count": len(runtime_names),
            "candidate_runtime_file_count": len(candidate_runtime_names),
            "runtime_paths_missing_from_candidate": sorted(set(runtime_names) - set(candidate_runtime_names)),
            "runtime_paths_extra_in_candidate": sorted(set(candidate_runtime_names) - set(runtime_names)),
            "compared_file_count": len(comparisons),
            "byte_identical_file_count": sum(c["byte_identical"] for c in comparisons),
            "differences": [c for c in comparisons if not c["byte_identical"]],
            "files": comparisons,
        }
    rv = result["record_validation"]
    cc = result["candidate_comparison"]
    result["passed"] = all([
        result["wheel"]["sha256_match"], result["wheel"]["size_match"],
        not result["wheel"]["duplicate_member_names"], result["wheel"]["first_bad_crc_member"] is None,
        rv["matching_hashes"] == rv["hashed_rows"], rv["matching_sizes"] == rv["sized_rows"],
        rv["unhashed_rows"] == [rv["record_path"]], not rv["archive_members_missing_from_record"],
        not rv["record_paths_missing_from_archive"], not rv["duplicate_record_paths"],
        not cc["runtime_paths_missing_from_candidate"], not cc["runtime_paths_extra_in_candidate"],
        cc["wheel_runtime_file_count"] == 33, cc["compared_file_count"] == 35, not cc["differences"],
        result["distribution"]["core_metadata_digest_match"] is True,
        receipt["returncode"] == 0, official["http_status"] == 200,
    ])
    result["scope_limits"] = [
        "Authenticates equality to the wheel and digest retrieved from official PyPI this run, not upstream repository ownership or a Git commit/tag.",
        "Does not verify the separately bundled upstream pytest/doctest tree against a freshly retrieved upstream archive.",
        "Does not establish task novelty, author identity, license terms for original pilot material, model difficulty, or customer acceptance.",
    ]
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"passed": result["passed"], "output": str(args.output),
                      "wheel_sha256": wheel_hash, "record_hashes": f'{rv["matching_hashes"]}/{rv["hashed_rows"]}',
                      "candidate_files": f'{cc["byte_identical_file_count"]}/{cc["compared_file_count"]}',
                      "differences": cc["differences"]}, indent=2))
    raise SystemExit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
