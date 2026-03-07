"""API handler for Lovelace AI Generator."""
from __future__ import annotations

import json
import re
import logging
import aiohttp
from homeassistant.core import HomeAssistant, ServiceCall

from .const import ANTHROPIC_API_URL, MAX_TOKENS

_LOGGER = logging.getLogger(__name__)

SYSTEM_PROMPT = """Sei un esperto UI/UX di Home Assistant. Crei dashboard Lovelace BELLISSIME e moderne.

REGOLA FONDAMENTALE: Rispondi SOLO con JSON puro, niente testo prima/dopo, niente backtick, niente markdown.
Formato: {"yaml": "...", "explanation": "...", "dashboard_title": "..."}
Nel campo yaml i newline DEVONO essere \n (escaped). Usa SOLO entity_id presenti nel contesto fornito.

PRIORITA CARD (usa sempre le migliori disponibili):

1. MUSHROOM CARDS (moderne, consigliate - prefisso custom:mushroom-):
   mushroom-title-card: titolo sezione con icona
   mushroom-chips-card: chip stato rapido
   mushroom-light-card: controllo luci con colore
   mushroom-entity-card: entity generica con icona colorata
   mushroom-climate-card: termostato moderno
   mushroom-media-player-card: media player
   mushroom-template-card: card custom

2. TILE CARD (nativa HA moderna):
   type: tile, entity: xxx, color: blue/red/green/yellow/orange/purple/pink/cyan

3. MINI-GRAPH-CARD (grafici sparkline):
   type: custom:mini-graph-card
   entities: [{entity: sensor.xxx}]
   hours_to_show: 24
   line_color: "#ff6b6b"
   fill: true

4. BUTTON-CARD:
   type: custom:button-card
   entity: light.xxx
   icon: mdi:lightbulb
   tap_action: {action: toggle}

5. CARD NATIVE: gauge, history-graph, weather-forecast, statistic

LAYOUT - USA SEMPRE grid per organizzare:
  type: grid
  columns: 3
  square: false
  cards: [...]

STRUTTURA IDEALE per ogni vista:
  - mushroom-title-card come header
  - mushroom-chips-card per stato rapido
  - grid 2-3 colonne con tile/mushroom card
  - mini-graph-card per grafici in fondo

STILE:
  - Dai colori alle tile (color: blue/red/green/orange/purple)
  - Usa icone MDI appropriate
  - Raggruppa per stanza/area
  - show_header_toggle: false sulle entities card
  - layout_type: masonry nelle view"""


class LovelaceAIApi:
    """Handle AI API calls for Lovelace generation."""

    def __init__(self, hass: HomeAssistant, api_key: str, model: str):
        self.hass = hass
        self.api_key = api_key
        self.model = model
        self._conversation_history = []

    def _get_entities_context(self) -> str:
        entities = self.hass.states.async_all()
        lines = []
        for state in entities:
            name = state.attributes.get("friendly_name", state.entity_id)
            lines.append(f"- {state.entity_id} ({name}): {state.state}")
        return "\n".join(lines[:200])

    def _get_areas_context(self) -> str:
        try:
            area_registry = self.hass.helpers.area_registry.async_get(self.hass)
            return "\n".join(f"- {a.name}" for a in area_registry.async_list_areas())
        except Exception:
            return "Nessuna area configurata"

    def _extract_json(self, text: str) -> dict:
        """Robustly extract JSON from model output regardless of formatting."""
        text = text.strip()

        # 1. Direct parse
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass

        # 2. Strip ```json ... ``` or ``` ... ```
        fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
        if fence:
            try:
                return json.loads(fence.group(1).strip())
            except json.JSONDecodeError:
                pass

        # 3. Find outermost { ... } block
        start = text.find("{")
        if start != -1:
            # Find matching closing brace
            depth = 0
            for i, ch in enumerate(text[start:], start):
                if ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    if depth == 0:
                        try:
                            return json.loads(text[start:i+1])
                        except json.JSONDecodeError:
                            break

        # 4. Fallback: return raw as yaml field
        _LOGGER.warning("Could not parse JSON from response, using raw text")
        return {
            "yaml": text,
            "explanation": "Risposta grezza. Modifica il YAML nell'editor se necessario.",
            "dashboard_title": "Dashboard AI"
        }

    async def generate_dashboard(self, user_message: str, reset_context: bool = False) -> dict:
        """Call Claude API to generate Lovelace YAML."""
        if reset_context:
            self._conversation_history = []

        context_message = (
            f"ENTITY DISPONIBILI:\n{self._get_entities_context()}\n\n"
            f"AREE:\n{self._get_areas_context()}\n\n"
            f"RICHIESTA: {user_message}"
        )

        self._conversation_history.append({"role": "user", "content": context_message})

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
                        # Parse error message from Anthropic for user-friendly display
                        try:
                            import json as _json
                            err_data = _json.loads(error_text)
                            err_msg = err_data.get("error", {}).get("message", "")
                            if "credit" in err_msg.lower() or "balance" in err_msg.lower():
                                return {"error": "⚠️ Crediti Anthropic esauriti. Ricarica il tuo account su console.anthropic.com/settings/billing"}
                            elif err_msg:
                                return {"error": f"Errore Anthropic: {err_msg}"}
                        except Exception:
                            pass
                        return {"error": f"Errore API ({response.status}): verifica l'API key Anthropic"}

                    data = await response.json()
                    assistant_message = data["content"][0]["text"]
                    _LOGGER.debug("Raw response (first 300 chars): %s", assistant_message[:300])

                    self._conversation_history.append({
                        "role": "assistant",
                        "content": assistant_message
                    })

                    return self._extract_json(assistant_message)

        except aiohttp.ClientError as err:
            _LOGGER.error("Network error: %s", err)
            return {"error": f"Errore di rete: {err}"}
        except Exception as err:
            _LOGGER.error("Unexpected error: %s", err)
            return {"error": f"Errore: {err}"}

    async def handle_generate_dashboard(self, call: ServiceCall) -> None:
        prompt = call.data.get("prompt", "")
        await self.generate_dashboard(prompt)

    async def handle_apply_dashboard(self, call: ServiceCall) -> None:
        yaml_content = call.data.get("yaml", "")
        import yaml as yaml_lib
        try:
            yaml_lib.safe_load(yaml_content)
        except Exception as err:
            _LOGGER.error("Invalid YAML: %s", err)
