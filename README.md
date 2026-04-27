# Waterinfo Vlaanderen

Home Assistant custom integration for exposing data from
[waterinfo.vlaanderen.be](https://waterinfo.vlaanderen.be/) as devices and
entities.

This repository is currently a first functional slice. The integration can be
added through the Home Assistant config flow by entering a Waterinfo station
number, such as `P11_007` or the page identifier `01P11_007`.

The first entity exposes the latest 15 minute precipitation total for stations
that provide `stationparameter_name=N` and `ts_shortname=15m.Total`.

## Development

Start Home Assistant locally:

```bash
docker compose up -d
```

The local development instance is exposed at `http://localhost:8124`.

Restart after integration changes:

```bash
docker compose restart homeassistant
```

Follow logs:

```bash
docker compose logs -f homeassistant
```

Run a quick syntax check:

```bash
python3 -m compileall custom_components/waterinfo
```

## Planned Shape

- `client.py`: Waterinfo Vlaanderen KiWIS HTTP client.
- `coordinator.py`: polling and normalized update data.
- `sensor.py`: precipitation sensor entity, with more measurement types planned.
- One Home Assistant device per measuring station.
