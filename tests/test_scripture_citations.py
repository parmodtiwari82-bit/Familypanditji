import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("scripture_citations", ROOT / "backend" / "scripture_citations.py")
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def fixture(rights="public_domain", confidence=0.99):
    registry = {
        "sources": [{"source_id":"gita.work","work_title":"Bhagavad Gita",
                     "script":"Devanagari","access_url":"https://example.org/gita","rights_url":"https://example.org/license","rights_status":rights,"rights_evidence":"Source license evidence","ingestion_status":"text_ingested"}],
        "editions": [{"edition_id":"gita.edition1","source_id":"gita.work",
                      "edition_label":"Test edition","publisher_or_repository":"Test archive",
                      "language":"sa","rights_url":"https://example.org/edition-license","rights_status":rights,"text_status":"transcribed","rights_evidence":"Edition license evidence"}]
    }
    manifest = {"artifacts":[{"artifact_id":"gita.artifact1","source_id":"gita.work",
                              "edition_id":"gita.edition1","sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"}]}
    catalogue = {"passages":[{"passage_id":"gita.2.47","source_id":"gita.work",
        "edition_id":"gita.edition1","artifact_id":"gita.artifact1",
        "work_title":"Bhagavad Gita","location":"अध्याय 2, श्लोक 47",
        "text_original":"कर्मण्येवाधिकारस्ते मा फलेषु कदाचन",
        "language":"sa","script":"Devanagari","extraction_confidence":confidence,
        "keywords":"कर्म फल"}]}
    return registry, manifest, catalogue


def test_real_ingested_gita_catalogue_resolves_with_provenance_metadata():
    found = MODULE.load_and_resolve("धर्मक्षेत्रे कुरुक्षेत्रे", ROOT)
    assert found
    assert found[0]["passage_id"] == "bg-01-01"
    assert found[0]["location"] == "अध्याय 1, श्लोक 1"
    assert found[0]["textual_verification_status"] == "not_independently_cross_checked"
    assert "does not measure textual authenticity" in found[0]["extraction_confidence_basis"]


def test_empty_corpus_returns_no_citations():
    assert MODULE.resolve_passages("कर्म", {"sources":[],"editions":[]},
                                   {"artifacts":[]}, {"passages":[]}) == []


def test_resolves_edition_specific_passage_and_location():
    r, m, c = fixture()
    found = MODULE.resolve_passages("कर्म फल", r, m, c)
    assert len(found) == 1
    assert found[0]["passage_id"] == "gita.2.47"
    assert found[0]["edition_id"] == "gita.edition1"
    assert found[0]["location"] == "अध्याय 2, श्लोक 47"
    assert found[0]["citation_status"] == "citation_resolved"
    assert found[0]["textual_verification_status"] == "not_recorded"
    assert found[0]["source_access_url"] == "https://example.org/gita"
    assert found[0]["rights_url"] == "https://example.org/edition-license"
    assert found[0]["source_rights_evidence"] == "Source license evidence"
    assert found[0]["edition_rights_evidence"] == "Edition license evidence"


def test_exact_passage_phrase_ranks_above_keyword_only_match():
    r, m, c = fixture()
    exact = dict(c["passages"][0])
    exact["passage_id"] = "gita.exact"
    exact["location"] = "अध्याय 3, श्लोक 1"
    exact["text_original"] = "कर्म फल का त्याग करके कर्तव्य का पालन"
    exact["keywords"] = "कर्तव्य निष्काम"
    c["passages"].append(exact)

    found = MODULE.resolve_passages("कर्म फल", r, m, c, limit=2)
    assert [item["passage_id"] for item in found] == ["gita.exact", "gita.2.47"]
    assert all("_relevance" not in item for item in found)


def test_scripture_search_limit_is_applied_after_relevance_sorting():
    r, m, c = fixture()
    exact = dict(c["passages"][0])
    exact["passage_id"] = "gita.exact"
    exact["text_original"] = "कर्म फल का त्याग"
    exact["keywords"] = "कर्म फल"
    c["passages"].append(exact)

    found = MODULE.resolve_passages("कर्म फल", r, m, c, limit=1)
    assert len(found) == 1
    assert found[0]["passage_id"] == "gita.exact"


