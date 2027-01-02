"""Entité de base Piscinexa : DeviceInfo partagé et suivi d'état."""
from __future__ import annotations

import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import Entity
from homeassistant.helpers.event import async_track_state_change_event

from .const import DOMAIN, VERSION
from .runtime import PiscinexaRuntime, get_runtime

_LOGGER = logging.getLogger(__name__)


def get_translation(
    hass: HomeAssistant,
    key: str,
    placeholders: dict | None = None,
    default: str | None = None,
) -> str:
    """Récupère une traduction depuis le cache avec des placeholders."""
    try:
        translated = hass.data[DOMAIN]["translations"].get(key, default or key)
        if placeholders:
            return translated.format(**placeholders)
        return translated
    except Exception as err:  # noqa: BLE001
        _LOGGER.warning("Erreur lors de la récupération de la traduction pour la clé %s: %s", key, err)
        return default or key


def piscinexa_device_info(name: str) -> DeviceInfo:
    """DeviceInfo commun à toutes les entités d'une piscine."""
    return DeviceInfo(
        identifiers={(DOMAIN, f"piscinexa_{name}")},
        name=name.capitalize(),
        manufacturer="Piscinexa",
        model="Piscine",
        sw_version=VERSION,
    )


class PiscinexaEntity(Entity):
    """Base commune : runtime, DeviceInfo, unique_id stable, noms historiques.

    ``has_entity_name`` n'est pas activé : les entity_id historiques
    (``sensor.<nom>_ph``, etc.) doivent rester identiques pour les
    installations existantes et les tableaux de bord YAML.
    """

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        name: str,
        *,
        unique_suffix: str,
        object_id: str,
        friendly_name: str,
        translation_key: str | None = None,
        icon: str | None = None,
    ) -> None:
        self._hass = hass
        self._entry = entry
        self._pool_name = name
        self._attr_unique_id = f"{entry.entry_id}_{unique_suffix}"
        # has_entity_name + object_id sans préfixe : sensor.jardin_ph, etc.
        # Les unique_id restent {entry_id}_{suffix} ; les entity_id déjà
        # enregistrés chez les utilisateurs existants ne changent pas.
        self._attr_suggested_object_id = object_id
        self._attr_friendly_name = friendly_name
        self._attr_device_info = piscinexa_device_info(name)
        if translation_key:
            self._attr_translation_key = translation_key
        if icon:
            self._attr_icon = icon
        self._last_state: Any = None
        self._pending_tracks: list[tuple[list[str], Any]] = []
        self._unsub_runtime = None

    @property
    def runtime(self) -> PiscinexaRuntime:
        return get_runtime(self._hass, self._entry)

    def _track(self, entity_ids, action) -> None:
        self._pending_tracks.append((list(entity_ids), action))

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        for entity_ids, action in self._pending_tracks:
            self.async_on_remove(async_track_state_change_event(self.hass, entity_ids, action))
        self._unsub_runtime = self.runtime.async_add_listener(self._handle_runtime_update)
        self.async_on_remove(self._unsub_runtime)

    @callback
    def async_entity_id_changed(self, old_entity_id: str) -> None:
        """Le renommage ne change pas les abonnements, liés aux capteurs externes."""
        super().async_entity_id_changed(old_entity_id)

    @callback
    def _handle_runtime_update(self) -> None:
        self.async_write_ha_state()

    def _log_state_change(self, new_value: Any) -> None:
        if self._last_state != new_value:
            _LOGGER.info(
                get_translation(
                    self._hass,
                    "state_changed",
                    {
                        "name": self._attr_friendly_name,
                        "old_state": self._last_state,
                        "new_state": new_value,
                    },
                    default="État changé pour {name}: {old_state} → {new_state}",
                )
            )
            self._last_state = new_value


class PiscinexaTrackMixin:
    """Compatibilité : abonnements différés (utilisé si une classe n'hérite pas de PiscinexaEntity)."""

    def _track(self, entity_ids, action):
        if not hasattr(self, "_pending_tracks"):
            self._pending_tracks = []
        self._pending_tracks.append((list(entity_ids), action))

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        for entity_ids, action in getattr(self, "_pending_tracks", []):
            self.async_on_remove(async_track_state_change_event(self.hass, entity_ids, action))
