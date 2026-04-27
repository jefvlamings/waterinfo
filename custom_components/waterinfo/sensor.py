"""Sensor platform for Waterinfo Vlaanderen."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.components.sensor import SensorEntityDescription, SensorStateClass
from homeassistant.const import UnitOfPrecipitationDepth
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import WaterinfoConfigEntry
from .const import DOMAIN
from .coordinator import WaterinfoDataUpdateCoordinator

PRECIPITATION_DESCRIPTION = SensorEntityDescription(
    key="precipitation_15m",
    translation_key="precipitation_15m",
    native_unit_of_measurement=UnitOfPrecipitationDepth.MILLIMETERS,
    device_class=SensorDeviceClass.PRECIPITATION,
    state_class=SensorStateClass.MEASUREMENT,
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: WaterinfoConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Waterinfo Vlaanderen sensors."""
    async_add_entities([WaterinfoPrecipitationSensor(entry.runtime_data.coordinator)])


class WaterinfoPrecipitationSensor(
    CoordinatorEntity[WaterinfoDataUpdateCoordinator], SensorEntity
):
    """Latest 15 minute precipitation total."""

    entity_description = PRECIPITATION_DESCRIPTION

    def __init__(self, coordinator: WaterinfoDataUpdateCoordinator) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self._attr_has_entity_name = True

    @property
    def unique_id(self) -> str:
        """Return the entity unique id."""
        return f"{self.coordinator.data.station.station_no}_precipitation_15m"

    @property
    def native_value(self) -> float:
        """Return the latest precipitation value."""
        return self.coordinator.data.value

    @property
    def device_info(self) -> DeviceInfo:
        """Return station device metadata."""
        station = self.coordinator.data.station
        return DeviceInfo(
            identifiers={(DOMAIN, station.station_no)},
            name=station.name,
            manufacturer="Waterinfo Vlaanderen",
            configuration_url=f"https://waterinfo.vlaanderen.be/station/01{station.station_no}",
        )

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return measurement metadata."""
        measurement = self.coordinator.data
        station = measurement.station
        attributes: dict[str, Any] = {
            "station_no": station.station_no,
            "station_id": station.station_id,
            "timeseries_id": measurement.timeseries.ts_id,
            "timeseries_name": measurement.timeseries.ts_name,
            "timeseries_shortname": measurement.timeseries.ts_shortname,
            "parameter": measurement.timeseries.stationparameter_name,
            "last_measurement": measurement.timestamp.isoformat(),
        }
        if station.latitude is not None:
            attributes["latitude"] = station.latitude
        if station.longitude is not None:
            attributes["longitude"] = station.longitude
        return attributes
