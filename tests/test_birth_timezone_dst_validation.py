"""Timezone edge cases for deterministic birth-time parsing."""
import pytest

from vedic_calc import parse_local_datetime


def test_parse_local_datetime_accepts_unambiguous_kanpur_time():
    parsed = parse_local_datetime("1982-01-01", "00:30", "Asia/Kolkata")
    assert parsed.isoformat() == "1982-01-01T00:30:00+05:30"


def test_parse_local_datetime_rejects_nonexistent_dst_wall_time():
    with pytest.raises(ValueError, match="does not exist"):
        parse_local_datetime("2024-03-10", "02:30", "America/New_York")


def test_parse_local_datetime_rejects_ambiguous_dst_wall_time():
    with pytest.raises(ValueError, match="ambiguous"):
        parse_local_datetime("2024-11-03", "01:30", "America/New_York")


def test_parse_local_datetime_rejects_unknown_timezone():
    with pytest.raises(ValueError, match="valid ISO date"):
        parse_local_datetime("1982-01-01", "00:30", "Not/A_Timezone")
