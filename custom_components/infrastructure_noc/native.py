"""Read-only administrator WebSocket adapter."""
import voluptuous as vol
from homeassistant.components import websocket_api
from homeassistant.helpers import area_registry, device_registry, entity_registry
from . import DOMAIN
from .engine import discover, dashboard
from .filters import filter_items, validate_config
from .registry_compat import iter_device_entries


def build(hass, options):
    entities = [dict(entity_id=e.entity_id, device_id=e.device_id, area_id=e.area_id,
                     platform=e.platform, name=e.name, original_name=e.original_name,
                     unique_id=e.unique_id,
                     disabled_by=e.disabled_by, hidden_by=e.hidden_by)
                for e in entity_registry.async_get(hass).entities.values()]
    devices = [dict(id=d.id, name=d.name, name_by_user=d.name_by_user,
                    manufacturer=d.manufacturer, model=d.model, area_id=d.area_id)
               for d in iter_device_entries(
                   device_registry.async_get(hass).devices
               )]
    areas = [dict(area_id=a.id, name=a.name) for a in area_registry.async_get(hass).areas.values()]
    states = [dict(entity_id=s.entity_id, attributes=dict(s.attributes)) for s in hass.states.async_all()]
    items = filter_items(discover(states, entities, devices, areas), validate_config(dict(options)))
    result = dashboard(items)
    # Native strategy uses view tabs; no hardcoded navigation paths or stored dashboard writes.
    overview = result["views"][0]
    overview["cards"][0] = {
        "type": "markdown",
        "content": (
            f"# Infrastructure NOC\n"
            f"{len(items)} discovered entities. "
            "Use the view tabs for details. "
            "Discovery refreshes when the dashboard regenerates."
        ),
    }

    overview["cards"] = [
        card for card in overview["cards"]
        if card.get("tap_action", {}).get("action") != "navigate"
    ]
    return result


@websocket_api.websocket_command({vol.Required("type"): "infrastructure_noc/dashboard"})
@websocket_api.require_admin
@websocket_api.async_response
async def websocket_dashboard(hass, connection, msg):
    entries = hass.data.get(DOMAIN, {})
    if not entries:
        connection.send_error(msg["id"], "not_loaded", "Set up Infrastructure NOC first.")
        return
    entry = next(iter(entries.values()))
    try:
        result = build(hass, entry.options)
    except (ValueError, TypeError, KeyError):
        connection.send_error(msg["id"], "invalid_configuration", "Check Infrastructure NOC options.")
        return
    connection.send_result(msg["id"], result)


def async_register_commands(hass):
    websocket_api.async_register_command(hass, websocket_dashboard)
