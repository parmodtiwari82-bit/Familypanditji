#!/usr/bin/env python3
"""Download the official JPL DE440s ephemeris into a local data directory."""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

EXPECTED_BYTES = 32_726_016
EXPECTED_SHA256 = "c1c7feeab882263fc493a9d5a5b2ddd71b54826cdf65d8d17a76126b260a49f2"


def is_verified_de440s(path: Path) -> bool:
    if not path.is_file() or path.stat().st_size != EXPECTED_BYTES:
        return False
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest() == EXPECTED_SHA256


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--directory",
        default="backend/data/ephemeris",
        help="destination directory (default: backend/data/ephemeris)",
    )
    args = parser.parse_args()
    destination = Path(args.directory).expanduser().resolve()
    destination.mkdir(parents=True, exist_ok=True)

    path = destination / "de440s.bsp"
    if is_verified_de440s(path):
        print(f"Already present and SHA-256 verified: {path}")
        return 0
    if path.exists():
        path.unlink()

    try:
        from skyfield.api import Loader
    except ImportError as exc:
        parser.error(
            "Skyfield is not installed. Run: pip install -r backend/requirements-astronomy.txt"
        )
        raise exc

    # Skyfield's Loader owns the download directory; Loader.__call__ does not
    # accept a directory keyword argument.
    loader = Loader(str(destination))
    loader("de440s.bsp")
    if not is_verified_de440s(path):
        path.unlink(missing_ok=True)
        raise RuntimeError("DE440s download failed exact size/SHA-256 verification; invalid file removed")
    print(f"Downloaded and SHA-256 verified DE440s: {path} ({path.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
