"""Release gate contract tests for mandatory human and production blockers.

These tests prevent local beta readiness from being mistaken for a production
launch approval. They validate the API contract, not the operational state of
external providers or human sign-offs.
"""
from fastapi.testclient import TestClient

from main import app


def test_release_gate_keeps_unverified_critical_work_as_blockers():
    payload = TestClient(app).get("/api/release/readiness").json()

    required_blockers = {
        "validated_panchang_conventions",
        "validated_jyotish_engine",
        "verified_pandit_booking",
        "payment_gateway",
        "acharya_content_signoff",
        "production_voice_service",
        "live_hosting_verified",
    }

    assert required_blockers.issubset(set(payload["pending"]))
    assert all(payload["checks"][name] is False for name in required_blockers)
    assert payload["production_release_ready"] is False
    assert payload["release_status"] == "development_beta_not_production_ready"


def test_local_readiness_does_not_override_production_release_gate():
    client = TestClient(app)

    local = client.get("/ready")
    release = client.get("/api/release/readiness")

    assert local.status_code in (200, 503)
    assert release.status_code == 200
    assert release.json()["production_release_ready"] is False
    assert local.json()["scope"] == "local_application_files_and_catalogue_structure_only"
