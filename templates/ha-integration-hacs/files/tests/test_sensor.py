"""The entry sets up its sensor and unloads it again."""

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant.common import MockConfigEntry

from custom_components.{{domain}}.const import CONF_LABEL, DOMAIN


async def test_entry_sets_up_the_sensor(hass: HomeAssistant) -> None:
    entry = MockConfigEntry(domain=DOMAIN, unique_id=DOMAIN, data={CONF_LABEL: "Hall"}, title="Hall")
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    entity_id = er.async_get(hass).async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_status")
    assert entity_id == "sensor.hall_status"
    state = hass.states.get(entity_id)
    assert state is not None
    assert state.state == "ready"
    assert state.name == "Hall Status"
    assert state.attributes["label"] == "Hall"

    assert await hass.config_entries.async_unload(entry.entry_id)
    assert entry.state is ConfigEntryState.NOT_LOADED
