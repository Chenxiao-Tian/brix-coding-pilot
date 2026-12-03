# Persistence compatibility surface

The starter includes a usable single-writer journal. Existing recovery tools depend on the **outer frame format and filenames** described here. Keep this compatibility surface. Query algorithms, transaction records, indexes, checkpoint contents and receipt representation are implementation choices. No migration of pre-task legacy data is required; evaluation creates empty directories using each submitted implementation.

## Files and frames

- `plan.bin`: one complete frame binding the normalized plan to the directory.
- `journal.wal`: zero or more complete transaction frames, followed at most by an incomplete trailing frame after a crash.
- `checkpoint.bin`: when present, one complete checkpoint frame.
- Temporary checkpoint or metadata files are not authoritative recovery state.

Each frame starts with a **52-byte, big-endian header**:

| Offset | Bytes | Meaning |
| ---: | ---: | --- |
| 0 | 8 | Magic bytes `44 4c 47 52 35 00 0d 0a` |
| 8 | 8 | Unsigned payload byte length |
| 16 | 32 | Raw SHA-256 digest of the payload bytes |
| 48 | 4 | CRC-32 of the preceding 48 header bytes, as an unsigned integer |
| 52 | declared length | Payload bytes |

The supplied `ivm.storage.encode_frame(value)` writes a deterministic tagged JSON payload. The scalar/list/dict encoding is visible in that module and supports arbitrary Python integers using hexadecimal strings. Python strings and dictionary keys are encoded as hexadecimal UTF-8 with surrogatepass, preserving every accepted str value without merging explicit surrogate code points into a different non-BMP character. You may retain it or use a different payload encoding; the header still describes its exact bytes. Neither a particular record field layout nor the reference implementation's data structures are required.

An incomplete final WAL header or payload may be discarded, preserving all earlier complete transactions. A complete header with invalid magic/CRC, or a complete payload with an incorrect SHA-256, is corruption and must raise `ContractError`. A truncated `plan.bin` or `checkpoint.bin` is not a recoverable WAL tail. Preserve plan compatibility checking even if a different record representation is chosen.

## Crash fixtures and hooks

The tests create normal transactions through the public API. They then save the bytes of the final append and reconstruct interrupted writes by retaining only a prefix of that append. They test both short headers and short payloads, recover earlier state, append a new valid transaction, and reopen again. They also flip bytes in complete records. This models a partially completed append; it does not claim that a successfully fsynced record can spontaneously become truncated under the stated process-crash model.

The four hook names and their required old/new-state outcomes are specified in TASK.md. `after_wal_sync` occurs after the complete commit frame is written and fsynced. `after_checkpoint_sync` occurs after a complete temporary checkpoint is fsynced, before replacing the authoritative checkpoint. `after_checkpoint_replace` occurs after the replacement has become durable, before optional WAL reclamation. Recovery must also work when the process exits at a hook without running `close()` or exception cleanup.

This task assumes local filesystem `fsync` and atomic replacement semantics, one writer, and no concurrent Engine mutation. It does not require distributed consensus, multiprocess locking, recovery from arbitrary disk destruction, or an adversarial security sandbox.
