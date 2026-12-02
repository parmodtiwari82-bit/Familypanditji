import json
from pathlib import Path

from backend.scripture_corpus_validation import validate_scripture_corpus


def write_json(root: Path, relative: str, value):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")


def test_repository_scripture_corpus_has_no_structural_errors():
    root = Path(__file__).resolve().parents[1]
    report = validate_scripture_corpus(root)
    assert report["ok"], report["errors"]
    assert report["counts"]["passages"] == 818
    assert report["counts"]["verified_artifact_hashes"] >= 2


def test_validator_detects_duplicate_passage_ids_and_broken_references(tmp_path):
    write_json(tmp_path, "data/scripture_source_registry.json", {
        "sources": [{"source_id": "s", "ingestion_status": "text_ingested"}],
        "editions": [{"edition_id": "e", "source_id": "wrong"}],
    })
    write_json(tmp_path, "data/scripture_ingestion_manifest.json", {"artifacts": []})
    passage = {
        "passage_id": "p", "source_id": "s", "edition_id": "e",
        "artifact_id": "missing", "text_original": "मन्त्र", "location": "1.1",
        "extraction_confidence": 0.99,
    }
    write_json(tmp_path, "data/scripture_passages.json", {"passages": [passage, passage]})
    report = validate_scripture_corpus(tmp_path)
    assert not report["ok"]
    assert any("duplicate passage_id" in item for item in report["errors"])
    assert any("unknown artifact_id" in item for item in report["errors"])
    assert any("edition/source relationship mismatch" in item for item in report["errors"])


def test_missing_checksum_is_warning_not_false_validation_success(tmp_path):
    write_json(tmp_path, "data/scripture_source_registry.json", {"sources": [], "editions": []})
    write_json(tmp_path, "data/scripture_ingestion_manifest.json", {"artifacts": [{
        "artifact_id": "a", "storage_ref": "data/scripture_artifacts/a.json"
    }]})
    write_json(tmp_path, "data/scripture_passages.json", {"passages": []})
    write_json(tmp_path, "data/scripture_artifacts/a.json", {"text": "test"})
    report = validate_scripture_corpus(tmp_path)
    assert report["ok"]
    assert report["counts"]["artifacts_without_valid_hash"] == 1
    assert any("citation gate remains closed" in item for item in report["warnings"])
