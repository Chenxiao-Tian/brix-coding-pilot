# Final archive verification

The raw evidence at evidence/current/replay/ is deliberately retained as the PREPACKAGE_ONLY review. It contains measured task, grader, source and upstream results. At that stage the final manifest did not yet exist, which is explicitly recorded.

The delivered ZIP is extracted to a fresh directory and reviewed again with --full-upstream. The exact archive hashes, candidate separation checks and full final summary are supplied in the sibling Brix_Verification_v4.json, also included in Brix_Delivery_v4.zip. That record checks the manifest both before and after execution. It is kept outside the archive whose own hash it records, avoiding a circular checksum.
