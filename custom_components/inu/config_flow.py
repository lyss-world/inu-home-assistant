"""UI-only setup and reauthentication."""
import re
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers import selector
from .api import InuClient, InvalidAuth, CannotConnect
from .const import DEFAULT_WAKE_BROADCAST, DOMAIN, KEY, WAKE_BROADCAST, WAKE_MAC
from .wake import normalize_broadcast, normalize_mac

SCHEMA = vol.Schema({vol.Required(KEY): selector.TextSelector(
    selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD))})


WAKE_SCHEMA = vol.Schema({
    vol.Required("name", default="PC"): selector.TextSelector(),
    vol.Required(WAKE_MAC): selector.TextSelector(),
})


class InuConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    @classmethod
    @callback
    def async_supports_options_flow(cls, config_entry):
        return WAKE_MAC in config_entry.data

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return WakeOptionsFlow()

    async def _validate(self, data):
        key = data[KEY].strip()
        if not re.fullmatch(r"inu_ha_[a-zA-Z0-9_-]{1,64}\.[a-zA-Z0-9_-]{43}", key):
            raise InvalidAuth
        info = await InuClient(async_get_clientsession(self.hass), key).info()
        return key, info

    async def async_step_user(self, user_input=None):
        return self.async_show_menu(step_id="user", menu_options=["wake_pc", "account"])

    async def async_step_wake_pc(self, user_input=None):
        errors = {}
        if user_input is not None:
            name = user_input["name"].strip()
            if not name or len(name) > 48:
                errors["name"] = "invalid_pc_name"
            try:
                mac = normalize_mac(user_input[WAKE_MAC])
            except ValueError:
                errors[WAKE_MAC] = "invalid_mac"
            if not errors:
                await self.async_set_unique_id("wake_" + mac.replace(":", ""))
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title=name, data={WAKE_MAC: mac})
        schema = self.add_suggested_values_to_schema(WAKE_SCHEMA, user_input)
        return self.async_show_form(step_id="wake_pc", data_schema=schema, errors=errors)

    async def async_step_account(self, user_input=None):
        errors = {}
        if user_input is not None:
            try:
                key, info = await self._validate(user_input)
                await self.async_set_unique_id(info["connection_id"])
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title="Inu", data={KEY: key})
            except InvalidAuth:
                errors["base"] = "invalid_auth"
            except CannotConnect:
                errors["base"] = "cannot_connect"
        return self.async_show_form(step_id="account", data_schema=SCHEMA, errors=errors)

    async def async_step_reauth(self, entry_data):
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input=None):
        errors = {}
        if user_input is not None:
            try:
                key, info = await self._validate(user_input)
                entry = self._get_reauth_entry()
                if info["connection_id"] != entry.unique_id:
                    errors["base"] = "wrong_account"
                else:
                    return self.async_update_reload_and_abort(entry, data_updates={KEY: key})
            except InvalidAuth:
                errors["base"] = "invalid_auth"
            except CannotConnect:
                errors["base"] = "cannot_connect"
        return self.async_show_form(step_id="reauth_confirm", data_schema=SCHEMA, errors=errors)


class WakeOptionsFlow(config_entries.OptionsFlow):
    async def async_step_init(self, user_input=None):
        errors = {}
        if user_input is not None:
            try:
                broadcast = normalize_broadcast(user_input.get(WAKE_BROADCAST, ""))
            except ValueError:
                errors[WAKE_BROADCAST] = "invalid_broadcast"
            else:
                return self.async_create_entry(title="", data={WAKE_BROADCAST: broadcast})

        current = user_input if user_input is not None else self.config_entry.options
        schema = vol.Schema({
            vol.Optional(WAKE_BROADCAST, default=DEFAULT_WAKE_BROADCAST): selector.TextSelector(),
        })
        return self.async_show_form(
            step_id="init", data_schema=self.add_suggested_values_to_schema(schema, current), errors=errors,
        )
