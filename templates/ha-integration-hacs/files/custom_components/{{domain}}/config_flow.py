"""The config flow: one entry, named by the user."""

from typing import Any

import probatio
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult

from .const import CONF_LABEL, DOMAIN


class IntegrationConfigFlow(ConfigFlow, domain=DOMAIN):
    """Asks for a label; a second entry is refused."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        errors: dict[str, str] = {}
        if user_input is not None:
            label = str(user_input[CONF_LABEL]).strip()
            if label:
                return self.async_create_entry(title=label, data={CONF_LABEL: label})
            errors[CONF_LABEL] = "empty"
        return self.async_show_form(
            step_id="user", data_schema=probatio.Schema({probatio.Required(CONF_LABEL): str}), errors=errors
        )
