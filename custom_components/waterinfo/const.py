"""Constants for the Waterinfo Vlaanderen integration."""

from __future__ import annotations

from datetime import timedelta

DOMAIN = "waterinfo"
NAME = "Waterinfo Vlaanderen"

CONF_STATION_NO = "station_no"
DEFAULT_SCAN_INTERVAL = timedelta(minutes=15)
WATERINFO_BASE_URL = "https://waterinfo.vlaanderen.be"
WATERINFO_KIWIS_PATH = "/tsmpub/KiWIS/KiWIS"
