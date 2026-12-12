from pathlib import Path
import sys

# CI runs pytest from backend/, so add the repository root explicitly.
REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
if str(REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT))

from tools.kundali_pair_acceptance import birth_payload


def test_private_acceptance_payload_uses_runtime_values_only():
    payload = birth_payload(
        "2000-02-03", "14:15", 12.5, 77.6, "Asia/Kolkata", "jpl"
    )
    assert payload == {
        "birth_date": "2000-02-03",
        "birth_time": "14:15",
        "latitude": 12.5,
        "longitude": 77.6,
        "timezone": "Asia/Kolkata",
        "engine": "jpl",
    }
