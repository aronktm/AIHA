"""Config flow for Lovelace AI Generator."""
from __future__ import annotations

import voluptuous as vol
import aiohttp
from homeassistant import config_entries
from homeassistant.core import callback

from .const import DOMAIN, CONF_API_KEY, CONF_MODEL, DEFAULT_MODEL, ANTHROPIC_API_URL


class LovelaceAIConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle config flow for Lovelace AI."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}

        if user_input is not None:
            valid = await self._test_api_key(user_input[CONF_API_KEY])
            if valid:
                return self.async_create_entry(
                    title="Lovelace AI Generator",
                    data=user_input,
                )
            errors["base"] = "invalid_api_key"

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({
                vol.Required(CONF_API_KEY): str,
                vol.Optional(CONF_MODEL, default=DEFAULT_MODEL): vol.In([
                    "claude-sonnet-4-20250514",
                    "claude-haiku-4-5-20251001",
                ]),
            }),
            errors=errors,
        )

    async def _test_api_key(self, api_key: str) -> bool:
        """Test the Anthropic API key with a minimal request."""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    ANTHROPIC_API_URL,
                    headers={
                        "x-api-key": api_key,
                        "anthropic-version": "2023-06-01",
                        "content-type": "application/json",
                    },
                    json={
                        "model": DEFAULT_MODEL,
                        "max_tokens": 5,
                        "messages": [{"role": "user", "content": "hi"}],
                    },
                    timeout=aiohttp.ClientTimeout(total=15),
                ) as resp:
                    # 200 = valid, 400 = valid key but bad request, 401 = invalid key
                    return resp.status in (200, 400)
        except Exception as err:
            return False

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return LovelaceAIOptionsFlow(config_entry)


class LovelaceAIOptionsFlow(config_entries.OptionsFlow):
    def __init__(self, config_entry):
        self.config_entry = config_entry

    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema({
                vol.Optional(
                    CONF_MODEL,
                    default=self.config_entry.data.get(CONF_MODEL, DEFAULT_MODEL),
                ): vol.In([
                    "claude-sonnet-4-20250514",
                    "claude-haiku-4-5-20251001",
                ]),
            }),
        )
