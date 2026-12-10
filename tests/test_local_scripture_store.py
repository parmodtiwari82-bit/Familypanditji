"""Regression checks for Family Pandit Ji's self-hosted scripture collection.

These tests intentionally read checked-in files only. Scripture lookup must not
depend on a live search engine or a third-party content endpoint at question time.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_json(relative_path):
    return json.loads((ROOT / relative_path).read_text(encoding="utf-8"))


def test_bhagavad_gita_is_stored_as_a_complete_local_verse_collection():
    registry = read_json("data/scripture_source_registry.json")
    manifest = read_json("data/scripture_ingestion_manifest.json")
    catalogue = read_json("data/scripture_passages.json")

    source_id = "bhagavad-gita.sanskrit.gita-unlicense"
    edition_id = "bhagavad-gita.sanskrit.gita-unlicense.commit-c6fce395"
    artifact_id = "bhagavad-gita.sanskrit.gita-unlicense.701-verses"
    source = next(item for item in registry["sources"] if item["source_id"] == source_id)
    edition = next(item for item in registry["editions"] if item["edition_id"] == edition_id)
    artifact = next(item for item in manifest["artifacts"] if item["artifact_id"] == artifact_id)

    assert source["ingestion_status"] == "text_ingested"
    assert source["rights_status"] == "public_domain"
    assert edition["text_status"] in {"digitized", "transcribed", "ocr_complete"}
    assert edition["rights_status"] == "public_domain"

    artifact_path = ROOT / artifact["storage_ref"]
    assert artifact_path.is_file(), "The scripture artifact must be shipped inside this repository."
    actual_sha256 = hashlib.sha256(artifact_path.read_bytes()).hexdigest()
    assert actual_sha256 == artifact["sha256"], "Stored scripture artifact checksum changed."

    stored = json.loads(artifact_path.read_text(encoding="utf-8"))
    local_verses = stored["passages"]
    indexed_passages = [
        passage for passage in catalogue["passages"]
        if passage.get("source_id") == source_id
        and passage.get("edition_id") == edition_id
        and passage.get("artifact_id") == artifact_id
    ]

    assert len(local_verses) == 701
    assert len(indexed_passages) == 701
    local_text_by_location = {
        (item["chapter_number"], item["verse_number"]): item["text_original"]
        for item in local_verses
    }
    assert len(local_text_by_location) == 701

    # Pin the chapter/verse distribution of this exact upstream artefact.
    # This guards against a valid-length file that silently drops or duplicates
    # verses in one chapter while retaining the overall 701-record count.
    expected_chapter_counts = {
        1: 47, 2: 72, 3: 43, 4: 42, 5: 29, 6: 47,
        7: 30, 8: 28, 9: 34, 10: 42, 11: 55, 12: 20,
        13: 35, 14: 27, 15: 20, 16: 24, 17: 28, 18: 78,
    }
    actual_chapter_counts = {}
    for chapter, _verse in local_text_by_location:
        actual_chapter_counts[chapter] = actual_chapter_counts.get(chapter, 0) + 1
    assert actual_chapter_counts == expected_chapter_counts
    for chapter, expected_count in expected_chapter_counts.items():
        verse_numbers = sorted(
            verse for (chapter_number, verse) in local_text_by_location
            if chapter_number == chapter
        )
        assert verse_numbers == list(range(1, expected_count + 1)), (
            f"Chapter {chapter} has missing, duplicated or non-contiguous verse numbers"
        )

    for passage in indexed_passages:
        chapter, verse = map(int, passage["passage_id"].removeprefix("bg-").split("-"))
        assert local_text_by_location[(chapter, verse)] == passage["text_original"]


def test_scripture_lookup_reads_repository_files_without_network_access():
    import importlib.util

    module_path = ROOT / "backend" / "scripture_citations.py"
    spec = importlib.util.spec_from_file_location("scripture_citations_local_test", module_path)
    assert spec and spec.loader
    scripture_citations = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(scripture_citations)

    # The resolver's storage boundary is the checked-in local JSON corpus.
    assert callable(scripture_citations.load_and_resolve)
    assert "read_text" in scripture_citations.load_and_resolve.__code__.co_names
    assert "httpx" not in scripture_citations.load_and_resolve.__code__.co_names
    assert "requests" not in scripture_citations.load_and_resolve.__code__.co_names
