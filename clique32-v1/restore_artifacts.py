#!/usr/bin/env python3
"""Restore the original graph and candidate ZIP from verified GitHub parts."""
from pathlib import Path
import hashlib
import json
import os
import tempfile

ROOT = Path(__file__).resolve().parent


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def main():
    config = json.loads((ROOT / 'ARTIFACT_PARTS.json').read_text())
    for artifact in config['artifacts']:
        target = ROOT / artifact['path']
        target.parent.mkdir(parents=True, exist_ok=True)
        if (target.is_file() and target.stat().st_size == artifact['bytes']
                and digest(target) == artifact['sha256']):
            print('Already verified:', artifact['path'])
            continue
        fd, temporary_name = tempfile.mkstemp(prefix=target.name + '.', suffix='.tmp', dir=target.parent)
        temporary = Path(temporary_name)
        try:
            with os.fdopen(fd, 'wb') as output:
                for part in artifact['parts']:
                    data = (ROOT / part['path']).read_bytes()
                    if len(data) != part['bytes'] or hashlib.sha256(data).hexdigest() != part['sha256']:
                        raise ValueError('Invalid part: ' + part['path'])
                    output.write(data)
            if temporary.stat().st_size != artifact['bytes'] or digest(temporary) != artifact['sha256']:
                raise ValueError('Reconstructed artifact does not match: ' + artifact['path'])
            temporary.chmod(0o644)
            os.replace(temporary, target)
        finally:
            temporary.unlink(missing_ok=True)
        print('Restored and verified:', artifact['path'])


if __name__ == '__main__':
    main()
