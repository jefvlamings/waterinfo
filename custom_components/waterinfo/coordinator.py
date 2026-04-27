"""Data update coordinator for Waterinfo Vlaanderen."""

from __future__ import annotations

import logging

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.helpers.update_coordinator import UpdateFailed

from .client import WaterinfoClient, WaterinfoError, WaterinfoMeasurement
from .const import DEFAULT_SCAN_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)


class WaterinfoDataUpdateCoordinator(DataUpdateCoordinator[WaterinfoMeasurement]):
    """Coordinate Waterinfo Vlaanderen polling."""

    def __init__(
        self, hass: HomeAssistant, client: WaterinfoClient, station_no: str
    ) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            logger=_LOGGER,
            name=DOMAIN,
            update_interval=DEFAULT_SCAN_INTERVAL,
        )
        self.client = client
        self.station_no = station_no

    async def _async_update_data(self) -> WaterinfoMeasurement:
        """Fetch the latest Waterinfo station data."""
        try:
            return await self.client.async_get_latest_precipitation(self.station_no)
        except WaterinfoError as err:
            raise UpdateFailed(str(err)) from err
