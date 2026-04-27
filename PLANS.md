# Waterinfo Vlaanderen Plan

## Goal

Build a HACS-compatible Home Assistant integration that collects public data from
Waterinfo Vlaanderen and exposes measuring stations as devices with sensor
entities.

## Current Baseline

- Integration domain: `waterinfo`
- Display name: `Waterinfo Vlaanderen`
- Config flow: single-instance setup with manual station number input
- Polling model: cloud polling through a Home Assistant data update coordinator
- Current entity platform: `sensor`
- First entity: latest 15 minute precipitation total from `stationparameter_name=N` and `ts_shortname=15m.Total`

## Next Milestones

1. Add validation in the config flow so invalid station numbers fail before entry creation.
2. Add a station search or discovery flow instead of requiring manual station numbers.
3. Expand to water level, flow, and other measurements after testing more station pages.
4. Add options for choosing which measurements to expose per station.
5. Add tests for coordinator refresh behavior, config flow, and sensor state mapping.
6. Package the first HACS release once the entity model is stable.
