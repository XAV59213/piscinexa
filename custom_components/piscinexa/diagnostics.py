"""Diagnostics de l'entrée de configuration Piscinexa."""
from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from .const import DOMAIN
from .runtime import get_runtime

TO_REDACT = {
    "api_key",
    "token",
    "password",
    "secret",
    "latitude",
    "longitude",
    "unique_id",
}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    """Retourne le diagnostic d'une piscine, sans donnée sensible."""
    runtime = get_runtime(hass, entry)
    registry = er.async_get(hass)
    entities = [
        {
            "entity_id": item.entity_id,
            "unique_id": item.unique_id,
            "platform": item.domain,
            "disabled": item.disabled,
        }
        for item in er.async_entries_for_config_entry(registry, entry.entry_id)
    ]
    payload = {
        "entry": {
            "title": entry.title,
            "version": entry.version,
            "data": dict(entry.data),
            "options": dict(entry.options),
        },
        "runtime": dict(runtime.data),
        "entities": entities,
        "domain": DOMAIN,
    }
    return async_redact_data(payload, TO_REDACT)
