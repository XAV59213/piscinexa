"""État vivant d'une piscine Piscinexa, persisté entre deux redémarrages."""
from __future__ import annotations

import logging
from collections.abc import Callable
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .calculations import recommended_filtration_hours, safe_float
from .const import (
    CONF_CHLORE_TARGET,
    CONF_PH_TARGET,
    DEFAULT_CHLORE_CURRENT,
    DEFAULT_CHLORE_TARGET,
    DEFAULT_PH_CURRENT,
    DEFAULT_PH_TARGET,
    DEFAULT_TEMPERATURE,
    DOMAIN,
    STORAGE_VERSION,
)

_LOGGER = logging.getLogger(__name__)

PERSIST_KEYS = (
    "ph_current",
    "chlore_current",
    "temperature",
    "ph_target",
    "chlore_target",
    "filtration_time",
    "filtration_date",
    "energy_kwh",
)


def entry_value(entry: ConfigEntry, key: str, default: Any = None) -> Any:
    """Lit une clé dans les options, puis dans les données de configuration."""
    if key in entry.options and entry.options[key] not in (None, ""):
        return entry.options[key]
    if key in entry.data and entry.data[key] not in (None, ""):
        return entry.data[key]
    return default


class PiscinexaRuntime:
    """Valeurs utilisateur et compteurs d'une entrée de configuration."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self._store = Store(hass, STORAGE_VERSION, f"{DOMAIN}.{entry.entry_id}")
        self._listeners: list[Callable[[], None]] = []
        self._notify_scheduled = False
        self.data: dict[str, Any] = {
            "ph_current": safe_float(entry_value(entry, "ph_current", DEFAULT_PH_CURRENT), DEFAULT_PH_CURRENT),
            "chlore_current": safe_float(
                entry_value(entry, "chlore_current", DEFAULT_CHLORE_CURRENT), DEFAULT_CHLORE_CURRENT
            ),
            "temperature": safe_float(entry_value(entry, "temperature", DEFAULT_TEMPERATURE), DEFAULT_TEMPERATURE),
            "ph_target": safe_float(entry_value(entry, CONF_PH_TARGET, DEFAULT_PH_TARGET), DEFAULT_PH_TARGET),
            "chlore_target": safe_float(
                entry_value(entry, CONF_CHLORE_TARGET, DEFAULT_CHLORE_TARGET), DEFAULT_CHLORE_TARGET
            ),
            "filtration_time": 0.0,
            "filtration_date": dt_util.now().date().isoformat(),
            "energy_kwh": 0.0,
        }

    async def async_load(self) -> None:
        """Charge les valeurs persistées, en conservant les cibles des options."""
        stored = await self._store.async_load()
        if isinstance(stored, dict):
            for key in PERSIST_KEYS:
                if key in stored and stored[key] is not None:
                    self.data[key] = stored[key]
        # Les cibles configurées / options priment sur une ancienne valeur stockée
        # uniquement si l'utilisateur ne les a pas encore ajustées via number.
        if CONF_PH_TARGET in self.entry.options:
            self.data["ph_target"] = safe_float(self.entry.options[CONF_PH_TARGET], self.data["ph_target"])
        if CONF_CHLORE_TARGET in self.entry.options:
            self.data["chlore_target"] = safe_float(
                self.entry.options[CONF_CHLORE_TARGET], self.data["chlore_target"]
            )
        self._reset_filtration_if_new_day()
        self._mirror_hass_data()

    def _mirror_hass_data(self) -> None:
        bucket = self.hass.data.setdefault(DOMAIN, {}).setdefault(self.entry.entry_id, {})
        for key in ("ph_current", "chlore_current", "temperature", "ph_target", "chlore_target"):
            bucket[key] = self.data[key]
        bucket["runtime"] = self

    def _reset_filtration_if_new_day(self) -> None:
        today = dt_util.now().date().isoformat()
        if self.data.get("filtration_date") != today:
            self.data["filtration_time"] = 0.0
            self.data["filtration_date"] = today

    @callback
    def async_add_listener(self, listener: Callable[[], None]) -> Callable[[], None]:
        self._listeners.append(listener)

        def _remove() -> None:
            if listener in self._listeners:
                self._listeners.remove(listener)

        return _remove

    @callback
    def async_notify(self) -> None:
        for listener in list(self._listeners):
            listener()

    @callback
    def async_schedule_notify(self) -> None:
        """Notifie après la lecture d'un capteur, sans réécrire son état de façon récursive."""
        if not self._notify_scheduled:
            self._notify_scheduled = True
            self.hass.loop.call_soon(self._async_deferred_notify)

    @callback
    def _async_deferred_notify(self) -> None:
        self._notify_scheduled = False
        self.async_notify()

    async def async_save(self) -> None:
        await self._store.async_save({key: self.data.get(key) for key in PERSIST_KEYS})

    def get(self, key: str, default: Any = None) -> Any:
        return self.data.get(key, default)

    def config(self, key: str, default: Any = None) -> Any:
        return entry_value(self.entry, key, default)

    async def async_set(self, key: str, value: Any, *, persist: bool = True, notify: bool = True) -> None:
        self.data[key] = value
        self._mirror_hass_data()
        if persist:
            await self.async_save()
        if notify:
            self.async_notify()

    async def async_set_target(self, key: str, value: float) -> None:
        """Met à jour une cible, la persiste et l'écrit dans les options."""
        value = round(float(value), 1)
        await self.async_set(key, value, persist=True, notify=False)
        options = dict(self.entry.options)
        options[key] = value
        self.hass.data.setdefault(DOMAIN, {}).setdefault(self.entry.entry_id, {})["_skip_reload"] = True
        self.hass.config_entries.async_update_entry(self.entry, options=options)
        self.async_notify()

    def recommended_filtration(self) -> float | None:
        return recommended_filtration_hours(safe_float(self.data.get("temperature"), DEFAULT_TEMPERATURE))

    def sync_from_entry(self) -> None:
        """Aligne les cibles sur les options après une modification du flux d'options."""
        if CONF_PH_TARGET in self.entry.options or CONF_PH_TARGET in self.entry.data:
            self.data["ph_target"] = safe_float(
                entry_value(self.entry, CONF_PH_TARGET, DEFAULT_PH_TARGET), DEFAULT_PH_TARGET
            )
        if CONF_CHLORE_TARGET in self.entry.options or CONF_CHLORE_TARGET in self.entry.data:
            self.data["chlore_target"] = safe_float(
                entry_value(self.entry, CONF_CHLORE_TARGET, DEFAULT_CHLORE_TARGET), DEFAULT_CHLORE_TARGET
            )
        self._mirror_hass_data()


def get_runtime(hass: HomeAssistant, entry: ConfigEntry) -> PiscinexaRuntime:
    """Retourne le runtime de l'entrée, en le créant si besoin."""
    bucket = hass.data.setdefault(DOMAIN, {}).setdefault(entry.entry_id, {})
    runtime = bucket.get("runtime")
    if runtime is None:
        runtime = PiscinexaRuntime(hass, entry)
        bucket["runtime"] = runtime
    return runtime
