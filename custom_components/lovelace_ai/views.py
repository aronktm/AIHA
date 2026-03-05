"""HTTP Views for Lovelace AI Generator."""
from __future__ import annotations

import json
import logging
import yaml
from aiohttp import web
from homeassistant.components.http import HomeAssistantView
from homeassistant.core import HomeAssistant

from .const import DOMAIN
from .api import LovelaceAIApi

_LOGGER = logging.getLogger(__name__)


class LovelaceAIChatView(HomeAssistantView):
    """Handle chat API requests from the panel."""

    url = "/api/lovelace_ai/chat"
    name = "api:lovelace_ai:chat"
    requires_auth = True

    def __init__(self, api: LovelaceAIApi):
        self.api = api

    async def post(self, request: web.Request) -> web.Response:
        """Handle POST chat request."""
        try:
            data = await request.json()
            message = data.get("message", "")
            reset = data.get("reset_context", False)

            if not message:
                return self.json({"error": "Messaggio vuoto"}, status_code=400)

            result = await self.api.generate_dashboard(message, reset_context=reset)
            return self.json(result)

        except Exception as err:
            _LOGGER.error("Chat view error: %s", err)
            return self.json({"error": str(err)}, status_code=500)


class LovelaceAIEntitiesView(HomeAssistantView):
    """Return all HA entities for the panel."""

    url = "/api/lovelace_ai/entities"
    name = "api:lovelace_ai:entities"
    requires_auth = True

    def __init__(self, hass: HomeAssistant):
        self.hass = hass

    async def get(self, request: web.Request) -> web.Response:
        """Return entities grouped by domain."""
        states = self.hass.states.async_all()
        grouped = {}
        for state in states:
            domain = state.entity_id.split(".")[0]
            grouped.setdefault(domain, []).append({
                "entity_id": state.entity_id,
                "name": state.attributes.get("friendly_name", state.entity_id),
                "state": state.state,
                "domain": domain,
            })
        return self.json(grouped)


class LovelaceAIApplyView(HomeAssistantView):
    """Apply generated YAML as a new Lovelace dashboard."""

    url = "/api/lovelace_ai/apply"
    name = "api:lovelace_ai:apply"
    requires_auth = True

    def __init__(self, hass: HomeAssistant, api: LovelaceAIApi):
        self.hass = hass
        self.api = api

    async def post(self, request: web.Request) -> web.Response:
        """Apply dashboard YAML."""
        try:
            data = await request.json()
            yaml_content = data.get("yaml", "")
            dashboard_title = data.get("title", "AI Dashboard")

            if not yaml_content:
                return self.json({"error": "YAML vuoto"}, status_code=400)

            # Parse the YAML to validate it
            try:
                config = yaml.safe_load(yaml_content)
            except yaml.YAMLError as e:
                return self.json({"error": f"YAML non valido: {e}"}, status_code=400)

            # Store in HA storage for lovelace
            store = self.hass.helpers.storage.Store(
                version=1,
                key=f"lovelace.lovelace_ai_dashboard",
            )
            await store.async_save({
                "config": config,
                "title": dashboard_title,
            })

            # Fire event so frontend knows to reload
            self.hass.bus.async_fire("lovelace_ai_dashboard_applied", {
                "title": dashboard_title
            })

            return self.json({"success": True, "title": dashboard_title})

        except Exception as err:
            _LOGGER.error("Apply view error: %s", err)
            return self.json({"error": str(err)}, status_code=500)
