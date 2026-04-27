# Repository Guidelines

## Project Structure & Module Organization
- `custom_components/waterinfo/`: Home Assistant custom integration backend.
  - `__init__.py`: config entry setup/unload and platform forwarding.
  - `client.py`: Waterinfo Vlaanderen client boundary.
  - `coordinator.py`: polling and normalized update data.
  - `sensor.py`: Home Assistant sensor platform.
  - `const.py`: domain, display name, scan interval, and base URL constants.
  - `manifest.json`, `strings.json`, `config_flow.py`: HA integration metadata/UI.
- `tests/`: pytest tests for the integration baseline and future behavior.
- `config/`: Home Assistant runtime config mounted into the container (`/config`).
- `docker-compose.yml`: local development runtime for Home Assistant.
- `PLANS.md`: architecture and milestone notes.
- `README.md`: run/test/use instructions.

## Build, Test, and Development Commands
- `docker compose up -d`: start Home Assistant for local development.
- `docker compose restart homeassistant`: reload after backend code changes.
- `docker compose logs -f homeassistant`: follow runtime logs and integration errors.
- `python3 -m compileall custom_components/waterinfo`: quick Python syntax sanity check.
- `pytest`: run automated tests.

Required after changes:
- After integration changes, run `python3 -m compileall custom_components/waterinfo`.
- After integration changes that should be validated in Home Assistant, run `docker compose restart homeassistant` and check logs.

Example:
```bash
docker compose up -d
docker compose logs -f homeassistant
```

## Coding Style & Naming Conventions
- Language: Python (Home Assistant async style).
- Indentation: 4 spaces; keep code ASCII unless file already requires Unicode.
- Prefer explicit, small functions and typed signatures.
- Naming:
  - modules/files: `snake_case.py`
  - constants: `UPPER_SNAKE_CASE`
  - functions/variables: `snake_case`
  - classes: `PascalCase`
- Follow Home Assistant patterns (`async_*`, config entries, coordinator, entity platforms).

## Testing Guidelines
- Add tests under `tests/`, mirroring module names where useful.
- Prioritize coverage for client parsing, coordinator refresh/error behavior, config flow, and sensor state mapping.
- Keep fixtures small and based on saved Waterinfo response samples once endpoint behavior is known.
- Validate runtime behavior through container logs and Home Assistant UI after meaningful integration changes.

## Commit & Pull Request Guidelines
- Use clear, imperative commit messages.
- Recommended format: `type(scope): short summary` (for example, `feat(sensor): expose water level measurement`).
- PRs should include:
  - what changed and why
  - how it was tested (commands + manual steps)
  - config/runtime impact
  - screenshots only when UI behavior changes

## Security & Configuration Tips
- Do not commit secrets from `config/secrets.yaml` or `.storage` artifacts.
- Keep custom integration code in `custom_components/` only; avoid editing generated runtime files unless debugging.