def test_unknown_or_restricted_rights_never_return_citations():
    r, m, c = fixture("unknown")
    assert MODULE.resolve_passages("कर्म फल", r, m, c) == []


def test_low_confidence_extraction_never_returns_exact_citation():
    r, m, c = fixture(confidence=0.75)
    assert MODULE.resolve_passages("कर्म फल", r, m, c) == []


def test_artifact_must_match_source_and_edition():
    r, m, c = fixture()
    m["artifacts"][0]["edition_id"] = "different.edition"
    assert MODULE.resolve_passages("कर्म फल", r, m, c) == []


def test_query_requires_all_terms_to_match():
    r, m, c = fixture()
    assert MODULE.resolve_passages("कर्म मोक्ष", r, m, c) == []

def test_missing_extraction_confidence_is_not_assumed_perfect():
    r, m, c = fixture()
    del c["passages"][0]["extraction_confidence"]
    assert MODULE.resolve_passages("कर्म फल", r, m, c) == []


def test_metadata_only_source_cannot_be_cited():
    r, m, c = fixture()
    r["sources"][0]["ingestion_status"] = "metadata_only"
    assert MODULE.resolve_passages("कर्म फल", r, m, c) == []


def test_missing_artifact_checksum_or_rights_evidence_blocks_citation():
    r, m, c = fixture()
    del m["artifacts"][0]["sha256"]
    assert MODULE.resolve_passages("कर्म फल", r, m, c) == []
    r, m, c = fixture()
    r["editions"][0]["rights_evidence"] = ""
    assert MODULE.resolve_passages("कर्म फल", r, m, c) == []



def test_boolean_confidence_is_rejected_even_though_bool_is_an_int():
    r, m, c = fixture(confidence=True)
    assert MODULE.resolve_passages("कर्म फल", r, m, c) == []


def test_confidence_above_one_or_below_zero_is_rejected():
    for confidence in (1.01, -0.01):
        r, m, c = fixture(confidence=confidence)
        assert MODULE.resolve_passages("कर्म फल", r, m, c) == []


def test_restricted_edition_blocks_citation_even_if_source_is_open():
    r, m, c = fixture()
    r["editions"][0]["rights_status"] = "restricted"
    assert MODULE.resolve_passages("कर्म फल", r, m, c) == []


def test_artifact_from_different_source_blocks_citation():
    r, m, c = fixture()
    m["artifacts"][0]["source_id"] = "another.work"
    assert MODULE.resolve_passages("कर्म फल", r, m, c) == []


def test_malformed_registry_collections_fail_closed():
    r, m, c = fixture()
    r["sources"] = {"source_id": "not-a-list"}
    assert MODULE.resolve_passages("कर्म फल", r, m, c) == []

    r, m, c = fixture()
    r["sources"].append({"source_id": ["unhashable", "identifier"]})
    assert MODULE.resolve_passages("कर्म फल", r, m, c)


def test_malformed_passage_collection_fails_closed():
    r, m, c = fixture()
    c["passages"] = None
    assert MODULE.resolve_passages("कर्म फल", r, m, c) == []


def test_malformed_registry_record_identifiers_are_ignored():
    r, m, c = fixture()
    r["editions"].insert(0, {"edition_id": {"bad": "identifier"}})
    m["artifacts"].insert(0, {"artifact_id": ["bad", "identifier"]})
    assert MODULE.resolve_passages("कर्म फल", r, m, c)


# Natural-language search tests protect strict evidence matching while removing filler.
def test_natural_language_query_ignores_common_hindi_and_english_filler_but_keeps_all_terms():
    r, m, c = fixture()
    found = MODULE.resolve_passages(
        "Please tell me about कर्म और फल के बारे में बताइए",
        r, m, c,
    )
    assert len(found) == 1
    assert found[0]["passage_id"] == "gita.2.47"


def test_natural_language_query_still_requires_every_substantive_term():
    r, m, c = fixture()
    assert MODULE.resolve_passages(
        "Please explain कर्म मोक्ष के बारे में",
        r, m, c,
    ) == []
