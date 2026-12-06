"""Edition-aware scripture passage lookup with strict provenance gates.

A citation is returned only when its source, edition and acquired artifact
all resolve and both source/edition rights permit the intended use.
"""
import json
import re
import unicodedata
from pathlib import Path
from typing import Any

from indic_transliteration import sanscript

SAFE_RIGHTS = {"public_domain", "open_licence", "permission_granted"}
HEX_SHA256 = re.compile(r"^[0-9a-f]{64}$")


def normalize_text(value: str) -> str:
    value = unicodedata.normalize("NFKC", str(value)).casefold()
    value = "".join(ch if ch.isalnum() or ch.isspace()
                    or unicodedata.category(ch).startswith("M") else " "
                    for ch in value)
    return " ".join(value.split())


def _query_variants(original_query: str, normalized_query: str, stop_words: set[str]) -> list[tuple[set[str], str]]:
    """Build literal and ITRANS-to-Devanagari token variants for query matching."""
    variants: list[tuple[set[str], str]] = []
    candidates = [normalized_query]
    try:
        transliterated = normalize_text(
            sanscript.transliterate(original_query, sanscript.ITRANS, sanscript.DEVANAGARI)
        )
        if transliterated and transliterated != normalized_query:
            candidates.append(transliterated)
    except (TypeError, ValueError):
        # Keep literal search available if a query contains unsupported input.
        pass
    for candidate in candidates:
        tokens = set(candidate.split())
        content_tokens = tokens - stop_words
        if content_tokens:
            tokens = content_tokens
        if tokens and all(tokens != existing[0] for existing in variants):
            variants.append((tokens, candidate))
    return variants


def resolve_passages(query: str, registry: dict[str, Any],
                     manifest: dict[str, Any],
                     catalogue: dict[str, Any], limit: int = 5) -> list[dict[str, Any]]:
    """Return matching passages with edition-specific citations; fail closed."""
    normalized_query = normalize_text(query)
    if not normalized_query:
        return []
    source_records = [x for x in registry.get("sources", []) if isinstance(x, dict)]
    edition_records = [x for x in registry.get("editions", []) if isinstance(x, dict)]
    artifact_records = [x for x in manifest.get("artifacts", []) if isinstance(x, dict)]
    # Ambiguous identifiers must never be resolved by silently taking the last
    # record in a dictionary comprehension: that could attach a citation to the
    # wrong source, edition, or acquired artifact.
    for records, key in (
        (source_records, "source_id"),
        (edition_records, "edition_id"),
        (artifact_records, "artifact_id"),
    ):
        identifiers = [record.get(key) for record in records if record.get(key)]
        if len(identifiers) != len(set(identifiers)):
            return []
    source_by_id = {x.get("source_id"): x for x in source_records}
    edition_by_id = {x.get("edition_id"): x for x in edition_records}
    artifact_by_id = {x.get("artifact_id"): x for x in artifact_records}
    # Remove common question words before matching so natural-language questions
    # can retrieve a verse without requiring every grammatical word to occur in it.
    stop_words = {
        "का", "की", "के", "में", "से", "और", "या", "है", "हैं", "था", "थे",
        "क्या", "कैसे", "क्यों", "कब", "कौन", "किस", "किसका", "बताओ", "बताइए",
        "समझाओ", "समझाइए", "अर्थ", "महत्व", "विषय", "बारे", "मुझे", "कृपया",
        "the", "a", "an", "is", "are", "was", "were", "of", "in", "on", "for",
        "to", "and", "or", "what", "how", "why", "when", "who", "tell", "me",
        "explain", "please", "about", "meaning",
        "च", "तु", "हि", "एव", "वा", "अपि",
        # Common Sanskrit interrogatives and grammatical auxiliaries.
        "किम्", "कथम्", "कुतः", "कदा", "कः", "कस्य", "कस्मिन्",
        "कानि", "कुत्र", "कस्मात्", "अस्ति", "स्तः", "सन्ति",
        "भवति", "भवन्ति", "वदतु", "व्याख्याहि", "कथयतु",
    }
    query_variants = _query_variants(query, normalized_query, stop_words)
    if not query_variants:
        return []
    results = []
    for passage in catalogue.get("passages", []):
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
        haystack = normalize_text(" ".join([
            text, location, str(passage.get("work_title", "")),
            str(passage.get("keywords", "")), passage_id,
        ]))
        passage_tokens = set(haystack.split())
        # Compare literal and transliterated forms independently; do not mix
        # scripts into one token set, which would unfairly penalize either form.
        best_match = None
        for query_tokens, query_form in query_variants:
            matched_tokens = query_tokens.intersection(passage_tokens)
            minimum_matches = 1 if len(query_tokens) == 1 else len(query_tokens) // 2 + 1
            if len(matched_tokens) < minimum_matches:
                continue
            relevance = len(matched_tokens) / len(query_tokens)
            if query_form in haystack:
                relevance += 1.0
            if best_match is None or relevance > best_match[0]:
                best_match = (relevance, matched_tokens)
        if best_match is None:
            continue
        relevance = best_match[0]
        results.append((relevance, confidence, {
            "passage_id": passage_id,
            "work_title": str(passage.get("work_title") or source.get("work_title")),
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
        }))
    results.sort(key=lambda item: (item[0], item[1], item[2]["passage_id"]), reverse=True)
    return [item[2] for item in results[:max(1, min(int(limit), 20))]]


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
