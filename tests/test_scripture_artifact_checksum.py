"""Runtime checksum verification for the local scripture corpus."""
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "scripture_citations_checksum_test", ROOT / "backend" / "scripture_citations.py"
)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def _write_fixture(root: Path):
    data = root / "data"
    data.mkdir()
    artifact_bytes = b'{"passages":[{"text":"dharmakshetre"}]}'
    artifact_path = data / "gita.json"
    artifact_path.write_bytes(artifact_bytes)
    checksum = hashlib.sha256(artifact_bytes).hexdigest()

    source_id = "test.gita"
    edition_id = "test.gita.ed1"
    artifact_id = "test.gita.artifact"
    registry = {
        "sources": [{
            "source_id": source_id,
            "work_title": "Bhagavad Gita",
            "ingestion_status": "text_ingested",
            "rights_status": "public_domain",
            "rights_evidence": "Test rights evidence",
        }],
        "editions": [{
            "edition_id": edition_id,
            "source_id": source_id,
            "text_status": "transcribed",
            "rights_status": "public_domain",
            "rights_evidence": "Test edition rights evidence",
            "edition_label": "Test edition",
        }],
    }
    manifest = {
        "artifacts": [{
            "artifact_id": artifact_id,
            "source_id": source_id,
            "edition_id": edition_id,
            "storage_ref": "data/gita.json",
            "sha256": checksum,
        }]
    }
    catalogue = {
        "passages": [{
            "passage_id": "test-01-01",
            "source_id": source_id,
            "edition_id": edition_id,
            "artifact_id": artifact_id,
            "text_original": "धर्मक्षेत्रे कुरुक्षेत्रे",
            "location": "अध्याय 1, श्लोक 1",
            "extraction_confidence": 0.99,
        }]
    }
    for name, value in (
        ("scripture_source_registry.json", registry),
        ("scripture_ingestion_manifest.json", manifest),
        ("scripture_passages.json", catalogue),
    ):
        (data / name).write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")
    return artifact_path


def test_local_artifact_with_matching_checksum_can_be_cited(tmp_path):
    _write_fixture(tmp_path)
    results = MODULE.load_and_resolve("धर्मक्षेत्रे कुरुक्षेत्रे", tmp_path)
    assert [item["passage_id"] for item in results] == ["test-01-01"]


def test_tampered_local_artifact_is_excluded_from_citations(tmp_path):
    artifact_path = _write_fixture(tmp_path)
    artifact_path.write_text("tampered", encoding="utf-8")
    results = MODULE.load_and_resolve("धर्मक्षेत्रे कुरुक्षेत्रे", tmp_path)
    assert results == []


def test_missing_local_artifact_is_excluded_from_citations(tmp_path):
    artifact_path = _write_fixture(tmp_path)
    artifact_path.unlink()
    results = MODULE.load_and_resolve("धर्मक्षेत्रे कुरुक्षेत्रे", tmp_path)
    assert results == []
