"""Reject non-finite coordinates before astronomical calculations."""
import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


@pytest.mark.parametrize("field,value", [
    ("latitude", float("nan")),
    ("latitude", float("inf")),
    ("latitude", float("-inf")),
    ("longitude", float("nan")),
    ("longitude", float("inf")),
    ("longitude", float("-inf")),
])
def test_kundli_api_rejects_non_finite_coordinates(field, value):
    payload = {
        "birth_date": "1982-01-01",
        "birth_time": "00:30",
        "latitude": 26.4499,
        "longitude": 80.3319,
        "timezone": "Asia/Kolkata",
        "engine": "approximate",
    }
    payload[field] = value
    response = client.post("/api/kundli/calculate", json=payload)
    assert response.status_code == 422
