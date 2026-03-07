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


def _json_response(data: dict, status: int = 200) -> web.Response:
    """Return a JSON response with correct headers, no matter what."""
    return web.Response(
        text=json.dumps(data, ensure_ascii=False),
        status=status,
        content_type="application/json",
        charset="utf-8",
    )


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
            body = await request.text()
            _LOGGER.debug("Chat request body: %s", body[:200])

            try:
                data = json.loads(body)
            except json.JSONDecodeError as e:
                _LOGGER.error("Invalid JSON in request: %s", e)
                return _json_response({"error": f"Richiesta non valida: {e}"}, 400)

            message = data.get("message", "").strip()
            reset = data.get("reset_context", False)

            if not message:
                return _json_response({"error": "Messaggio vuoto"}, 400)

            _LOGGER.info("Generating dashboard for: %s", message[:100])
            result = await self.api.generate_dashboard(message, reset_context=reset)
            _LOGGER.debug("Generation result keys: %s", list(result.keys()))

            return _json_response(result)

        except Exception as err:
            _LOGGER.exception("Unexpected error in chat view: %s", err)
            return _json_response({"error": f"Errore interno: {err}"}, 500)


class LovelaceAIEntitiesView(HomeAssistantView):
    """Return all HA entities for the panel."""

    url = "/api/lovelace_ai/entities"
    name = "api:lovelace_ai:entities"
    requires_auth = True

    def __init__(self, hass: HomeAssistant):
        self.hass = hass

    async def get(self, request: web.Request) -> web.Response:
        """Return entities grouped by domain."""
        try:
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
            return _json_response(grouped)
        except Exception as err:
            _LOGGER.exception("Error in entities view: %s", err)
            return _json_response({"error": str(err)}, 500)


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
            body = await request.text()
            try:
                data = json.loads(body)
            except json.JSONDecodeError as e:
                return _json_response({"error": f"Richiesta non valida: {e}"}, 400)

            yaml_content = data.get("yaml", "").strip()
            dashboard_title = data.get("title", "AI Dashboard")

            if not yaml_content:
                return _json_response({"error": "YAML vuoto"}, 400)

            try:
                config = yaml.safe_load(yaml_content)
            except yaml.YAMLError as e:
                return _json_response({"error": f"YAML non valido: {e}"}, 400)

            store = self.hass.helpers.storage.Store(
                version=1,
                key="lovelace.lovelace_ai_dashboard",
            )
            await store.async_save({
                "config": config,
                "title": dashboard_title,
            })

            self.hass.bus.async_fire("lovelace_ai_dashboard_applied", {
                "title": dashboard_title
            })

            return _json_response({"success": True, "title": dashboard_title})

        except Exception as err:
            _LOGGER.exception("Error in apply view: %s", err)
            return _json_response({"error": str(err)}, 500)
