"""Edition-aware scripture passage lookup with strict provenance gates.

A citation is returned only when its source, edition and acquired artifact
all resolve and both source/edition rights permit the intended use.
"""
import json
import re
import unicodedata
from pathlib import Path
from typing import Any

SAFE_RIGHTS = {"public_domain", "open_licence", "permission_granted"}
HEX_SHA256 = re.compile(r"^[0-9a-f]{64}$")

# Common conversational words are not useful as exact corpus search terms.
# Keep this deliberately small and multilingual; substantive terms remain AND-matched.
QUERY_STOP_WORDS = {
    "a", "an", "and", "are", "about", "can", "could", "does", "for", "from",
    "give", "how", "in", "is", "it", "me", "of", "on", "please", "say",
    "tell", "that", "the", "their", "this", "to", "what", "when", "where",
    "which", "who", "why", "with", "would",
    "कृपया", "बताइए", "बताओ", "क्या", "कैसे", "कब", "कहाँ", "क्यों",
    "के", "की", "का", "को", "में", "से", "और", "पर", "है", "हैं",
    "था", "थे", "थी", "एक", "मुझे", "बारे", "बता", "समझाइए",
}


def query_terms(value: str) -> list[str]:
    """Remove common conversational filler while preserving all substantive terms."""
    return [
        token for token in normalize_text(value).split()
        if token not in QUERY_STOP_WORDS
    ]


def normalize_text(value: str) -> str:
    value = unicodedata.normalize("NFKC", str(value)).casefold()
    value = "".join(ch if ch.isalnum() or ch.isspace()
                    or unicodedata.category(ch).startswith("M") else " "
                    for ch in value)
    return " ".join(value.split())


def resolve_passages(query: str, registry: dict[str, Any],
                     manifest: dict[str, Any],
                     catalogue: dict[str, Any], limit: int = 5) -> list[dict[str, Any]]:
    """Return matching passages with edition-specific citations; fail closed."""
    normalized_query = normalize_text(query)
    tokens = query_terms(query)
    if not normalized_query or not tokens:
        return []
    sources = registry.get("sources")
    editions = registry.get("editions")
    artifacts = manifest.get("artifacts")
    passages = catalogue.get("passages")
    if not all(isinstance(items, list) for items in (sources, editions, artifacts, passages)):
        return []

    # Ignore malformed identifiers instead of allowing unhashable JSON values
    # (for example, a list used as source_id) to crash the public search route.
    source_by_id = {
        x["source_id"]: x for x in sources
        if isinstance(x, dict) and isinstance(x.get("source_id"), str)
    }
    edition_by_id = {
        x["edition_id"]: x for x in editions
        if isinstance(x, dict) and isinstance(x.get("edition_id"), str)
    }
    artifact_by_id = {
        x["artifact_id"]: x for x in artifacts
        if isinstance(x, dict) and isinstance(x.get("artifact_id"), str)
    }
    query_tokens = set(tokens)
    results = []
    for passage in passages:
        if not isinstance(passage, dict):
            continue
        source = source_by_id.get(passage.get("source_id"))
        edition = edition_by_id.get(passage.get("edition_id"))
        artifact = artifact_by_id.get(passage.get("artifact_id"))
        if not source or not edition or not artifact:
            continue
        if source.get("ingestion_status") != "text_ingested":
            continue
        if edition.get("text_status") not in {"digitized", "transcribed", "ocr_complete"}:
            continue
        if not str(source.get("rights_evidence", "")).strip() or not str(edition.get("rights_evidence", "")).strip():
            continue
        if not isinstance(artifact.get("sha256"), str) or not HEX_SHA256.fullmatch(artifact["sha256"]):
            continue
        if edition.get("source_id") != source.get("source_id"):
            continue
        if artifact.get("source_id") != source.get("source_id") or artifact.get("edition_id") != edition.get("edition_id"):
            continue
        if source.get("rights_status") not in SAFE_RIGHTS or edition.get("rights_status") not in SAFE_RIGHTS:
            continue
        if source.get("ingestion_status") == "blocked":
            continue
        text = str(passage.get("text_original", "")).strip()
        location = str(passage.get("location", "")).strip()
        passage_id = str(passage.get("passage_id", "")).strip()
        if not text or not location or not passage_id:
            continue
        confidence = passage.get("extraction_confidence")
        if not isinstance(confidence, (int, float)) or isinstance(confidence, bool) or not 0.0 <= confidence <= 1.0:
            continue
        if confidence < 0.90:
            continue
        work_title = str(passage.get("work_title", ""))
        keywords = str(passage.get("keywords", ""))
        normalized_text = normalize_text(text)
        normalized_location = normalize_text(location)
        normalized_work = normalize_text(work_title)
        normalized_keywords = normalize_text(keywords)
        haystack = " ".join([
            normalized_text, normalized_location, normalized_work, normalized_keywords,
        ])
        if not query_tokens.issubset(set(haystack.split())):
            continue

        # Rank exact phrase matches in the actual passage above metadata-only matches.
        if normalized_query in normalized_text:
            relevance = 0
        elif normalized_query in normalized_location:
            relevance = 1
        elif normalized_query in normalized_work:
            relevance = 2
        elif normalized_query in normalized_keywords:
            relevance = 3
        else:
            relevance = 4
        results.append({
            "_relevance": relevance,
            "passage_id": passage_id,
            "work_title": work_title or str(source.get("work_title", "")),
            "source_id": source["source_id"],
            "edition_id": edition["edition_id"],
            "edition_label": edition.get("edition_label"),
            "publisher_or_repository": edition.get("publisher_or_repository"),
            "location": location,
            "text_original": text,
            "language": passage.get("language", edition.get("language")),
            "script": passage.get("script", source.get("script")),
            "citation_status": "citation_resolved",
            "rights_status": edition.get("rights_status"),
            "source_access_url": source.get("access_url"),
            "rights_url": edition.get("rights_url") or source.get("rights_url"),
            "source_rights_evidence": source.get("rights_evidence"),
            "edition_rights_evidence": edition.get("rights_evidence"),
            "extraction_confidence": confidence,
            "extraction_confidence_basis": edition.get("extraction_confidence_basis"),
            "textual_verification_status": edition.get("textual_verification_status", "not_recorded"),
        })
    results.sort(key=lambda item: item["_relevance"])
    bounded_limit = max(1, min(int(limit), 20))
    selected = results[:bounded_limit]
    for item in selected:
        item.pop("_relevance", None)
    return selected


def load_and_resolve(query: str, root: Path, limit: int = 5) -> list[dict[str, Any]]:
    """Load the versioned source inputs; missing/invalid inputs return no evidence."""
    try:
        registry = json.loads((root / "data/scripture_source_registry.json").read_text(encoding="utf-8"))
        manifest = json.loads((root / "data/scripture_ingestion_manifest.json").read_text(encoding="utf-8"))
        catalogue = json.loads((root / "data/scripture_passages.json").read_text(encoding="utf-8"))
        if not all(isinstance(x, dict) for x in (registry, manifest, catalogue)):
            return []
        return resolve_passages(query, registry, manifest, catalogue, limit)
    except (OSError, UnicodeError, json.JSONDecodeError, TypeError, ValueError):
        return []
