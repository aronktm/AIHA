"""Lovelace AI Generator - Custom Integration for Home Assistant."""
from __future__ import annotations

import logging
from homeassistant.core import HomeAssistant
from homeassistant.config_entries import ConfigEntry
from homeassistant.helpers.typing import ConfigType

from .const import DOMAIN, PANEL_URL, PANEL_TITLE, PANEL_ICON
from .api import LovelaceAIApi

_LOGGER = logging.getLogger(__name__)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Set up the Lovelace AI integration."""
    hass.data.setdefault(DOMAIN, {})
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Lovelace AI from a config entry."""
    api_key = entry.data.get("api_key")
    model = entry.data.get("model", "claude-sonnet-4-20250514")

    api = LovelaceAIApi(hass, api_key, model)
    hass.data[DOMAIN][entry.entry_id] = api

    # Register the frontend panel
    hass.components.frontend.async_register_built_in_panel(
        component_name="custom",
        sidebar_title=PANEL_TITLE,
        sidebar_icon=PANEL_ICON,
        frontend_url_path=PANEL_URL,
        config={
            "_panel_custom": {
                "name": "lovelace-ai-panel",
                "url_path": PANEL_URL,
                "sidebar_title": PANEL_TITLE,
                "sidebar_icon": PANEL_ICON,
                "module_url": f"/local/lovelace-ai-panel/lovelace-ai-panel.js",
                "embed_iframe": False,
                "trust_external_script": True,
                "config": {
                    "entry_id": entry.entry_id,
                },
            }
        },
        require_admin=False,
    )

    # Register services
    hass.services.async_register(
        DOMAIN,
        "generate_dashboard",
        api.handle_generate_dashboard,
    )

    hass.services.async_register(
        DOMAIN,
        "apply_dashboard",
        api.handle_apply_dashboard,
    )

    # Register API endpoint
    hass.http.register_view(LovelaceAIChatView(api))
    hass.http.register_view(LovelaceAIEntitiesView(hass))
    hass.http.register_view(LovelaceAIApplyView(hass, api))

    _LOGGER.info("Lovelace AI Generator setup complete")
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload Lovelace AI config entry."""
    hass.data[DOMAIN].pop(entry.entry_id, None)
    return True


from .views import LovelaceAIChatView, LovelaceAIEntitiesView, LovelaceAIApplyView
