"""Single-instance configuration and discovery filter options."""
import voluptuous as vol
from homeassistant import config_entries
from . import DOMAIN
from .filters import KEYS, validate_config


def schema(options):
    return vol.Schema({vol.Optional(k, description={"suggested_value": ", ".join(options.get(k, []))}): str for k in sorted(KEYS)})


def parse(data):
    return validate_config({k: [v.strip() for v in data.get(k, "").split(",") if v.strip()] for k in KEYS})


class ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        if user_input is not None:
            return self.async_create_entry(title="Infrastructure NOC", data={})
        return self.async_show_form(step_id="user", data_schema=vol.Schema({}))

    @staticmethod
    def async_get_options_flow(config_entry):
        return OptionsFlow()


class OptionsFlow(config_entries.OptionsFlow):
    async def async_step_init(self, user_input=None):
        errors = {}
        if user_input is not None:
            try:
                return self.async_create_entry(title="", data=parse(user_input))
            except ValueError:
                errors["base"] = "invalid_filters"
        return self.async_show_form(step_id="init", data_schema=schema(self.config_entry.options), errors=errors)
