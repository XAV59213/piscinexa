"""Capteurs binaires d'alerte Piscinexa (problème pH, chlore, filtration)."""
from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_track_time_change
from homeassistant.util import dt as dt_util

from .calculations import chlorine_out_of_range, filtration_incomplete, ph_out_of_range, safe_float
from .const import FILTRATION_ALERT_HOUR
from .entity import PiscinexaEntity
from .runtime import get_runtime


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Configure les binary_sensor d'alerte."""
    name = entry.data["name"]
    async_add_entities(
        [
            PiscinexaPhProblemSensor(hass, entry, name),
            PiscinexaChlorineProblemSensor(hass, entry, name),
            PiscinexaFiltrationProblemSensor(hass, entry, name),
        ],
        True,
    )


class PiscinexaProblemSensor(PiscinexaEntity, BinarySensorEntity):
    """Base des alertes : device_class problem, pas de notification directe."""

    _attr_device_class = BinarySensorDeviceClass.PROBLEM

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        name: str,
        *,
        unique_suffix: str,
        object_id: str,
        friendly_name: str,
        translation_key: str,
        icon: str,
    ) -> None:
        super().__init__(
            hass,
            entry,
            name,
            unique_suffix=unique_suffix,
            object_id=object_id,
            friendly_name=friendly_name,
            translation_key=translation_key,
            icon=icon,
        )


class PiscinexaPhProblemSensor(PiscinexaProblemSensor):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, name: str) -> None:
        super().__init__(
            hass, entry, name,
            unique_suffix="ph_problem",
            object_id="probleme_ph",
            friendly_name=f"{name.capitalize()} Problème pH",
            translation_key="ph_problem",
            icon="mdi:water-alert",
        )

    @property
    def is_on(self) -> bool:
        value = self.runtime.get("ph_current")
        if value is None:
            return False
        return ph_out_of_range(safe_float(value, 7.4))

    @property
    def extra_state_attributes(self) -> dict:
        return {
            "ph_current": self.runtime.get("ph_current"),
            "ph_min": 7.2,
            "ph_max": 7.6,
        }


class PiscinexaChlorineProblemSensor(PiscinexaProblemSensor):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, name: str) -> None:
        super().__init__(
            hass, entry, name,
            unique_suffix="chlore_problem",
            object_id="probleme_chlore",
            friendly_name=f"{name.capitalize()} Problème chlore",
            translation_key="chlore_problem",
            icon="mdi:water-alert",
        )

    @property
    def is_on(self) -> bool:
        value = self.runtime.get("chlore_current")
        if value is None:
            return False
        return chlorine_out_of_range(safe_float(value, 2.0))

    @property
    def extra_state_attributes(self) -> dict:
        return {
            "chlore_current": self.runtime.get("chlore_current"),
            "chlore_min": 1.0,
            "chlore_max": 3.0,
        }


class PiscinexaFiltrationProblemSensor(PiscinexaProblemSensor):
    """Passe à ON à partir de 20 h si la filtration du jour est incomplète.

    Avant 20 h le capteur reste OFF pour éviter les alertes le matin.
    Sans capteur de puissance, le capteur reste OFF (la durée n'est pas mesurée).
    """

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, name: str) -> None:
        super().__init__(
            hass, entry, name,
            unique_suffix="filtration_problem",
            object_id="probleme_filtration",
            friendly_name=f"{name.capitalize()} Problème filtration",
            translation_key="filtration_problem",
            icon="mdi:pump-off",
        )

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(
            async_track_time_change(self.hass, self._handle_time, minute=0, second=0)
        )
        self.async_on_remove(
            async_track_time_change(self.hass, self._handle_midnight, hour=0, minute=0, second=5)
        )

    @callback
    def async_entity_id_changed(self, old_entity_id: str) -> None:
        """Le renommage ne change pas les abonnements, liés aux capteurs externes."""
        super().async_entity_id_changed(old_entity_id)

    @callback
    def _handle_time(self, _now) -> None:
        self.async_write_ha_state()

    @callback
    def _handle_midnight(self, _now) -> None:
        self.runtime._reset_filtration_if_new_day()
        self.hass.async_create_task(self.runtime.async_save())
        self.runtime.async_notify()

    @property
    def is_on(self) -> bool:
        if not self.runtime.config("power_sensor_entity_id"):
            return False
        if dt_util.now().hour < FILTRATION_ALERT_HOUR:
            return False
        done = safe_float(self.runtime.get("filtration_time"), 0.0)
        recommended = self.runtime.recommended_filtration()
        return filtration_incomplete(done, recommended)

    @property
    def extra_state_attributes(self) -> dict:
        return {
            "filtration_done": self.runtime.get("filtration_time"),
            "filtration_recommended": self.runtime.recommended_filtration(),
            "alert_after_hour": FILTRATION_ALERT_HOUR,
        }
