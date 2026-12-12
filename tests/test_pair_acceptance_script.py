from tools.kundali_pair_acceptance import birth_payload


def test_private_acceptance_payload_uses_runtime_values_only():
    payload = birth_payload(
        "1982-01-01", "00:30", 26.4499, 80.3319, "Asia/Kolkata", "jpl"
    )
    assert payload == {
        "birth_date": "1982-01-01",
        "birth_time": "00:30",
        "latitude": 26.4499,
        "longitude": 80.3319,
        "timezone": "Asia/Kolkata",
        "engine": "jpl",
    }
