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
    assert payload["source_status"] == "ai_answer_with_resolved_passages"
    assert payload["evidence_status"] == "scripture_citations_resolved"
    assert "bhagavad-gita" in captured["context"].lower()
    assert "bg-01-01" in captured["context"]
    assert payload["scripture_citations"][0]["passage_id"] == "bg-01-01"
    assert payload["answer"] == "स्रोत सहित परीक्षण उत्तर।"
