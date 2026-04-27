"""Config flow for Waterinfo Vlaanderen."""

from __future__ import annotations

from typing import Any

from homeassistant import config_entries
from homeassistant.helpers import selector
import voluptuous as vol

from .client import normalize_station_no
from .const import CONF_STATION_NO, DOMAIN, NAME


class WaterinfoConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Waterinfo Vlaanderen."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Create a single integration instance."""
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")

        if user_input is not None:
            station_no = normalize_station_no(user_input[CONF_STATION_NO])
            return self.async_create_entry(
                title=f"{NAME} {station_no}",
                data={CONF_STATION_NO: station_no},
            )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_STATION_NO, default="P11_007"): selector.TextSelector(
                        selector.TextSelectorConfig()
                    )
                }
            ),
        )
