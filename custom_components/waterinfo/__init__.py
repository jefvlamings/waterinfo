"""Waterinfo Vlaanderen integration."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .client import WaterinfoClient
from .const import CONF_STATION_NO, DOMAIN
from .coordinator import WaterinfoDataUpdateCoordinator

PLATFORMS: tuple[Platform, ...] = (Platform.SENSOR,)


@dataclass(slots=True)
class WaterinfoData:
    """Runtime data stored on the config entry."""

    client: WaterinfoClient
    coordinator: WaterinfoDataUpdateCoordinator


WaterinfoConfigEntry = ConfigEntry[WaterinfoData]


async def async_setup_entry(hass: HomeAssistant, entry: WaterinfoConfigEntry) -> bool:
    """Set up Waterinfo Vlaanderen from a config entry."""
    client = WaterinfoClient(async_get_clientsession(hass))
    coordinator = WaterinfoDataUpdateCoordinator(
        hass,
        client,
        str(entry.data[CONF_STATION_NO]),
    )
    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = WaterinfoData(client=client, coordinator=coordinator)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: WaterinfoConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
