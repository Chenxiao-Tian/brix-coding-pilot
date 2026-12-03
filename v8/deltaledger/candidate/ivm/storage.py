"""A single-writer, checksummed journal with atomic checkpoint replacement.

The frame format is public. This module is persistence infrastructure, not a
security sandbox. No third-party dependency or database service is required.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import struct
import zlib

from .errors import ContractError

MAGIC = b"DLGR5\x00\r\n"
HEADER = struct.Struct(">8sQ32sI")


def _wire(value):
    if value is None:
        return ["n"]
    if isinstance(value, bool):
        return ["b", value]
    if isinstance(value, int):
        return ["i", format(value, "x")]
    if isinstance(value, str):
        return ["s", value.encode("utf-8", "surrogatepass").hex()]
    if isinstance(value, (tuple, list)):
        return ["l", [_wire(x) for x in value]]
    if isinstance(value, dict) and all(isinstance(k, str) for k in value):
        return ["d", [[k.encode("utf-8", "surrogatepass").hex(), _wire(value[k])] for k in sorted(value)]]
    raise TypeError(f"Unsupported journal value: {type(value).__name__}")


def _unwire(value):
    if not isinstance(value, list) or not value:
        raise ValueError("Invalid tagged value")
    tag = value[0]
    if tag == "n" and len(value) == 1:
        return None
    if tag == "b" and len(value) == 2 and isinstance(value[1], bool):
        return value[1]
    if tag == "i" and len(value) == 2 and isinstance(value[1], str):
        result = int(value[1], 16)
        if format(result, "x") != value[1]:
            raise ValueError("Non-canonical integer")
        return result
    if tag == "s" and len(value) == 2 and isinstance(value[1], str):
        return bytes.fromhex(value[1]).decode("utf-8", "surrogatepass")
    if tag == "l" and len(value) == 2 and isinstance(value[1], list):
        return [_unwire(x) for x in value[1]]
    if tag == "d" and len(value) == 2 and isinstance(value[1], list):
        result = {}
        for item in value[1]:
            if not isinstance(item, list) or len(item) != 2 or not isinstance(item[0], str) :
                raise ValueError("Invalid dictionary")
            key = bytes.fromhex(item[0]).decode("utf-8", "surrogatepass")
            if key in result:
                raise ValueError("Duplicate dictionary key")
            result[key] = _unwire(item[1])
        return result
    raise ValueError("Invalid tagged value")


def canonical_bytes(value) -> bytes:
    """Unambiguous type-preserving encoding, including arbitrarily large ints."""
    return json.dumps(_wire(value), ensure_ascii=True, separators=(",", ":")).encode("ascii")


def encode_frame(value) -> bytes:
    payload = canonical_bytes(value)
    digest = hashlib.sha256(payload).digest()
    prefix = struct.pack(">8sQ32s", MAGIC, len(payload), digest)
    return prefix + struct.pack(">I", zlib.crc32(prefix)) + payload


def _frames(path: Path, allow_incomplete_tail: bool):
    if not path.exists():
        return [], 0, False
    records, end, truncated = [], 0, False
    try:
        with path.open("rb") as handle:
            total = os.fstat(handle.fileno()).st_size
            while end < total:
                header = handle.read(HEADER.size)
                if len(header) < HEADER.size:
                    if allow_incomplete_tail:
                        truncated = True
                        break
                    raise ContractError("Incomplete persistence header")
                magic, length, expected, header_crc = HEADER.unpack(header)
                if magic != MAGIC or zlib.crc32(header[:-4]) != header_crc:
                    raise ContractError("Corrupt persistence header")
                if length > total - end - HEADER.size:
                    if allow_incomplete_tail:
                        truncated = True
                        break
                    raise ContractError("Incomplete persistence payload")
                payload = handle.read(length)
                if hashlib.sha256(payload).digest() != expected:
                    raise ContractError("Corrupt persistence payload")
                value = _unwire(json.loads(payload.decode("ascii")))
                if canonical_bytes(value) != payload:
                    raise ContractError("Non-canonical persistence payload")
                records.append(value)
                end = handle.tell()
    except ContractError:
        raise
    except (ValueError, TypeError, UnicodeError, OverflowError, struct.error) as exc:
        raise ContractError("Invalid persistence record") from exc
    return records, end, truncated


def _sync_directory(directory: Path):
    descriptor = os.open(directory, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


class Journal:
    def __init__(self, directory, plan, fault=None):
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.fault = fault
        self.closed = False
        self.wal_path = self.directory / "journal.wal"
        self.checkpoint_path = self.directory / "checkpoint.bin"
        meta_path = self.directory / "plan.bin"
        metadata = {"format": "deltaledger/1", "plan": plan}
        if meta_path.exists():
            records, _, _ = _frames(meta_path, False)
            if records != [metadata]:
                raise ContractError("Directory belongs to a different or invalid plan")
        else:
            if self.wal_path.exists() or self.checkpoint_path.exists():
                raise ContractError("Persistence metadata is missing")
            temporary = self.directory / "plan.tmp"
            with temporary.open("wb") as handle:
                handle.write(encode_frame(metadata))
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary, meta_path)
            _sync_directory(self.directory)
        # Creating a WAL and syncing the directory makes the durable name stable.
        with self.wal_path.open("ab") as handle:
            handle.flush()
            os.fsync(handle.fileno())
        _sync_directory(self.directory)

    def _hook(self, stage):
        if self.fault is not None:
            self.fault(stage)

    def replay(self):
        checkpoints, _, _ = _frames(self.checkpoint_path, False)
        if self.checkpoint_path.exists() and len(checkpoints) != 1:
            raise ContractError("Checkpoint must contain exactly one complete record")
        records, end, truncated = _frames(self.wal_path, True)
        if truncated:
            with self.wal_path.open("r+b") as handle:
                handle.truncate(end)
                handle.flush()
                os.fsync(handle.fileno())
        return checkpoints[0] if checkpoints else None, records

    def append(self, record):
        self._hook("before_wal_append")
        encoded = encode_frame(record)
        with self.wal_path.open("ab") as handle:
            handle.write(encoded)
            handle.flush()
            os.fsync(handle.fileno())
        self._hook("after_wal_sync")

    def checkpoint(self, snapshot):
        temporary = self.directory / "checkpoint.tmp"
        with temporary.open("wb") as handle:
            handle.write(encode_frame(snapshot))
            handle.flush()
            os.fsync(handle.fileno())
        self._hook("after_checkpoint_sync")
        os.replace(temporary, self.checkpoint_path)
        _sync_directory(self.directory)
        self._hook("after_checkpoint_replace")
        with self.wal_path.open("wb") as handle:
            handle.flush()
            os.fsync(handle.fileno())

    def close(self):
        self.closed = True
