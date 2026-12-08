from __future__ import annotations

import hashlib
import runpy
import sys
import types
from pathlib import Path


def _load_script():
    return runpy.run_path(
        str(Path(__file__).resolve().parents[1] / "scripts" / "download_ephemeris.py"),
        run_name="download_ephemeris_test",
    )


def test_ephemeris_downloader_uses_skyfield_loader_directory(monkeypatch, tmp_path):
    calls = {}
    skyfield = types.ModuleType("skyfield")
    api = types.ModuleType("skyfield.api")

    class FakeLoader:
        def __init__(self, directory):
            calls["directory"] = directory

        def __call__(self, filename):
            calls["filename"] = filename
            (Path(calls["directory"]) / filename).write_bytes(b"x" * 1_000_001)

    api.Loader = FakeLoader
    skyfield.api = api
    monkeypatch.setitem(sys.modules, "skyfield", skyfield)
    monkeypatch.setitem(sys.modules, "skyfield.api", api)
    monkeypatch.setattr(sys, "argv", ["download_ephemeris.py", "--directory", str(tmp_path)])

    namespace = _load_script()
    payload = b"x" * 1_000_001
    namespace["main"].__globals__["EXPECTED_BYTES"] = len(payload)
    namespace["main"].__globals__["EXPECTED_SHA256"] = hashlib.sha256(payload).hexdigest()
    assert namespace["main"]() == 0
    assert calls == {"directory": str(tmp_path.resolve()), "filename": "de440s.bsp"}
    assert (tmp_path / "de440s.bsp").read_bytes() == payload


def test_ephemeris_downloader_skips_only_checksum_verified_existing_file(monkeypatch, tmp_path):
    path = tmp_path / "de440s.bsp"
    payload = b"verified kernel bytes"
    path.write_bytes(payload)
    namespace = _load_script()
    namespace["main"].__globals__["EXPECTED_BYTES"] = len(payload)
    namespace["main"].__globals__["EXPECTED_SHA256"] = hashlib.sha256(payload).hexdigest()
    monkeypatch.setattr(sys, "argv", ["download_ephemeris.py", "--directory", str(tmp_path)])
    assert namespace["main"]() == 0
    assert path.read_bytes() == payload


def test_ephemeris_downloader_rejects_and_removes_corrupt_download(monkeypatch, tmp_path):
    skyfield = types.ModuleType("skyfield")
    api = types.ModuleType("skyfield.api")

    class FakeLoader:
        def __init__(self, directory):
            self.directory = Path(directory)

        def __call__(self, filename):
            (self.directory / filename).write_bytes(b"corrupt")

    api.Loader = FakeLoader
    skyfield.api = api
    monkeypatch.setitem(sys.modules, "skyfield", skyfield)
    monkeypatch.setitem(sys.modules, "skyfield.api", api)
    monkeypatch.setattr(sys, "argv", ["download_ephemeris.py", "--directory", str(tmp_path)])
    namespace = _load_script()
    namespace["main"].__globals__["EXPECTED_BYTES"] = 20
    namespace["main"].__globals__["EXPECTED_SHA256"] = hashlib.sha256(b"valid kernel payload").hexdigest()

    try:
        namespace["main"]()
    except RuntimeError as exc:
        assert "SHA-256 verification" in str(exc)
    else:
        raise AssertionError("corrupt DE440s download must be rejected")
    assert not (tmp_path / "de440s.bsp").exists()
