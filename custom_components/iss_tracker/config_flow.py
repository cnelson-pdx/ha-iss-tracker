"""Config flow for ISS Tracker."""
from __future__ import annotations

from homeassistant import config_entries
from homeassistant.data_entry_flow import FlowResult

DOMAIN = "iss_tracker"


class ISSTrackerConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Config flow for ISS Tracker."""

    VERSION = 1

    async def async_step_user(self, user_input=None) -> FlowResult:
        """Handle user setup."""
        if user_input is not None:
            # Only allow one instance
            await self.async_set_unique_id(DOMAIN)
            self._abort_if_unique_id_configured()
            return self.async_create_entry(title="ISS Tracker", data={})

        return self.async_show_form(step_id="user")
