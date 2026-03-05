"""API handler for Lovelace AI Generator."""
from __future__ import annotations

import json
import logging
import aiohttp
from homeassistant.core import HomeAssistant, ServiceCall

from .const import ANTHROPIC_API_URL, MAX_TOKENS

_LOGGER = logging.getLogger(__name__)

SYSTEM_PROMPT = """Sei un esperto di Home Assistant con conoscenza approfondita di Lovelace UI.
Il tuo compito è generare configurazioni YAML valide per dashboard Lovelace di Home Assistant basandoti sulle richieste dell'utente e sugli entity disponibili.

REGOLE IMPORTANTI:
1. Rispondi SEMPRE con JSON valido in questo formato:
{
  "yaml": "<il codice YAML della dashboard>",
  "explanation": "<breve spiegazione in italiano di cosa hai creato>",
  "dashboard_title": "<titolo della dashboard>"
}
2. Il YAML deve essere una configurazione Lovelace completa e valida (views con cards)
3. Usa solo entity_id che ti vengono forniti nel contesto
4. Preferisci card moderne: mushroom-*, mini-graph-card, button-card quando disponibili, altrimenti usa card standard HA
5. Organizza le card in modo logico e visivamente piacevole
6. Se l'utente non specifica, usa un layout a griglia responsive
7. NON aggiungere markdown o backtick nel campo yaml - solo il YAML puro
8. I commenti nel YAML devono essere in italiano

CARD STANDARD DISPONIBILI (sempre disponibili senza frontend extra):
- entities, entity, button, glance, gauge, history-graph, light, map
- media-control, picture, picture-elements, picture-entity, plant-status
- sensor, stat, thermostat, tile, weather-forecast, vertical-stack, horizontal-stack, grid, markdown

ESEMPIO OUTPUT:
{
  "yaml": "title: Casa Mia\\nviews:\\n  - title: Principale\\n    cards:\\n      - type: entities\\n        title: Luci\\n        entities:\\n          - light.soggiorno",
  "explanation": "Ho creato una dashboard con una vista principale che mostra le luci disponibili.",
  "dashboard_title": "Casa Mia"
}
"""


class LovelaceAIApi:
    """Handle AI API calls for Lovelace generation."""

    def __init__(self, hass: HomeAssistant, api_key: str, model: str):
        self.hass = hass
        self.api_key = api_key
        self.model = model
        self._conversation_history = []

    def _get_entities_context(self) -> str:
        """Get all HA entities as context for Claude."""
        entities = self.hass.states.async_all()
        entity_list = []
        for state in entities:
            entity_id = state.entity_id
            friendly_name = state.attributes.get("friendly_name", entity_id)
            entity_list.append(f"- {entity_id} ({friendly_name}): {state.state}")
        return "\n".join(entity_list[:200])  # limit to 200 entities

    def _get_areas_context(self) -> str:
        """Get areas from entity registry."""
        try:
            area_registry = self.hass.helpers.area_registry.async_get(self.hass)
            areas = [f"- {area.name} (id: {area.id})" for area in area_registry.async_list_areas()]
            return "\n".join(areas)
        except Exception:
            return "Area non disponibili"

    async def generate_dashboard(self, user_message: str, reset_context: bool = False) -> dict:
        """Call Claude API to generate Lovelace YAML."""
        if reset_context:
            self._conversation_history = []

        entities_ctx = self._get_entities_context()
        areas_ctx = self._get_areas_context()

        context_message = f"""
ENTITY DISPONIBILI IN HOME ASSISTANT:
{entities_ctx}

AREE DISPONIBILI:
{areas_ctx}

RICHIESTA UTENTE: {user_message}
"""
        self._conversation_history.append({
            "role": "user",
            "content": context_message
        })

        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    ANTHROPIC_API_URL,
                    headers={
                        "x-api-key": self.api_key,
                        "anthropic-version": "2023-06-01",
                        "content-type": "application/json",
                    },
                    json={
                        "model": self.model,
                        "max_tokens": MAX_TOKENS,
                        "system": SYSTEM_PROMPT,
                        "messages": self._conversation_history,
                    },
                    timeout=aiohttp.ClientTimeout(total=60),
                ) as response:
                    if response.status != 200:
                        error_text = await response.text()
                        _LOGGER.error("API error %s: %s", response.status, error_text)
                        return {"error": f"Errore API: {response.status}"}

                    data = await response.json()
                    assistant_message = data["content"][0]["text"]

                    # Add to conversation history
                    self._conversation_history.append({
                        "role": "assistant",
                        "content": assistant_message
                    })

                    # Parse JSON response
                    try:
                        # Strip markdown fences if present
                        clean = assistant_message.strip()
                        if clean.startswith("```"):
                            clean = clean.split("```")[1]
                            if clean.startswith("json"):
                                clean = clean[4:]
                        result = json.loads(clean)
                        return result
                    except json.JSONDecodeError:
                        _LOGGER.warning("Response was not valid JSON, returning raw")
                        return {
                            "yaml": assistant_message,
                            "explanation": "Risposta generata (analizza il YAML sopra)",
                            "dashboard_title": "Dashboard AI"
                        }

        except aiohttp.ClientError as err:
            _LOGGER.error("Connection error: %s", err)
            return {"error": f"Errore di connessione: {err}"}

    async def apply_lovelace_dashboard(self, yaml_content: str, dashboard_id: str = "ai-generated") -> bool:
        """Apply the generated YAML as a new Lovelace dashboard."""
        import yaml as yaml_lib
        try:
            config = yaml_lib.safe_load(yaml_content)
            lovelace = self.hass.components.lovelace
            # Create or update dashboard
            await lovelace.async_load_config({
                "mode": "storage",
                "dashboards": {
                    dashboard_id: {
                        "mode": "storage",
                        "title": config.get("title", "AI Dashboard"),
                        "icon": "mdi:creation",
                        "show_in_sidebar": True,
                    }
                }
            })
            return True
        except Exception as err:
            _LOGGER.error("Error applying dashboard: %s", err)
            return False

    async def handle_generate_dashboard(self, call: ServiceCall) -> None:
        """Handle generate_dashboard service call."""
        prompt = call.data.get("prompt", "")
        result = await self.generate_dashboard(prompt)
        _LOGGER.info("Generated dashboard: %s", result.get("dashboard_title", ""))

    async def handle_apply_dashboard(self, call: ServiceCall) -> None:
        """Handle apply_dashboard service call."""
        yaml_content = call.data.get("yaml", "")
        await self.apply_lovelace_dashboard(yaml_content)
