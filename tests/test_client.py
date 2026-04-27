"""Tests for Waterinfo client helpers."""

from datetime import datetime

from custom_components.waterinfo.client import normalize_station_no, _latest_numeric_row


def test_normalize_station_no_accepts_page_identifier() -> None:
    """Normalize station IDs copied from Waterinfo page URLs."""
    assert normalize_station_no("01P11_007") == "P11_007"


def test_normalize_station_no_keeps_api_identifier() -> None:
    """Keep station numbers already in API format."""
    assert normalize_station_no("p11_007") == "P11_007"


def test_latest_numeric_row_uses_newest_parseable_value() -> None:
    """Return the newest timestamp/value row and skip invalid values."""
    result = _latest_numeric_row(
        [
            ["2026-04-27T15:45:00.000+02:00", 0.1],
            ["2026-04-27T16:00:00.000+02:00", None],
            ["2026-04-27T16:15:00.000+02:00", 0.2],
        ]
    )

    assert result == (datetime.fromisoformat("2026-04-27T16:15:00+02:00"), 0.2)
