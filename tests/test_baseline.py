"""Baseline tests for the Waterinfo Vlaanderen integration."""

from custom_components.waterinfo.const import DOMAIN, NAME


def test_domain_and_name() -> None:
    """Validate the integration identity constants."""
    assert DOMAIN == "waterinfo"
    assert NAME == "Waterinfo Vlaanderen"
