"""A sensor that says the integration is set up: the place for the integration's real readings."""

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import CONF_LABEL, DOMAIN


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    async_add_entities([StatusSensor(entry)])


class StatusSensor(SensorEntity):
    """The entry's status; its state is "ready" once the entry is set up. It belongs to a device named after the entry,
    so it is shown as "<label> Status" and its entity id is sensor.<label>_status."""

    _attr_has_entity_name = True
    _attr_translation_key = "status"
    _attr_native_value = "ready"

    def __init__(self, entry: ConfigEntry) -> None:
        self._attr_unique_id = f"{entry.entry_id}_status"
        self._attr_extra_state_attributes = {"label": entry.data[CONF_LABEL]}
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, entry.entry_id)}, name=entry.title)
