"""Integration contracts for scripture-grounded Pandit Ji answers."""
import asyncio

import main as backend_main
from fastapi.testclient import TestClient


client = TestClient(backend_main.app)


def test_ask_returns_real_gita_passage_with_edition_specific_citation(monkeypatch):
    async def no_ai_answer(question, language, context):
        return None

    monkeypatch.setattr(backend_main, "ask_ai", no_ai_answer)

    response = client.post(
        "/api/ask",
        json={"question": "धर्मक्षेत्रे कुरुक्षेत्रे", "language": "hi"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["mode"] == "scripture-corpus-extract"
    assert payload["evidence_status"] == "scripture_citations_resolved"
    assert payload["source_status"] == "edition_specific_passages_retrieved"
    assert payload["requires_human_approval"] is False
    assert payload["needs_acharya_review"] is False
    assert "धर्मक्षेत्रे कुरुक्षेत्रे" in payload["answer"]
    assert payload["scripture_citations"]
    citation = payload["scripture_citations"][0]
    assert citation["passage_id"] == "bg-01-01"
    assert citation["location"] == "अध्याय 1, श्लोक 1"
    assert citation["textual_verification_status"] == "not_independently_cross_checked"


def test_ai_answer_receives_scripture_context_and_keeps_citation_metadata(monkeypatch):
    captured = {}

    async def grounded_ai_answer(question, language, context):
        captured["context"] = context
        return "स्रोत सहित परीक्षण उत्तर।"

    monkeypatch.setattr(backend_main, "ask_ai", grounded_ai_answer)

    response = client.post(
        "/api/ask",
        json={"question": "धर्मक्षेत्रे कुरुक्षेत्रे", "language": "hi"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["mode"] == "ai-provider"
    assert payload["source_status"] == "ai_answer_with_retrieved_passages_citation_unverified"
    assert payload["evidence_status"] == "scripture_passages_retrieved_answer_citation_unverified"
    assert "bhagavad-gita" in captured["context"].lower()
    assert "bg-01-01" in captured["context"]
    assert payload["scripture_citations"][0]["passage_id"] == "bg-01-01"
    assert payload["answer"] == "स्रोत सहित परीक्षण उत्तर।"


def test_ai_answer_filters_scripture_citation_not_found_in_retrieved_editions(monkeypatch):
    async def fabricated_citation(question, language, context):
        return "यह दावा प्रमाणित है [Bhagavad Gita, Fake Edition, अध्याय 99, श्लोक 99]।"

    monkeypatch.setattr(backend_main, "ask_ai", fabricated_citation)

    response = client.post(
        "/api/ask",
        json={"question": "धर्मक्षेत्रे कुरुक्षेत्रे", "language": "hi"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["source_status"] == "ai_answer_with_unresolved_scripture_citation_removed"
    assert "Fake Edition" not in payload["answer"]
    assert "अध्याय 99" not in payload["answer"]
    assert "शास्त्रीय संदर्भ हटा दिया गया है" in payload["answer"]
    assert "शास्त्र से प्रमाणित न मानें" in payload["answer"]


def test_scripture_citation_filter_keeps_exact_retrieved_reference():
    passage = {
        "work_title": "Bhagavad Gita",
        "edition_label": "Test public-domain edition",
        "location": "Chapter 1, Verse 1",
    }
    answer = "The passage says this [Bhagavad Gita, Test public-domain edition, Chapter 1, Verse 1]."
    filtered, valid_count, removed_count = backend_main.filter_unresolved_scripture_citations(
        answer, [passage]
    )
    assert filtered == answer
    assert valid_count == 1
    assert removed_count == 0


def test_unsupported_question_fails_closed_without_ai_or_scripture_evidence(monkeypatch):
    async def no_ai_answer(question, language, context):
        return None

    monkeypatch.setattr(backend_main, "ask_ai", no_ai_answer)
    monkeypatch.setattr(backend_main, "load_and_resolve", lambda *args, **kwargs: [])

    response = client.post(
        "/api/ask",
        json={"question": "किसी अज्ञात अनुष्ठान का सटीक विधान बताइए", "language": "hi"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["mode"] == "curated-beta-fallback"
    assert payload["evidence_status"] == "no_source_match"
    assert payload["source_status"] == "no_matching_source"
    assert payload["scripture_citations"] == []
    assert "समर्थित स्रोत नहीं मिला" in payload["answer"]


def test_ai_answer_without_retrieved_passages_is_explicitly_unverified(monkeypatch):
    captured = {}

    async def ungrounded_ai_answer(question, language, context):
        captured["context"] = context
        return "यह केवल एक सामान्य, अप्रमाणित उत्तर है।"

    monkeypatch.setattr(backend_main, "ask_ai", ungrounded_ai_answer)
    monkeypatch.setattr(backend_main, "load_and_resolve", lambda *args, **kwargs: [])

    response = client.post(
        "/api/ask",
        json={"question": "किसी अज्ञात अनुष्ठान का सटीक विधान बताइए", "language": "hi"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["mode"] == "ai-provider"
    assert payload["evidence_status"] == "not_source_grounded"
    assert payload["source_status"] == "ai_generated_unverified"
    assert payload["scripture_citations"] == []
    # The route passes only retrieved catalogue/scripture evidence; the AI adapter
    # adds its own explicit no-match placeholder when this context is empty.
    assert captured["context"] == ""

def test_unresolved_scripture_warning_is_explicit_in_all_supported_languages(monkeypatch):
    async def fabricated_citation(question, language, context):
        return "Unsupported claim [Bhagavad Gita, Fake Edition, Chapter 99, Verse 99]."

    monkeypatch.setattr(backend_main, "ask_ai", fabricated_citation)
    expected_warnings = {
        "hi": "शास्त्र से प्रमाणित न मानें",
        "sa": "शास्त्रेण प्रमाणितः इति न मन्यताम्",
        "en": "Do not treat the answer claim as scripturally proven",
    }

    for language, expected_warning in expected_warnings.items():
        response = client.post(
            "/api/ask",
            json={"question": "धर्मक्षेत्रे कुरुक्षेत्रे", "language": language},
        )

        assert response.status_code == 200
        payload = response.json()
        assert payload["source_status"] == "ai_answer_with_unresolved_scripture_citation_removed"
        assert "Fake Edition" not in payload["answer"]
        assert expected_warning in payload["answer"]


def test_scripture_prompt_context_includes_provenance_and_verification_limits():
    context = backend_main.format_scripture_evidence_for_prompt([{
        "work_title": "Bhagavad Gita",
        "source_id": "gita.work",
        "edition_label": "Public domain test edition",
        "edition_id": "gita.edition1",
        "location": "अध्याय 2, श्लोक 47",
        "passage_id": "gita.2.47",
        "rights_status": "public_domain",
        "edition_rights_evidence": "Public-domain edition record",
        "rights_url": "https://example.org/rights",
        "source_access_url": "https://example.org/text",
        "textual_verification_status": "not_independently_cross_checked",
        "extraction_confidence": 0.99,
        "extraction_confidence_basis": "OCR confidence; does not measure textual authenticity",
        "text_original": "कर्मण्येवाधिकारस्ते",
    }])

    assert "SOURCE_ID: gita.work" in context
    assert "RIGHTS_STATUS: public_domain" in context
    assert "RIGHTS_EVIDENCE: Public-domain edition record" in context
    assert "TEXTUAL_VERIFICATION_STATUS: not_independently_cross_checked" in context
    assert "EXTRACTION_CONFIDENCE: 0.99" in context
    assert "does not establish textual authenticity" in context
    assert "ORIGINAL TEXT: कर्मण्येवाधिकारस्ते" in context


def test_scripture_prompt_context_labels_missing_verification_metadata():
    context = backend_main.format_scripture_evidence_for_prompt([{
        "work_title": "Test text",
        "text_original": "परीक्षण पाठ",
    }])
    assert "TEXTUAL_VERIFICATION_STATUS: not_recorded" in context
    assert "EXTRACTION_CONFIDENCE: not_recorded" in context
    assert "RIGHTS_STATUS: not_recorded" in context



def test_ask_passes_source_and_edition_provenance_to_ai_in_supported_languages(monkeypatch):
    passage = {
        "work_title": "Bhagavad Gita",
        "source_id": "gita.work",
        "edition_label": "Test edition",
        "edition_id": "gita.edition",
        "location": "अध्याय 2, श्लोक 47",
        "passage_id": "gita.2.47",
        "rights_status": "public_domain",
        "source_rights_status": "open_licence",
        "edition_rights_status": "public_domain",
        "edition_rights_evidence": "Edition rights record",
        "source_rights_evidence": "Source rights record",
        "rights_url": "https://example.org/rights",
        "source_access_url": "https://example.org/text",
        "textual_verification_status": "not_independently_cross_checked",
        "extraction_confidence": 0.98,
        "extraction_confidence_basis": "OCR extraction confidence",
        "text_original": "कर्मण्येवाधिकारस्ते",
    }
    captured = []

    async def grounded_answer(question, language, context):
        captured.append((language, context))
        return "परीक्षण उत्तर।"

    monkeypatch.setattr(backend_main, "load_and_resolve", lambda *args, **kwargs: [passage])
    monkeypatch.setattr(backend_main, "ask_ai", grounded_answer)

    for language in ("hi", "sa", "en"):
        response = client.post(
            "/api/ask",
            json={"question": "कर्म और फल का सिद्धांत", "language": language},
        )
        assert response.status_code == 200
        assert response.json()["mode"] == "ai-provider"

    assert [language for language, _ in captured] == ["hi", "sa", "en"]
    for _, context in captured:
        assert "SOURCE_ID: gita.work" in context
        assert "SOURCE_RIGHTS_STATUS: open_licence" in context
        assert "EDITION_RIGHTS_STATUS: public_domain" in context
        assert "RIGHTS_EVIDENCE: Edition rights record" in context
        assert "TEXTUAL_VERIFICATION_STATUS: not_independently_cross_checked" in context
        assert "EXTRACTION_CONFIDENCE: 0.98" in context
        assert "does not establish textual authenticity" in context
        assert "ORIGINAL TEXT: कर्मण्येवाधिकारस्ते" in context
