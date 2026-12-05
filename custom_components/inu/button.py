"""Wake a PC from Home Assistant, independent of the Inu account and PC agent."""
from homeassistant.components.button import ButtonEntity
from homeassistant.exceptions import HomeAssistantError

from .const import DEFAULT_WAKE_BROADCAST, DOMAIN, WAKE_BROADCAST, WAKE_MAC
from .wake import send_wake_packet


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([WakePcButton(entry)])


class WakePcButton(ButtonEntity):
    _attr_has_entity_name = True
    _attr_translation_key = "turn_on_pc"
    _attr_icon = "mdi:power"

    def __init__(self, entry):
        self._entry = entry
        self._attr_unique_id = entry.unique_id + "_turn_on_pc"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.unique_id)},
            "name": entry.title,
            "manufacturer": "Inu",
            "model": "Wake-on-LAN",
        }

    async def async_press(self):
        try:
            broadcast = self._entry.options.get(WAKE_BROADCAST, DEFAULT_WAKE_BROADCAST)
            await self.hass.async_add_executor_job(send_wake_packet, self._entry.data[WAKE_MAC], broadcast)
        except (OSError, ValueError) as error:
            raise HomeAssistantError(
                translation_domain=DOMAIN, translation_key="wake_send_failed"
            ) from error
