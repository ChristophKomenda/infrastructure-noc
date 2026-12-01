"""Infrastructure NOC native integration."""

DOMAIN = "infrastructure_noc"

async def async_setup(hass, config):
    from pathlib import Path
    from homeassistant.components.http import StaticPathConfig
    from .native import async_register_commands

    await hass.http.async_register_static_paths([
        StaticPathConfig("/infrastructure_noc/strategy.js", str(Path(__file__).with_name("strategy.js")), False)
    ])
    async_register_commands(hass)
    return True

async def async_setup_entry(hass, entry):
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = entry
    return True

async def async_unload_entry(hass, entry):
    hass.data.get(DOMAIN, {}).pop(entry.entry_id, None)
    return True
