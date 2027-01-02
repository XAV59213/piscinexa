"""Entités number Piscinexa : cibles et mesures saisies par l'utilisateur."""
from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory, UnitOfTemperature
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from .const import UNIT_MG_PER_LITER
from .entity import PiscinexaEntity
from .runtime import get_runtime


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Configure les number Piscinexa."""
    name = entry.data["name"]
    runtime = get_runtime(hass, entry)
    entities: list[NumberEntity] = [
        PiscinexaTargetNumber(
            hass, entry, name,
            key="ph_target",
            unique_suffix="number_ph_target",
            object_id="ph_target_reglage",
            friendly_name=f"{name.capitalize()} Réglage pH cible",
            translation_key="ph_target",
            min_value=6.0,
            max_value=8.5,
            step=0.1,
            unit=None,
        ),
        PiscinexaTargetNumber(
            hass, entry, name,
            key="chlore_target",
            unique_suffix="number_chlore_target",
            object_id="chlore_target_reglage",
            friendly_name=f"{name.capitalize()} Réglage chlore cible",
            translation_key="chlore_target",
            min_value=0.0,
            max_value=10.0,
            step=0.1,
            unit=UNIT_MG_PER_LITER,
        ),
    ]
    if not runtime.config("ph_sensor"):
        entities.append(
            PiscinexaMeasurementNumber(
                hass, entry, name,
                key="ph_current",
                unique_suffix="number_ph_current",
                object_id="ph_mesure",
                friendly_name=f"{name.capitalize()} Mesure pH",
                translation_key="ph_current",
                min_value=0.0,
                max_value=14.0,
                step=0.1,
                unit=None,
            )
        )
    if not runtime.config("chlore_sensor"):
        entities.append(
            PiscinexaMeasurementNumber(
                hass, entry, name,
                key="chlore_current",
                unique_suffix="number_chlore_current",
                object_id="chlore_mesure",
                friendly_name=f"{name.capitalize()} Mesure chlore",
                translation_key="chlore_current",
                min_value=0.0,
                max_value=10.0,
                step=0.1,
                unit=UNIT_MG_PER_LITER,
            )
        )
    if not runtime.config("temperature_sensor"):
        entities.append(
            PiscinexaMeasurementNumber(
                hass, entry, name,
                key="temperature",
                unique_suffix="number_temperature",
                object_id="temperature_mesure",
                friendly_name=f"{name.capitalize()} Mesure température",
                translation_key="temperature",
                min_value=0.0,
                max_value=50.0,
                step=0.1,
                unit=UnitOfTemperature.CELSIUS,
            )
        )
    async_add_entities(entities, True)


class PiscinexaNumberBase(PiscinexaEntity, NumberEntity, RestoreEntity):
    """Number persisté, mode curseur."""

    _attr_mode = NumberMode.BOX
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        name: str,
        *,
        key: str,
        unique_suffix: str,
        object_id: str,
        friendly_name: str,
        translation_key: str,
        min_value: float,
        max_value: float,
        step: float,
        unit: str | None,
    ) -> None:
        super().__init__(
            hass,
            entry,
            name,
            unique_suffix=unique_suffix,
            object_id=object_id,
            friendly_name=friendly_name,
            translation_key=translation_key,
        )
        self._key = key
        self._attr_native_min_value = min_value
        self._attr_native_max_value = max_value
        self._attr_native_step = step
        self._attr_native_unit_of_measurement = unit

    @property
    def native_value(self) -> float | None:
        try:
            return round(float(self.runtime.get(self._key)), 1)
        except (TypeError, ValueError):
            return None


class PiscinexaTargetNumber(PiscinexaNumberBase):
    """Cible pH ou chlore, persistée dans les options."""

    async def async_set_native_value(self, value: float) -> None:
        await self.runtime.async_set_target(self._key, value)


class PiscinexaMeasurementNumber(PiscinexaNumberBase):
    """Mesure manuelle (pH, chlore, température), persistée dans le Store."""

    _attr_entity_category = None

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last and last.state not in (None, "unknown", "unavailable"):
            try:
                restored = float(last.state)
            except (TypeError, ValueError):
                return
            current = self.runtime.get(self._key)
            if current is None:
                await self.runtime.async_set(self._key, restored)

    @callback
    def async_entity_id_changed(self, old_entity_id: str) -> None:
        """Le renommage ne change pas les abonnements, liés aux capteurs externes."""
        super().async_entity_id_changed(old_entity_id)

    async def async_set_native_value(self, value: float) -> None:
        await self.runtime.async_set(self._key, round(float(value), 1))
