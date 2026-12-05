#!/usr/bin/env python3
"""Verify scripture artifact bytes, provenance and rights-safe eligibility.

This checks byte integrity and metadata gates only; it cannot establish textual
authenticity, OCR correctness, religious correctness or legal rights itself.
"""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "data/scripture_ingestion_manifest.json"
REGISTRY = ROOT / "data/scripture_source_registry.json"
CATALOGUE = ROOT / "data/scripture_passages.json"
HEX_SHA256 = re.compile(r"^[0-9a-f]{64}$")
ELIGIBLE_RIGHTS = {"public_domain", "open_licence", "permission_granted"}
TEXT_READY = {"digitized", "transcribed", "ocr_complete", "text_ingested", "text_ingested_review_pending"}


def _safe_artifact_path(storage_ref, root):
    if not isinstance(storage_ref, str) or not storage_ref.strip():
        raise ValueError("storage_ref must be a non-empty repository-relative path")
    candidate = Path(storage_ref)
    if candidate.is_absolute() or candidate.as_posix().startswith(("..", "./")):
        raise ValueError("storage_ref must be a repository-relative path inside the repository")
    resolved_root = root.resolve()
    resolved = (resolved_root / candidate).resolve()
    if resolved != resolved_root and resolved_root not in resolved.parents:
        raise ValueError("storage_ref escapes repository root")
    return resolved


def _index_records(records, label, errors):
    """Build a fail-closed ID index without trusting JSON value types."""
    if not isinstance(records, list):
        errors.append(f"{label} must be an array")
        return {}
    indexed = {}
    for index, record in enumerate(records):
        item_label = f"{label}[{index}]"
        if not isinstance(record, dict):
            errors.append(f"{item_label}: record must be an object")
            continue
        record_id = record.get("source_id" if label == "sources" else "edition_id")
        if not isinstance(record_id, str) or not record_id.strip():
            errors.append(f"{item_label}: identifier must be a non-empty string")
            continue
        if record_id in indexed:
            errors.append(f"{item_label}: duplicate identifier {record_id!r}")
            continue
        indexed[record_id] = record
    return indexed


def validate_artifact_files(manifest, registry, catalogue, root):
    errors = []
    if not isinstance(manifest, dict):
        return ["manifest must be an object"]
    if not isinstance(registry, dict):
        return ["registry must be an object"]
    if not isinstance(catalogue, dict):
        return ["catalogue must be an object"]

    sources = _index_records(registry.get("sources", []), "sources", errors)
    editions = _index_records(registry.get("editions", []), "editions", errors)
    artifacts = manifest.get("artifacts", [])
    passages = catalogue.get("passages", [])
    if not isinstance(artifacts, list):
        errors.append("artifacts must be an array")
        artifacts = []
    if not isinstance(passages, list):
        errors.append("passages must be an array")
        passages = []

    artifact_ids = set()
    for index, item in enumerate(artifacts):
        label = f"artifacts[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{label}: record must be an object")
            continue
        aid = item.get("artifact_id")
        if not isinstance(aid, str) or not aid.strip():
            errors.append(f"{label}: artifact_id must be a non-empty string")
        elif aid in artifact_ids:
            errors.append(f"{label}: artifact_id must be unique and non-empty")
        else:
            artifact_ids.add(aid)

        source = sources.get(item.get("source_id"))
        edition = editions.get(item.get("edition_id"))
        if not source or not edition or edition.get("source_id") != item.get("source_id"):
            errors.append(f"{label}: source/edition provenance does not resolve")
        else:
            if source.get("rights_status") not in ELIGIBLE_RIGHTS:
                errors.append(f"{label}: source rights are not cleared for ingestion")
            if edition.get("rights_status") not in ELIGIBLE_RIGHTS:
                errors.append(f"{label}: edition rights are not cleared for ingestion")
            if edition.get("text_status") not in TEXT_READY:
                errors.append(f"{label}: edition text is not marked digitized/transcribed/OCR-complete")
        digest = item.get("sha256")
        if digest is None:
            pass
        elif not isinstance(digest, str) or not HEX_SHA256.fullmatch(digest):
            errors.append(f"{label}: invalid SHA-256")
            continue
        try:
            path = _safe_artifact_path(item.get("storage_ref"), root)
            if not path.is_file():
                errors.append(f"{label}: artifact file does not exist")
                continue
            actual = hashlib.sha256(path.read_bytes()).hexdigest()
            if digest is not None and actual != digest:
                errors.append(f"{label}: SHA-256 does not match artifact bytes")
        except (OSError, ValueError) as exc:
            errors.append(f"{label}: {exc}")
    for index, passage in enumerate(passages):
        if not isinstance(passage, dict):
            errors.append(f"passages[{index}]: record must be an object")
        elif not isinstance(passage.get("artifact_id"), str) or passage.get("artifact_id") not in artifact_ids:
            errors.append(f"passages[{index}]: artifact_id does not resolve")
    return errors


def main():
    try:
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
        catalogue = json.loads(CATALOGUE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Cannot read scripture artifact inputs: {exc}")
        return 1
    errors = validate_artifact_files(manifest, registry, catalogue, ROOT)
    if errors:
        print("Scripture artifact integrity validation failed:")
        print("\n".join(f"- {error}" for error in errors))
        return 1
    print("Scripture artifact validation passed (provenance, available checksums and passage references).")
    for index, item in enumerate(manifest.get("artifacts", [])):
        if isinstance(item, dict) and item.get("sha256") is None:
            print(f"WARNING: artifacts[{index}]: SHA-256 not recorded; byte integrity not verified")
    print("No claim is made about authenticity, OCR correctness or religious accuracy.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
