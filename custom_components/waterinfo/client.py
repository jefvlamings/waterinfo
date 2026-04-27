"""Client boundary for Waterinfo Vlaanderen."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any

from aiohttp import ClientError, ClientResponseError, ClientSession
from homeassistant.util import dt as dt_util

from .const import WATERINFO_BASE_URL, WATERINFO_KIWIS_PATH

_PRECIPITATION_PARAMETER = "N"
_PRECIPITATION_SHORTNAME = "15m.Total"
_REQUEST_TIMEOUT = 20


@dataclass(frozen=True, slots=True)
class WaterinfoStation:
    """A measuring station exposed by Waterinfo Vlaanderen."""

    station_id: str
    station_no: str
    name: str
    latitude: float | None
    longitude: float | None


@dataclass(frozen=True, slots=True)
class WaterinfoTimeseries:
    """A Waterinfo time series exposed by KiWIS."""

    ts_id: str
    ts_name: str
    ts_shortname: str
    stationparameter_name: str
    unit_symbol: str | None = None


@dataclass(frozen=True, slots=True)
class WaterinfoMeasurement:
    """Latest measurement for a station time series."""

    station: WaterinfoStation
    timeseries: WaterinfoTimeseries
    timestamp: datetime
    value: float


class WaterinfoError(Exception):
    """Base error for Waterinfo client failures."""


class WaterinfoClient:
    """Fetch and normalize data from Waterinfo Vlaanderen."""

    def __init__(self, session: ClientSession) -> None:
        """Initialize the client."""
        self._session = session
        self._timeseries_cache: dict[str, WaterinfoTimeseries] = {}

    async def async_get_latest_precipitation(
        self, station_no: str
    ) -> WaterinfoMeasurement:
        """Fetch the latest 15 minute precipitation total for a station."""
        station_no = normalize_station_no(station_no)
        timeseries = await self._async_get_precipitation_timeseries(station_no)
        payload = await self._async_request(
            {
                "request": "getTimeseriesValues",
                "format": "json",
                "ts_id": timeseries.ts_id,
                "period": "P1D",
                "to": str(_epoch_milliseconds(dt_util.utcnow())),
                "metadata": "true",
            }
        )
        values = _expect_list(payload, "timeseries values")
        if not values:
            raise WaterinfoError(f"No values returned for station {station_no}")

        item = values[0]
        if not isinstance(item, dict):
            raise WaterinfoError("Unexpected timeseries values response")

        station = _station_from_values_item(item, station_no)
        timeseries = WaterinfoTimeseries(
            ts_id=str(item.get("ts_id") or timeseries.ts_id),
            ts_name=str(item.get("ts_name") or timeseries.ts_name),
            ts_shortname=timeseries.ts_shortname,
            stationparameter_name=str(
                item.get("parametertype_name") or timeseries.stationparameter_name
            ),
            unit_symbol=str(item["ts_unitsymbol"]) if item.get("ts_unitsymbol") else None,
        )
        rows = _expect_list(item.get("data"), "timeseries data")
        latest = _latest_numeric_row(rows)
        if latest is None:
            raise WaterinfoError(f"No numeric precipitation values for station {station_no}")

        timestamp, value = latest
        return WaterinfoMeasurement(
            station=station,
            timeseries=timeseries,
            timestamp=timestamp,
            value=value,
        )

    async def _async_get_precipitation_timeseries(
        self, station_no: str
    ) -> WaterinfoTimeseries:
        """Return the preferred precipitation time series for a station."""
        if station_no in self._timeseries_cache:
            return self._timeseries_cache[station_no]

        payload = await self._async_request(
            {
                "request": "getTimeseriesList",
                "format": "json",
                "station_no": station_no,
                "returnfields": (
                    "ts_id,ts_name,ts_shortname,stationparameter_name,"
                    "parametertype_name,station_name,station_latitude,"
                    "station_longitude,ts_density,station_no"
                ),
            }
        )
        rows = _header_rows_to_dicts(_expect_list(payload, "timeseries list"))
        for row in rows:
            if (
                row.get("stationparameter_name") == _PRECIPITATION_PARAMETER
                and row.get("ts_shortname") == _PRECIPITATION_SHORTNAME
            ):
                timeseries = WaterinfoTimeseries(
                    ts_id=str(row["ts_id"]),
                    ts_name=str(row.get("ts_name") or "Precipitation"),
                    ts_shortname=str(row["ts_shortname"]),
                    stationparameter_name=str(row["stationparameter_name"]),
                )
                self._timeseries_cache[station_no] = timeseries
                return timeseries

        raise WaterinfoError(
            f"No {_PRECIPITATION_SHORTNAME} precipitation series found for {station_no}"
        )

    async def _async_request(self, params: dict[str, str]) -> Any:
        """Call the KiWIS query endpoint."""
        query = {
            "service": "kisters",
            "type": "queryServices",
            "datasource": "1",
            "userId": "PortalPublic",
            **params,
        }
        url = f"{WATERINFO_BASE_URL}{WATERINFO_KIWIS_PATH}"
        try:
            async with self._session.get(
                url,
                params=query,
                timeout=_REQUEST_TIMEOUT,
            ) as response:
                response.raise_for_status()
                return await response.json(content_type=None)
        except ClientResponseError as err:
            raise WaterinfoError(f"Waterinfo returned HTTP {err.status}") from err
        except ClientError as err:
            raise WaterinfoError(f"Unable to connect to Waterinfo: {err}") from err


def normalize_station_no(value: str) -> str:
    """Normalize station numbers from page paths or API identifiers."""
    station_no = str(value or "").strip().upper()
    if station_no.startswith("01") and "_" in station_no[2:]:
        return station_no[2:]
    return station_no


def _epoch_milliseconds(value: datetime) -> int:
    """Convert a datetime to epoch milliseconds."""
    return int(value.timestamp() * 1000)


def _expect_list(value: Any, label: str) -> list[Any]:
    if not isinstance(value, list):
        raise WaterinfoError(f"Unexpected {label} response")
    return value


def _header_rows_to_dicts(rows: list[Any]) -> list[dict[str, Any]]:
    """Convert KiWIS header-row JSON responses to dictionaries."""
    if len(rows) < 2:
        return []
    header = rows[0]
    if not isinstance(header, list):
        raise WaterinfoError("Unexpected KiWIS header row")

    result: list[dict[str, Any]] = []
    for raw_row in rows[1:]:
        if not isinstance(raw_row, list):
            continue
        result.append(dict(zip((str(column) for column in header), raw_row, strict=False)))
    return result


def _station_from_values_item(
    item: dict[str, Any], fallback_station_no: str
) -> WaterinfoStation:
    """Build station metadata from a values response item."""
    return WaterinfoStation(
        station_id=str(item.get("station_id") or fallback_station_no),
        station_no=str(item.get("station_no") or fallback_station_no),
        name=str(item.get("station_name") or fallback_station_no),
        latitude=_optional_float(item.get("station_latitude")),
        longitude=_optional_float(item.get("station_longitude")),
    )


def _optional_float(value: Any) -> float | None:
    if value in (None, ""):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _latest_numeric_row(rows: list[Any]) -> tuple[datetime, float] | None:
    """Return the newest row with a parseable numeric value."""
    for row in reversed(rows):
        if not isinstance(row, list) or len(row) < 2:
            continue
        timestamp_raw, value_raw = row[0], row[1]
        try:
            timestamp = dt_util.parse_datetime(str(timestamp_raw))
            value = float(value_raw)
        except (TypeError, ValueError):
            continue
        if timestamp is None:
            continue
        return timestamp, value
    return None
