"""API WebSocket Piscinexa : liste des piscines et de leurs entités.

Le panneau et la carte découvrent les entity_id via le registre d'entités
(unique_id), sans identifiant personnel codé en dur.
"""
from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er

from .const import DOMAIN

# Clé logique -> (domaine d'entité, suffixe unique_id après entry_id)
ENTITY_KEYS: dict[str, tuple[str, str]] = {
    "volume": ("sensor", "_volume_eau"),
    "filtration_recommended": ("sensor", "_temps_filtration_recommande"),
    "filtration_done": ("sensor", "_temps_filtration_effectue"),
    "temperature": ("sensor", "_temperature"),
    "ph": ("sensor", "_ph"),
    "ph_plus": ("sensor", "_ph_plus_ajouter"),
    "ph_minus": ("sensor", "_ph_minus_ajouter"),
    "ph_target": ("sensor", "_ph_target"),
    "chlorine": ("sensor", "_chlore"),
    "chlorine_target": ("sensor", "_chlore_target"),
    "chlorine_add": ("sensor", "_chlore_a_ajouter"),
    "chlorine_difference": ("sensor", "_chlore_difference"),
    "power": ("sensor", "_conso_puissance"),
    "pool_state": ("sensor", "_pool_state"),
    "ph_difference": ("sensor", "_ph_difference"),
    "ph_treatment": ("sensor", "_ph_treatment"),
    "chlorine_treatment": ("sensor", "_chlore_treatment"),
    "chlorine_state": ("sensor", "_etat_chlore"),
    "ph_state": ("sensor", "_etat_ph"),
    "temperature_state": ("sensor", "_etat_temperature"),
    "pool_type": ("sensor", "_pool_type"),
    "button_test": ("button", "_test"),
    "button_reset": ("button", "_reset"),
    "number_ph_target": ("number", "_number_ph_target"),
    "number_chlore_target": ("number", "_number_chlore_target"),
    "number_ph_current": ("number", "_number_ph_current"),
    "number_chlore_current": ("number", "_number_chlore_current"),
    "number_temperature": ("number", "_number_temperature"),
    "ph_problem": ("binary_sensor", "_ph_problem"),
    "chlore_problem": ("binary_sensor", "_chlore_problem"),
    "filtration_problem": ("binary_sensor", "_filtration_problem"),
    "energy": ("sensor", "_energie"),
}


def _entities_for_entry(hass: HomeAssistant, entry_id: str) -> dict[str, str]:
    """Résout les entity_id d'une piscine à partir des unique_id du registre."""
    registry = er.async_get(hass)
    entities: dict[str, str] = {}
    for key, (platform, suffix) in ENTITY_KEYS.items():
        entity_id = registry.async_get_entity_id(platform, DOMAIN, f"{entry_id}{suffix}")
        if entity_id:
            entities[key] = entity_id
    return entities


@callback
def async_pools_payload(hass: HomeAssistant) -> list[dict[str, Any]]:
    """Piscines chargées, avec nom de configuration et entity_id découverts."""
    pools: list[dict[str, Any]] = []
    for entry in hass.config_entries.async_entries(DOMAIN):
        if entry.state is not ConfigEntryState.LOADED:
            continue
        name = str(entry.data.get("name") or entry.title or entry.entry_id)
        pools.append(
            {
                "entry_id": entry.entry_id,
                "name": name,
                "title": entry.title,
                "entities": _entities_for_entry(hass, entry.entry_id),
            }
        )
    pools.sort(key=lambda item: str(item["name"]).casefold())
    return pools


@websocket_api.websocket_command({vol.Required("type"): "piscinexa/pools"})
@callback
def websocket_pools(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict[str, Any],
) -> None:
    """Renvoie les piscines Piscinexa et leurs entités."""
    connection.send_result(msg["id"], {"pools": async_pools_payload(hass)})


@callback
def async_register_websocket_api(hass: HomeAssistant) -> None:
    """Enregistre la commande une seule fois."""
    if hass.data.setdefault(DOMAIN, {}).get("_websocket_registered"):
        return
    websocket_api.async_register_command(hass, websocket_pools)
    hass.data[DOMAIN]["_websocket_registered"] = True
