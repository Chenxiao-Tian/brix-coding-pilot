"""Verify the original source and the frozen upstream tests against release Git blob IDs."""
import hashlib
from pathlib import Path
import sys

root = Path(__file__).resolve().parent
count = 0
for line in (root / 'RELEASE_BLOBS.tsv').read_text().splitlines():
    expected, path = line.split('\t')
    if path.startswith('src/'):
        actual_path = root.parent / 'candidate' / path.removeprefix('src/')
    else:
        actual_path = root / 'upstream' / path
    data = actual_path.read_bytes()
    digest = hashlib.sha1(b'blob ' + str(len(data)).encode('ascii') + b'\x00' + data).hexdigest()
    if digest != expected:
        sys.exit(f'Changed or invalid upstream content: {path}')
    count += 1
print(f'{count}/{count} release blobs match Git IDs')
