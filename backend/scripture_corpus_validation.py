"""Offline integrity checks for the local scripture corpus.

This validator reports data-quality blockers without changing publication or
citation eligibility. A successful structural check is not textual review.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
INPUTS = {
    "registry": "data/scripture_source_registry.json",
    "manifest": "data/scripture_ingestion_manifest.json",
    "catalogue": "data/scripture_passages.json",
}


def _load(root: Path, relative: str, errors: list[str]) -> dict[str, Any]:
    path = root / relative
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        errors.append(f"{relative}: cannot load valid UTF-8 JSON ({exc})")
        return {}
    if not isinstance(value, dict):
        errors.append(f"{relative}: top-level JSON value must be an object")
        return {}
    return value


def validate_scripture_corpus(root: Path) -> dict[str, Any]:
    """Return deterministic errors/warnings and counts for the local corpus."""
    root = Path(root)
    errors: list[str] = []
    warnings: list[str] = []
    registry = _load(root, INPUTS["registry"], errors)
    manifest = _load(root, INPUTS["manifest"], errors)
    catalogue = _load(root, INPUTS["catalogue"], errors)

    sources = registry.get("sources", [])
    editions = registry.get("editions", [])
    artifacts = manifest.get("artifacts", [])
    passages = catalogue.get("passages", [])
    for label, items in (("sources", sources), ("editions", editions),
                         ("artifacts", artifacts), ("passages", passages)):
        if not isinstance(items, list):
            errors.append(f"{label}: expected an array")
    sources = sources if isinstance(sources, list) else []
    editions = editions if isinstance(editions, list) else []
    artifacts = artifacts if isinstance(artifacts, list) else []
    passages = passages if isinstance(passages, list) else []

    def index(items: list[Any], key: str, label: str) -> dict[str, dict[str, Any]]:
        result: dict[str, dict[str, Any]] = {}
        for number, item in enumerate(items):
            if not isinstance(item, dict):
                errors.append(f"{label}[{number}]: expected an object")
                continue
            identity = item.get(key)
            if not isinstance(identity, str) or not identity.strip():
                errors.append(f"{label}[{number}]: missing {key}")
                continue
            if identity in result:
                errors.append(f"{label}: duplicate {key} {identity}")
            result[identity] = item
        return result

    source_by_id = index(sources, "source_id", "sources")
    edition_by_id = index(editions, "edition_id", "editions")
    artifact_by_id = index(artifacts, "artifact_id", "artifacts")
    seen_passages: set[str] = set()
    for number, passage in enumerate(passages):
        if not isinstance(passage, dict):
            errors.append(f"passages[{number}]: expected an object")
            continue
        pid = passage.get("passage_id")
        if not isinstance(pid, str) or not pid.strip():
            errors.append(f"passages[{number}]: missing passage_id")
        elif pid in seen_passages:
            errors.append(f"passages: duplicate passage_id {pid}")
        else:
            seen_passages.add(pid)
        source_id, edition_id, artifact_id = (
            passage.get("source_id"), passage.get("edition_id"), passage.get("artifact_id")
        )
        source = source_by_id.get(source_id)
        edition = edition_by_id.get(edition_id)
        artifact = artifact_by_id.get(artifact_id)
        if source is None:
            errors.append(f"{pid or number}: unknown source_id {source_id}")
        if edition is None:
            errors.append(f"{pid or number}: unknown edition_id {edition_id}")
        if artifact is None:
            errors.append(f"{pid or number}: unknown artifact_id {artifact_id}")
        if source and edition and edition.get("source_id") != source_id:
            errors.append(f"{pid}: edition/source relationship mismatch")
        if source and artifact and artifact.get("source_id") != source_id:
            errors.append(f"{pid}: artifact/source relationship mismatch")
        if edition and artifact and artifact.get("edition_id") != edition_id:
            errors.append(f"{pid}: artifact/edition relationship mismatch")
        if not str(passage.get("text_original", "")).strip():
            errors.append(f"{pid or number}: empty text_original")
        if not str(passage.get("location", "")).strip():
            errors.append(f"{pid or number}: empty location")
        confidence = passage.get("extraction_confidence")
        if (not isinstance(confidence, (int, float)) or isinstance(confidence, bool)
                or not 0 <= confidence <= 1):
            errors.append(f"{pid or number}: invalid extraction_confidence")

    verified_hashes = 0
    missing_hashes = 0
    for artifact_id, artifact in artifact_by_id.items():
        relative = artifact.get("storage_ref")
        if not isinstance(relative, str) or not relative.strip():
            errors.append(f"{artifact_id}: missing storage_ref")
            continue
        path = (root / relative).resolve()
        try:
            path.relative_to(root.resolve())
        except ValueError:
            errors.append(f"{artifact_id}: storage_ref escapes repository root")
            continue
        if not path.is_file():
            errors.append(f"{artifact_id}: artifact file missing ({relative})")
            continue
        expected = artifact.get("sha256")
        if not isinstance(expected, str) or not SHA256_RE.fullmatch(expected):
            missing_hashes += 1
            warnings.append(f"{artifact_id}: missing or invalid SHA-256; citation gate remains closed")
            continue
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != expected:
            errors.append(f"{artifact_id}: SHA-256 mismatch")
        else:
            verified_hashes += 1

    if not passages:
        warnings.append("Passage catalogue is empty")
    review_only = sum(
        1 for item in sources
        if isinstance(item, dict) and item.get("ingestion_status") != "text_ingested"
    )
    if review_only:
        warnings.append(f"{review_only} source record(s) are not marked text_ingested")
    return {
        "ok": not errors,
        "errors": errors,
        "warnings": warnings,
        "counts": {
            "sources": len(source_by_id),
            "editions": len(edition_by_id),
            "artifacts": len(artifact_by_id),
            "passages": len(passages),
            "verified_artifact_hashes": verified_hashes,
            "artifacts_without_valid_hash": missing_hashes,
        },
    }
