"""Rebuild the original blind archive after cloning. Requires Python 3.8+."""
import hashlib
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZipFile

BASE = Path(__file__).resolve().parent
TARGET = BASE / "Brix_v3_Blind.zip"
SHA256 = "3b6b1df1781b8f55d16f3dc8479ecc80aa0c4a80fc37e257dce36858345fd8a8"


def validate(path):
    sha = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            sha.update(chunk)
    if sha.hexdigest() != SHA256:
        raise SystemExit(f"SHA-256 mismatch for {path}. Check the original files and retry.")
    with ZipFile(path) as archive:
        broken = archive.testzip()
        if broken is not None:
            raise SystemExit(f"Corrupt ZIP entry: {broken}")


def main():
    if TARGET.exists():
        validate(TARGET)
    else:
        pieces = [BASE / "large_files" / f"{TARGET.name}.part{i:03}" for i in range(1, 9)]
        for part in pieces:
            if not part.is_file():
                raise SystemExit(f"Missing archive part: {part.name}")
        with NamedTemporaryFile(dir=BASE, delete=False) as dest:
            tmp = Path(dest.name)
            try:
                for part in pieces:
                    dest.write(part.read_bytes())
                dest.close()
                validate(tmp)
                os.replace(tmp, TARGET)
            finally:
                tmp.unlink(missing_ok=True)
    print(f"Verified {TARGET.name}  SHA-256 {SHA256}")


if __name__ == "__main__":
    main()
