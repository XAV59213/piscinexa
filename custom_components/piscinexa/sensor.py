"""Capteurs Piscinexa."""
from __future__ import annotations

import logging

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory, UnitOfPower, UnitOfTemperature, UnitOfVolume
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.util import dt as dt_util

from .calculations import (
    chlorine_dose,
    chlorine_dose_unit,
    ph_dose,
    ph_dose_unit,
    pool_volume,
    recommended_filtration_hours,
    safe_float,
)
from .const import (
    DEFAULT_CHLORE_CURRENT,
    DEFAULT_CHLORE_TARGET,
    DEFAULT_PH_CURRENT,
    DEFAULT_PH_TARGET,
    DEFAULT_TEMPERATURE,
    DEFAULT_VOLUME,
    DOMAIN,
    POOL_TYPE_ROUND,
    POOL_TYPE_SQUARE,
    UNIT_CUBIC_METERS,
    UNIT_GRAMS,
    UNIT_HOURS,
    UNIT_KWH,
    UNIT_LITERS,
    UNIT_MG_PER_LITER,
)
from .entity import PiscinexaEntity, get_translation
from .runtime import get_runtime

_LOGGER = logging.getLogger(__name__)


def _registry_entity_id(hass: HomeAssistant, entry: ConfigEntry, platform: str, suffix: str) -> str | None:
    registry = er.async_get(hass)
    return registry.async_get_entity_id(platform, DOMAIN, f"{entry.entry_id}_{suffix}")


def _pool_state_float(hass: HomeAssistant, entry: ConfigEntry, suffix: str, fallback_entity_id: str) -> float | None:
    """Lit un capteur de la même piscine via le registre, puis l'entity_id historique."""
    value = _state_float(hass, _registry_entity_id(hass, entry, "sensor", suffix))
    if value is not None:
        return value
    return _state_float(hass, fallback_entity_id)


def _state_float(hass: HomeAssistant, entity_id: str | None) -> float | None:
    if not entity_id:
        return None
    state = hass.states.get(entity_id)
    if not state or state.state in ("unknown", "unavailable"):
        return None
    try:
        return float(state.state)
    except (TypeError, ValueError):
        return None


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Configure les capteurs Piscinexa."""
    data = entry.data.copy()
    if "temperature" not in data or not isinstance(data["temperature"], (int, float)):
        data["temperature"] = DEFAULT_TEMPERATURE
        hass.config_entries.async_update_entry(entry, data=data)

    required_keys = ["pool_type", "depth"]
    if data.get("pool_type") == POOL_TYPE_SQUARE:
        required_keys.extend(["length", "width"])
    else:
        required_keys.append("diameter")
    defaults = {
        "pool_type": POOL_TYPE_SQUARE,
        "depth": 1.5,
        "length": 5.0,
        "width": 4.0,
        "diameter": 4.0,
    }
    changed = False
    for key in required_keys:
        if key not in data or data[key] is None:
            data[key] = defaults[key]
            changed = True
    if changed:
        hass.config_entries.async_update_entry(entry, data=data)

    name = entry.data["name"]
    volume_sensor = PiscinexaVolumeSensor(hass, entry, name)
    async_add_entities([volume_sensor], True)
    sensors: list[SensorEntity] = [
        PiscinexaTempsFiltrationRecommandeSensor(hass, entry, name),
        PiscinexaTempsFiltrationEffectueSensor(hass, entry, name),
        PiscinexaTemperatureSensor(hass, entry, name),
        PiscinexaPhSensor(hass, entry, name),
        PiscinexaPhPlusAjouterSensor(hass, entry, name),
        PiscinexaPhMinusAjouterSensor(hass, entry, name),
        PiscinexaPhTargetSensor(hass, entry, name),
        PiscinexaChloreSensor(hass, entry, name),
        PiscinexaChloreTargetSensor(hass, entry, name),
        PiscinexaChloreAjouterSensor(hass, entry, name),
        PiscinexaChloreDifferenceSensor(hass, entry, name),
        PiscinexaPowerSensor(hass, entry, name),
        PiscinexaEnergySensor(hass, entry, name),
        PiscinexaPoolStateSensor(hass, entry, name),
        PiscinexaPhDifferenceSensor(hass, entry, name),
        PiscinexaPhTreatmentSensor(hass, entry, name),
        PiscinexaChloreTreatmentSensor(hass, entry, name),
        PiscinexaChloreStateSensor(hass, entry, name),
        PiscinexaPhStateSensor(hass, entry, name),
        PiscinexaTemperatureStateSensor(hass, entry, name),
        PiscinexaPoolTypeSensor(hass, entry, name),
    ]
    async_add_entities(sensors, True)


class PiscinexaSensor(PiscinexaEntity, SensorEntity):
    """Capteur Piscinexa de base."""


class PiscinexaVolumeSensor(PiscinexaSensor):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, name: str) -> None:
        super().__init__(
            hass, entry, name,
            unique_suffix="volume_eau",
            object_id="volume_eau",
            friendly_name=f"{name.capitalize()} Volume d'eau",
            translation_key="volume_eau",
            icon="mdi:pool",
        )
        self._attr_native_unit_of_measurement = UNIT_CUBIC_METERS
        self._attr_device_class = SensorDeviceClass.VOLUME
        self._attr_suggested_unit_of_measurement = UnitOfVolume.CUBIC_METERS

    @property
    def native_value(self):
        data = self._entry.data
        new_value = pool_volume(
            data.get("pool_type"),
            depth=data.get("depth"),
            length=data.get("length"),
            width=data.get("width"),
            diameter=data.get("diameter"),
        )
        self._log_state_change(new_value)
        return new_value


class PiscinexaTempsFiltrationRecommandeSensor(PiscinexaSensor):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, name: str) -> None:
        super().__init__(
            hass, entry, name,
            unique_suffix="temps_filtration_recommande",
            object_id="tempsfiltration_recommande",
            friendly_name=f"{name.capitalize()} Temps de filtration recommandé",
            translation_key="tempsfiltration_recommande",
            icon="mdi:clock",
        )
        self._attr_native_unit_of_measurement = UNIT_HOURS
        self._attr_device_class = SensorDeviceClass.DURATION
        self._attr_state_class = SensorStateClass.MEASUREMENT
        sensor_id = self.runtime.config("temperature_sensor")
        if sensor_id:
            self._track([sensor_id], self._async_refresh)

    @callback
    def _async_refresh(self, _event) -> None:
        self.async_write_ha_state()

    def _temperature(self) -> float | None:
        sensor_id = self.runtime.config("temperature_sensor")
        if sensor_id:
            value = _state_float(self._hass, sensor_id)
            if value is not None:
                return value
        return safe_float(self.runtime.get("temperature"), DEFAULT_TEMPERATURE)

    @property
    def native_value(self):
        new_value = recommended_filtration_hours(self._temperature())
        if new_value is not None:
            self._log_state_change(new_value)
        return new_value


class PiscinexaTempsFiltrationEffectueSensor(PiscinexaSensor, RestoreEntity):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, name: str) -> None:
        super().__init__(
            hass, entry, name,
            unique_suffix="temps_filtration_effectue",
            object_id="tempsfiltration_effectue",
            friendly_name=f"{name.capitalize()} Temps de filtration effectué",
            translation_key="tempsfiltration_effectue",
            icon="mdi:clock-check",
        )
        self._attr_native_unit_of_measurement = UNIT_HOURS
        self._attr_device_class = SensorDeviceClass.DURATION
        self._attr_state_class = SensorStateClass.TOTAL_INCREASING
        self._last_active_time = None
        self._last_energy_time = None
        sensor_id = self.runtime.config("power_sensor_entity_id")
        if sensor_id:
            self._track([sensor_id], self._async_update_from_power_sensor)

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        self.runtime._reset_filtration_if_new_day()
        if last and last.state not in (None, "unknown", "unavailable"):
            stored_date = None
            if last.attributes:
                stored_date = last.attributes.get("filtration_date")
            today = dt_util.now().date().isoformat()
            if stored_date in (None, today) and self.runtime.get("filtration_time", 0) == 0:
                try:
                    await self.runtime.async_set("filtration_time", float(last.state), persist=True, notify=False)
                    await self.runtime.async_set("filtration_date", today, persist=True, notify=False)
                except (TypeError, ValueError):
                    pass

    @callback
    def async_entity_id_changed(self, old_entity_id: str) -> None:
        """Le renommage ne change pas les abonnements, liés aux capteurs externes."""
        super().async_entity_id_changed(old_entity_id)

    @callback
    def _async_update_from_power_sensor(self, _event) -> None:
        sensor_id = self.runtime.config("power_sensor_entity_id")
        state = self._hass.states.get(sensor_id) if sensor_id else None
        current_time = dt_util.now()
        self.runtime._reset_filtration_if_new_day()

        if state and state.state not in ("unknown", "unavailable"):
            try:
                power = float(state.state)
                if power > 10:
                    if self._last_active_time is not None:
                        time_diff = (current_time - self._last_active_time).total_seconds() / 3600
                        new_time = float(self.runtime.get("filtration_time", 0.0)) + time_diff
                        self.runtime.data["filtration_time"] = new_time
                    if self._last_energy_time is not None:
                        hours = (current_time - self._last_energy_time).total_seconds() / 3600
                        energy = float(self.runtime.get("energy_kwh", 0.0)) + (power * hours) / 1000.0
                        self.runtime.data["energy_kwh"] = energy
                    self._last_active_time = current_time
                    self._last_energy_time = current_time
                    self.hass.async_create_task(self.runtime.async_save())
                else:
                    self._last_active_time = None
                    self._last_energy_time = None
            except ValueError as err:
                _LOGGER.warning(
                    get_translation(
                        self._hass,
                        "non_numeric_power_sensor_value",
                        {"sensor_id": sensor_id, "error": str(err)},
                    )
                )
        else:
            self._last_active_time = None
            self._last_energy_time = None
        self.runtime.async_notify()

    @property
    def native_value(self):
        self.runtime._reset_filtration_if_new_day()
        new_value = round(float(self.runtime.get("filtration_time", 0.0)), 1)
        self._log_state_change(new_value)
        return new_value

    @property
    def extra_state_attributes(self):
        return {
            "last_active_time": self._last_active_time.isoformat() if self._last_active_time else None,
            "power_sensor": self.runtime.config("power_sensor_entity_id", "N/A"),
            "filtration_date": self.runtime.get("filtration_date"),
        }


class PiscinexaTemperatureSensor(PiscinexaSensor):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, name: str) -> None:
        super().__init__(
            hass, entry, name,
            unique_suffix="temperature",
            object_id="temperature",
            friendly_name=f"{name.capitalize()} Température",
            translation_key="temperature",
            icon="mdi:thermometer",
        )
        self._attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
        self._attr_device_class = SensorDeviceClass.TEMPERATURE
        self._attr_state_class = SensorStateClass.MEASUREMENT
        sensor_id = self.runtime.config("temperature_sensor")
        if sensor_id:
            self._track([sensor_id], self._async_refresh)
        number_id = f"number.{name}_temperature_mesure"
        self._track([number_id], self._async_refresh)

    @callback
    def _async_refresh(self, _event) -> None:
        self.async_write_ha_state()

    def _read_external(self) -> float | None:
        sensor_id = self.runtime.config("temperature_sensor")
        if not sensor_id:
            return None
        state = self._hass.states.get(sensor_id)
        if not state or state.state in ("unknown", "unavailable"):
            return None
        try:
            value = state.state.strip().replace("°C", "").replace("°F", "").strip()
            numeric = float(value)
            unit = str(state.attributes.get("unit_of_measurement", "")).lower()
            if unit in ("°f", "f", "fahrenheit"):
                numeric = (numeric - 32) * 5 / 9
            return round(numeric, 1)
        except (TypeError, ValueError):
            return None

    @property
    def native_value(self):
        external = self._read_external()
        if external is not None:
            changed = self.runtime.data.get("temperature") != external
            self.runtime.data["temperature"] = external
            self._hass.data[DOMAIN][self._entry.entry_id]["temperature"] = external
            if changed:
                self.runtime.async_schedule_notify()
            self._log_state_change(external)
            return external
        value = round(safe_float(self.runtime.get("temperature"), DEFAULT_TEMPERATURE), 1)
        self._hass.data[DOMAIN][self._entry.entry_id]["temperature"] = value
        self._log_state_change(value)
        return value


class PiscinexaPhSensor(PiscinexaSensor):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, name: str) -> None:
        super().__init__(
            hass, entry, name,
            unique_suffix="ph",
            object_id="ph",
            friendly_name=f"{name.capitalize()} pH Actuel",
            translation_key="ph",
            icon="mdi:water",
        )
        self._attr_state_class = SensorStateClass.MEASUREMENT
        sensor_id = self.runtime.config("ph_sensor")
        if sensor_id:
            self._track([sensor_id], self._async_refresh)
        self._track(
            [f"input_number.{name}_ph_current", f"number.{name}_ph_mesure"],
            self._async_refresh,
        )

    @callback
    def _async_refresh(self, _event) -> None:
        self.async_write_ha_state()

    def _sync_input(self, value: float) -> None:
        input_id = f"input_number.{self._pool_name}_ph_current"
        if self._hass.states.get(input_id):
            self._hass.states.async_set(
                input_id,
                value,
                {
                    "friendly_name": f"{self._pool_name.capitalize()} pH Actuel",
                    "min": 0,
                    "max": 14,
                    "step": 0.1,
                },
            )

    @property
    def native_value(self):
        sensor_id = self.runtime.config("ph_sensor")
        if sensor_id:
            value = _state_float(self._hass, sensor_id)
            if value is None:
                return None
            value = round(value, 1)
            changed = self.runtime.data.get("ph_current") != value
            self.runtime.data["ph_current"] = value
            self._hass.data[DOMAIN][self._entry.entry_id]["ph_current"] = value
            if changed:
                self.runtime.async_schedule_notify()
            self._sync_input(value)
            self._log_state_change(value)
            return value
        input_state = self._hass.states.get(f"input_number.{self._pool_name}_ph_current")
        if input_state and input_state.state not in ("unknown", "unavailable"):
            try:
                value = round(float(input_state.state), 1)
                if value != self.runtime.get("ph_current"):
                    self.runtime.data["ph_current"] = value
                    self.hass.async_create_task(self.runtime.async_save())
                    self.runtime.async_schedule_notify()
                self._hass.data[DOMAIN][self._entry.entry_id]["ph_current"] = value
                self._log_state_change(value)
                return value
            except (TypeError, ValueError):
                pass
        value = round(safe_float(self.runtime.get("ph_current"), DEFAULT_PH_CURRENT), 1)
        self._hass.data[DOMAIN][self._entry.entry_id]["ph_current"] = value
        self._log_state_change(value)
        return value


class PiscinexaPhPlusAjouterSensor(PiscinexaSensor):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, name: str) -> None:
        super().__init__(
            hass, entry, name,
            unique_suffix="ph_plus_ajouter",
            object_id="ph_plus_ajouter",
            friendly_name=f"{name.capitalize()} pH+ à ajouter",
            translation_key="ph_plus_ajouter",
            icon="mdi:bottle-tonic-plus",
        )
        self._input_select_id = f"input_select.{name}_ph_plus_treatment"
        self._track(
            [f"sensor.{name}_ph", f"sensor.{name}_volume_eau", self._input_select_id, f"number.{name}_ph_target_reglage"],
            self._async_refresh,
        )

    @callback
    def _async_refresh(self, _event) -> None:
        self.async_write_ha_state()

    def _treatment(self) -> str:
        select_state = self._hass.states.get(self._input_select_id)
        if select_state and select_state.state not in ("unknown", "unavailable"):
            return select_state.state
        return "Liquide"

    def _volume(self) -> float:
        volume = _pool_state_float(
            self._hass, self._entry, "volume_eau", f"sensor.{self._pool_name}_volume_eau"
        )
        return volume if volume is not None else DEFAULT_VOLUME

    @property
    def native_unit_of_measurement(self):
        return ph_dose_unit(self._treatment())

    @property
    def native_value(self):
        ph_current = safe_float(self.runtime.get("ph_current"), DEFAULT_PH_CURRENT)
        ph_target = safe_float(self.runtime.get("ph_target"), DEFAULT_PH_TARGET)
        new_value = ph_dose(ph_current, ph_target, self._volume(), self._treatment(), raise_ph=True)
        self._log_state_change(new_value)
        return new_value

    @property
    def extra_state_attributes(self):
        return {
            "volume": self._volume(),
            "ph_current": safe_float(self.runtime.get("ph_current"), DEFAULT_PH_CURRENT),
            "ph_target": safe_float(self.runtime.get("ph_target"), DEFAULT_PH_TARGET),
        }


class PiscinexaPhMinusAjouterSensor(PiscinexaSensor):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, name: str) -> None:
        super().__init__(
            hass, entry, name,
            unique_suffix="ph_minus_ajouter",
            object_id="ph_minus_ajouter",
            friendly_name=f"{name.capitalize()} pH- à ajouter",
            translation_key="ph_minus_ajouter",
            icon="mdi:water-minus",
        )
        self._input_select_id = f"input_select.{name}_ph_minus_treatment"
        self._track(
            [f"sensor.{name}_ph", f"sensor.{name}_volume_eau", self._input_select_id, f"number.{name}_ph_target_reglage"],
            self._async_refresh,
        )

    @callback
    def _async_refresh(self, _event) -> None:
        self.async_write_ha_state()

    def _treatment(self) -> str:
        select_state = self._hass.states.get(self._input_select_id)
        if select_state and select_state.state not in ("unknown", "unavailable"):
            return select_state.state
        return "Liquide"

    def _volume(self) -> float | None:
        return _pool_state_float(
            self._hass, self._entry, "volume_eau", f"sensor.{self._pool_name}_volume_eau"
        )

    @property
    def native_unit_of_measurement(self):
        return ph_dose_unit(self._treatment())

    @property
    def native_value(self):
        volume = self._volume()
        if volume is None:
            return None
        ph_current = safe_float(self.runtime.get("ph_current"), DEFAULT_PH_CURRENT)
        ph_target = safe_float(self.runtime.get("ph_target"), DEFAULT_PH_TARGET)
        new_value = ph_dose(ph_current, ph_target, volume, self._treatment(), raise_ph=False)
        self._log_state_change(new_value)
        return new_value

    @property
    def extra_state_attributes(self):
        attributes = {
            "ph_current": safe_float(self.runtime.get("ph_current"), DEFAULT_PH_CURRENT),
            "ph_target": safe_float(self.runtime.get("ph_target"), DEFAULT_PH_TARGET),
        }
        volume = self._volume()
        if volume is not None:
            attributes["volume"] = volume
        return attributes


class PiscinexaPhTargetSensor(PiscinexaSensor):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, name: str) -> None:
        super().__init__(
            hass, entry, name,
            unique_suffix="ph_target",
            object_id="ph_target",
            friendly_name=f"{name.capitalize()} pH Cible",
            translation_key="ph_target",
            icon="mdi:target",
        )
        self._attr_state_class = SensorStateClass.MEASUREMENT
        self._track(
            [f"input_number.{name}_ph_target", f"number.{name}_ph_target_reglage"],
            self._async_refresh,
        )

    @callback
    def _async_refresh(self, _event) -> None:
        self.async_write_ha_state()

    @property
    def native_value(self):
        new_value = round(safe_float(self.runtime.get("ph_target"), DEFAULT_PH_TARGET), 1)
        self._log_state_change(new_value)
        return new_value


class PiscinexaChloreSensor(PiscinexaSensor):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, name: str) -> None:
        super().__init__(
            hass, entry, name,
            unique_suffix="chlore",
            object_id="chlore",
            friendly_name=f"{name.capitalize()} Chlore Actuel",
            translation_key="chlore",
            icon="mdi:water-check",
        )
        self._attr_native_unit_of_measurement = UNIT_MG_PER_LITER
        self._attr_state_class = SensorStateClass.MEASUREMENT
        sensor_id = self.runtime.config("chlore_sensor")
        if sensor_id:
            self._track([sensor_id], self._async_refresh)
        self._track(
            [f"input_number.{name}_chlore_current", f"number.{name}_chlore_mesure"],
            self._async_refresh,
        )

    @callback
    def _async_refresh(self, _event) -> None:
        self.async_write_ha_state()

    def _sync_input(self, value: float) -> None:
        input_id = f"input_number.{self._pool_name}_chlore_current"
        if self._hass.states.get(input_id):
            self._hass.states.async_set(
                input_id,
                value,
                {
                    "friendly_name": f"{self._pool_name.capitalize()} Chlore Actuel",
                    "min": 0,
                    "max": 10,
                    "step": 0.1,
                    "unit_of_measurement": UNIT_MG_PER_LITER,
                },
            )

    @property
    def native_value(self):
        sensor_id = self.runtime.config("chlore_sensor")
        if sensor_id:
            value = _state_float(self._hass, sensor_id)
            if value is None:
                return None
            value = round(value, 1)
            changed = self.runtime.data.get("chlore_current") != value
            self.runtime.data["chlore_current"] = value
            self._hass.data[DOMAIN][self._entry.entry_id]["chlore_current"] = value
            if changed:
                self.runtime.async_schedule_notify()
            self._sync_input(value)
            self._log_state_change(value)
            return value
        input_state = self._hass.states.get(f"input_number.{self._pool_name}_chlore_current")
        if input_state and input_state.state not in ("unknown", "unavailable"):
            try:
                value = round(float(input_state.state), 1)
                if value != self.runtime.get("chlore_current"):
                    self.runtime.data["chlore_current"] = value
                    self.hass.async_create_task(self.runtime.async_save())
                    self.runtime.async_schedule_notify()
                self._hass.data[DOMAIN][self._entry.entry_id]["chlore_current"] = value
                self._log_state_change(value)
                return value
            except (TypeError, ValueError):
                pass
        value = round(safe_float(self.runtime.get("chlore_current"), DEFAULT_CHLORE_CURRENT), 1)
        self._hass.data[DOMAIN][self._entry.entry_id]["chlore_current"] = value
        self._log_state_change(value)
        return value


class PiscinexaChloreTargetSensor(PiscinexaSensor):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, name: str) -> None:
        super().__init__(
            hass, entry, name,
            unique_suffix="chlore_target",
            object_id="chlore_target",
            friendly_name=f"{name.capitalize()} Chlore Cible",
            translation_key="chlore_target",
            icon="mdi:target",
        )
        self._attr_native_unit_of_measurement = UNIT_MG_PER_LITER
        self._attr_state_class = SensorStateClass.MEASUREMENT
        self._track(
            [f"input_number.{name}_chlore_target", f"number.{name}_chlore_target_reglage"],
            self._async_refresh,
        )

    @callback
    def _async_refresh(self, _event) -> None:
        self.async_write_ha_state()

    @property
    def native_value(self):
        new_value = round(safe_float(self.runtime.get("chlore_target"), DEFAULT_CHLORE_TARGET), 1)
        self._log_state_change(new_value)
        return new_value


class PiscinexaChloreAjouterSensor(PiscinexaSensor):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, name: str) -> None:
        super().__init__(
            hass, entry, name,
            unique_suffix="chlore_a_ajouter",
            object_id="chloreaajouter",
            friendly_name=f"{name.capitalize()} Chlore à Ajouter",
            translation_key="chloreaajouter",
            icon="mdi:bottle-tonic-plus",
        )
        self._message = None
        self._input_select_id = f"input_select.{name}_chlore_treatment"
        self._track(
            [f"sensor.{name}_chlore", f"sensor.{name}_volume_eau", self._input_select_id, f"number.{name}_chlore_target_reglage"],
            self._async_refresh,
        )

    @callback
    def _async_refresh(self, _event) -> None:
        self.async_write_ha_state()

    def _treatment(self) -> str:
        select_state = self._hass.states.get(self._input_select_id)
        if select_state and select_state.state not in ("unknown", "unavailable"):
            return select_state.state
        return "Chlore choc (poudre)"

    def _volume(self) -> float:
        volume = _pool_state_float(
            self._hass, self._entry, "volume_eau", f"sensor.{self._pool_name}_volume_eau"
        )
        return volume if volume is not None else DEFAULT_VOLUME

    @property
    def native_unit_of_measurement(self):
        return chlorine_dose_unit(self._treatment())

    @property
    def native_value(self):
        chlore_current = safe_float(self.runtime.get("chlore_current"), DEFAULT_CHLORE_CURRENT)
        chlore_target = safe_float(self.runtime.get("chlore_target"), DEFAULT_CHLORE_TARGET)
        new_value = chlorine_dose(chlore_current, chlore_target, self._volume(), self._treatment())
        if new_value <= 0:
            self._message = get_translation(self._hass, "remove_chlorine_message")
            return 0
        self._message = None
        self._log_state_change(new_value)
        return new_value

    @property
    def extra_state_attributes(self):
        attributes = {
            "chlore_current": safe_float(self.runtime.get("chlore_current"), DEFAULT_CHLORE_CURRENT),
            "chlore_target": safe_float(self.runtime.get("chlore_target"), DEFAULT_CHLORE_TARGET),
            "volume": self._volume(),
        }
        if self._message:
            attributes["message"] = self._message
        return attributes


class PiscinexaChloreDifferenceSensor(PiscinexaSensor):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, name: str) -> None:
        super().__init__(
            hass, entry, name,
            unique_suffix="chlore_difference",
            object_id="chloredifference",
            friendly_name=f"{name.capitalize()} Chlore Différence",
            translation_key="chloredifference",
            icon="mdi:delta",
        )
        self._attr_native_unit_of_measurement = UNIT_MG_PER_LITER
        self._attr_state_class = SensorStateClass.MEASUREMENT
        self._track([f"sensor.{name}_chlore", f"number.{name}_chlore_target_reglage"], self._async_refresh)

    @callback
    def _async_refresh(self, _event) -> None:
        self.async_write_ha_state()

    @property
    def native_value(self):
        current = safe_float(self.runtime.get("chlore_current"), DEFAULT_CHLORE_CURRENT)
        target = safe_float(self.runtime.get("chlore_target"), DEFAULT_CHLORE_TARGET)
        new_value = round(target - current, 1)
        self._log_state_change(new_value)
        return new_value


class PiscinexaPowerSensor(PiscinexaSensor):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, name: str) -> None:
        super().__init__(
            hass, entry, name,
            unique_suffix="conso_puissance",
            object_id="consopuissance",
            friendly_name=f"{name.capitalize()} Consommation puissance",
            translation_key="consopuissance",
            icon="mdi:flash",
        )
        self._attr_native_unit_of_measurement = UnitOfPower.WATT
        self._attr_device_class = SensorDeviceClass.POWER
        self._attr_state_class = SensorStateClass.MEASUREMENT
        sensor_id = self.runtime.config("power_sensor_entity_id")
        if sensor_id:
            self._track([sensor_id], self._async_refresh)

    @callback
    def _async_refresh(self, _event) -> None:
        self.async_write_ha_state()

    @property
    def native_value(self):
        sensor_id = self.runtime.config("power_sensor_entity_id")
        value = _state_float(self._hass, sensor_id)
        if value is None:
            return None
        value = round(value, 2)
        self._log_state_change(value)
        return value


class PiscinexaEnergySensor(PiscinexaSensor, RestoreEntity):
    """Énergie cumulée (kWh) dérivée de la puissance, pour le tableau Énergie."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, name: str) -> None:
        super().__init__(
            hass, entry, name,
            unique_suffix="energie",
            object_id="energie",
            friendly_name=f"{name.capitalize()} Énergie",
            translation_key="energie",
            icon="mdi:lightning-bolt",
        )
        self._attr_native_unit_of_measurement = UNIT_KWH
        self._attr_device_class = SensorDeviceClass.ENERGY
        self._attr_state_class = SensorStateClass.TOTAL_INCREASING

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last and last.state not in (None, "unknown", "unavailable"):
            try:
                restored = float(last.state)
            except (TypeError, ValueError):
                return
            if restored > float(self.runtime.get("energy_kwh", 0.0)):
                await self.runtime.async_set("energy_kwh", restored, persist=True, notify=False)

    @callback
    def async_entity_id_changed(self, old_entity_id: str) -> None:
        """Le renommage ne change pas les abonnements, liés aux capteurs externes."""
        super().async_entity_id_changed(old_entity_id)

    @property
    def native_value(self):
        return round(float(self.runtime.get("energy_kwh", 0.0)), 3)

    @property
    def available(self) -> bool:
        return bool(self.runtime.config("power_sensor_entity_id"))


class PiscinexaPoolStateSensor(PiscinexaSensor):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, name: str) -> None:
        super().__init__(
            hass, entry, name,
            unique_suffix="pool_state",
            object_id="pool_state",
            friendly_name=f"{name.capitalize()} État de la piscine",
            translation_key="pool_state",
            icon="mdi:pool",
        )
        self._track(
            [
                f"sensor.{name}_temperature",
                f"sensor.{name}_chlore",
                f"sensor.{name}_ph",
                f"sensor.{name}_tempsfiltration_recommande",
            ],
            self._async_refresh,
        )

    @callback
    def _async_refresh(self, _event) -> None:
        self.async_write_ha_state()

    @property
    def native_value(self):
        issues = []
        temperature = _pool_state_float(
            self._hass, self._entry, "temperature", f"sensor.{self._pool_name}_temperature"
        )
        if temperature is None:
            issues.append(get_translation(self._hass, "temperature_unavailable"))
        elif temperature < 22:
            issues.append(get_translation(self._hass, "temperature_too_cold"))
        elif temperature > 28:
            issues.append(get_translation(self._hass, "temperature_too_hot"))
        else:
            issues.append(get_translation(self._hass, "temperature_ideal"))
        chlore = _pool_state_float(self._hass, self._entry, "chlore", f"sensor.{self._pool_name}_chlore")
        if chlore is None:
            issues.append(get_translation(self._hass, "chlore_unavailable"))
        elif chlore < 1:
            issues.append(get_translation(self._hass, "chlore_too_low"))
        elif chlore > 3:
            issues.append(get_translation(self._hass, "chlore_too_high"))
        else:
            issues.append(get_translation(self._hass, "chlore_ideal"))
        ph = _pool_state_float(self._hass, self._entry, "ph", f"sensor.{self._pool_name}_ph")
        if ph is None:
            issues.append(get_translation(self._hass, "ph_unavailable"))
        elif ph < 7.2:
            issues.append(get_translation(self._hass, "ph_too_low"))
        elif ph > 7.6:
            issues.append(get_translation(self._hass, "ph_too_high"))
        else:
            issues.append(get_translation(self._hass, "ph_ideal"))
        filtration = _pool_state_float(
            self._hass,
            self._entry,
            "temps_filtration_recommande",
            f"sensor.{self._pool_name}_tempsfiltration_recommande",
        )
        if filtration is None or temperature is None:
            issues.append(get_translation(self._hass, "filtration_unavailable"))
        else:
            required = temperature / 2
            if filtration < required:
                issues.append(get_translation(self._hass, "filtration_insufficient"))
            else:
                issues.append(get_translation(self._hass, "filtration_ideal"))
        ideal = [
            get_translation(self._hass, "temperature_ideal"),
            get_translation(self._hass, "chlore_ideal"),
            get_translation(self._hass, "ph_ideal"),
            get_translation(self._hass, "filtration_ideal"),
        ]
        if all(issue in ideal for issue in issues):
            new_value = get_translation(self._hass, "swimming_allowed")
        else:
            new_value = ", ".join(issues)
        self._log_state_change(new_value)
        return new_value

    @property
    def extra_state_attributes(self):
        return {
            "temperature": _pool_state_float(
                self._hass, self._entry, "temperature", f"sensor.{self._pool_name}_temperature"
            ),
            "chlore": _pool_state_float(self._hass, self._entry, "chlore", f"sensor.{self._pool_name}_chlore"),
            "ph": _pool_state_float(self._hass, self._entry, "ph", f"sensor.{self._pool_name}_ph"),
            "temps_filtration_recommande": _pool_state_float(
                self._hass,
                self._entry,
                "temps_filtration_recommande",
                f"sensor.{self._pool_name}_tempsfiltration_recommande",
            ),
        }


class PiscinexaPhDifferenceSensor(PiscinexaSensor):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, name: str) -> None:
        super().__init__(
            hass, entry, name,
            unique_suffix="ph_difference",
            object_id="phdifference",
            friendly_name=f"{name.capitalize()} pH Différence",
            translation_key="phdifference",
            icon="mdi:delta",
        )
        self._attr_state_class = SensorStateClass.MEASUREMENT
        self._track(
            [f"sensor.{name}_ph", f"sensor.{name}_ph_target", f"number.{name}_ph_target_reglage"],
            self._async_refresh,
        )

    @callback
    def _async_refresh(self, _event) -> None:
        self.async_write_ha_state()

    @property
    def native_value(self):
        current = safe_float(self.runtime.get("ph_current"), DEFAULT_PH_CURRENT)
        target = safe_float(self.runtime.get("ph_target"), DEFAULT_PH_TARGET)
        new_value = round(target - current, 1)
        self._log_state_change(new_value)
        return new_value


class PiscinexaPhTreatmentSensor(PiscinexaSensor):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, name: str) -> None:
        super().__init__(
            hass, entry, name,
            unique_suffix="ph_treatment",
            object_id="ph_treatment",
            friendly_name=f"{name.capitalize()} pH Traitement",
            translation_key="ph_treatment",
            icon="mdi:water-pump",
        )
        self._attr_entity_category = EntityCategory.DIAGNOSTIC
        self._input_select_ph_plus = f"input_select.{name}_ph_plus_treatment"
        self._input_select_ph_minus = f"input_select.{name}_ph_minus_treatment"
        self._track(
            [
                f"sensor.{name}_ph",
                f"sensor.{name}_ph_target",
                self._input_select_ph_plus,
                self._input_select_ph_minus,
            ],
            self._async_refresh,
        )

    @callback
    def _async_refresh(self, _event) -> None:
        self.async_write_ha_state()

    @property
    def native_value(self):
        ph_current = safe_float(self.runtime.get("ph_current"), DEFAULT_PH_CURRENT)
        ph_target = safe_float(self.runtime.get("ph_target"), DEFAULT_PH_TARGET)
        if ph_current < ph_target:
            select_state = self._hass.states.get(self._input_select_ph_plus)
            new_value = (
                select_state.state
                if select_state and select_state.state not in ("unknown", "unavailable")
                else "Liquide"
            )
        elif ph_current > ph_target:
            select_state = self._hass.states.get(self._input_select_ph_minus)
            new_value = (
                select_state.state
                if select_state and select_state.state not in ("unknown", "unavailable")
                else "Liquide"
            )
        else:
            new_value = get_translation(self._hass, "no_treatment_needed")
        self._log_state_change(new_value)
        return new_value


class PiscinexaChloreTreatmentSensor(PiscinexaSensor):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, name: str) -> None:
        super().__init__(
            hass, entry, name,
            unique_suffix="chlore_treatment",
            object_id="chlore_treatment",
            friendly_name=f"{name.capitalize()} Chlore Traitement",
            translation_key="chlore_treatment",
            icon="mdi:water-check",
        )
        self._attr_entity_category = EntityCategory.DIAGNOSTIC
        self._input_select_id = f"input_select.{name}_chlore_treatment"
        self._track(
            [f"sensor.{name}_chlore", f"sensor.{name}_chlore_target", self._input_select_id],
            self._async_refresh,
        )

    @callback
    def _async_refresh(self, _event) -> None:
        self.async_write_ha_state()

    @property
    def native_value(self):
        current = safe_float(self.runtime.get("chlore_current"), DEFAULT_CHLORE_CURRENT)
        target = safe_float(self.runtime.get("chlore_target"), DEFAULT_CHLORE_TARGET)
        if current < target:
            select_state = self._hass.states.get(self._input_select_id)
            new_value = (
                select_state.state
                if select_state and select_state.state not in ("unknown", "unavailable")
                else "Chlore choc (poudre)"
            )
        else:
            new_value = get_translation(self._hass, "no_treatment_needed")
        self._log_state_change(new_value)
        return new_value


class PiscinexaChloreStateSensor(PiscinexaSensor):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, name: str) -> None:
        super().__init__(
            hass, entry, name,
            unique_suffix="etat_chlore",
            object_id="etat_chlore",
            friendly_name=f"{name.capitalize()} État Chlore",
            translation_key="etat_chlore",
            icon="mdi:water-check",
        )
        self._track([f"sensor.{name}_chlore", f"sensor.{name}_chlore_target"], self._async_refresh)

    @callback
    def _async_refresh(self, _event) -> None:
        self.async_write_ha_state()

    @property
    def native_value(self):
        current = safe_float(self.runtime.get("chlore_current"), DEFAULT_CHLORE_CURRENT)
        target = safe_float(self.runtime.get("chlore_target"), DEFAULT_CHLORE_TARGET)
        new_value = (
            get_translation(self._hass, "chlore_state_ok", default="OK")
            if abs(current - target) <= 0.1
            else get_translation(self._hass, "chlore_state_adjust", default="Veuillez réajuster le chlore")
        )
        self._log_state_change(new_value)
        return new_value


class PiscinexaPhStateSensor(PiscinexaSensor):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, name: str) -> None:
        super().__init__(
            hass, entry, name,
            unique_suffix="etat_ph",
            object_id="etat_ph",
            friendly_name=f"{name.capitalize()} État pH",
            translation_key="etat_ph",
            icon="mdi:water",
        )
        self._track([f"sensor.{name}_ph", f"sensor.{name}_ph_target"], self._async_refresh)

    @callback
    def _async_refresh(self, _event) -> None:
        self.async_write_ha_state()

    @property
    def native_value(self):
        current = safe_float(self.runtime.get("ph_current"), DEFAULT_PH_CURRENT)
        target = safe_float(self.runtime.get("ph_target"), DEFAULT_PH_TARGET)
        new_value = (
            get_translation(self._hass, "ph_state_ok", default="OK")
            if abs(current - target) <= 0.2
            else get_translation(self._hass, "ph_state_adjust", default="Veuillez réajuster le pH")
        )
        self._log_state_change(new_value)
        return new_value


class PiscinexaTemperatureStateSensor(PiscinexaSensor):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, name: str) -> None:
        super().__init__(
            hass, entry, name,
            unique_suffix="etat_temperature",
            object_id="etat_temperature",
            friendly_name=f"{name.capitalize()} État Température",
            translation_key="etat_temperature",
            icon="mdi:thermometer",
        )
        self._track([f"sensor.{name}_temperature"], self._async_refresh)

    @callback
    def _async_refresh(self, _event) -> None:
        self.async_write_ha_state()

    @property
    def native_value(self):
        temperature = _pool_state_float(
            self._hass, self._entry, "temperature", f"sensor.{self._pool_name}_temperature"
        )
        if temperature is None:
            temperature = safe_float(self.runtime.get("temperature"), DEFAULT_TEMPERATURE)
        if temperature < 18:
            new_value = get_translation(self._hass, "temperature_state_wait", default="Attendre un peu")
        elif 18 <= temperature <= 20:
            new_value = get_translation(self._hass, "temperature_state_good", default="Ça vient bon")
        else:
            new_value = get_translation(self._hass, "temperature_state_relax", default="Vous pouvez vous détendre")
        self._log_state_change(new_value)
        return new_value


class PiscinexaPoolTypeSensor(PiscinexaSensor):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, name: str) -> None:
        super().__init__(
            hass, entry, name,
            unique_suffix="pool_type",
            object_id="pool_type",
            friendly_name=f"{name.capitalize()} Type de Piscine",
            translation_key="pool_type",
            icon="mdi:shape-outline",
        )
        self._attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def native_value(self):
        pool_type = self._entry.data.get("pool_type")
        if pool_type == POOL_TYPE_SQUARE:
            new_value = get_translation(self._hass, "square_pool", default="Carrée")
        elif pool_type == POOL_TYPE_ROUND:
            new_value = get_translation(self._hass, "round_pool", default="Ronde")
        else:
            new_value = get_translation(self._hass, "unknown_pool_type", default="Inconnu")
        self._log_state_change(new_value)
        return new_value

    @property
    def extra_state_attributes(self):
        attributes = {}
        pool_type = self._entry.data.get("pool_type")
        if pool_type == POOL_TYPE_SQUARE:
            attributes["installation_info"] = get_translation(
                self._hass,
                "square_pool_installation",
                default="Instructions pour piscines carrées : 1. Vérifier l'alignement des angles. 2. Installer des supports rigides. 3. Suivre les étapes du fabricant.",
            )
            attributes["length"] = self._entry.data.get("length", "N/A")
            attributes["width"] = self._entry.data.get("width", "N/A")
        elif pool_type == POOL_TYPE_ROUND:
            attributes["installation_info"] = get_translation(
                self._hass,
                "round_pool_installation",
                default="Instructions pour piscines rondes : 1. Choisir un emplacement plat. 2. Installer une base sableuse. 3. Monter la structure selon le manuel.",
            )
            attributes["diameter"] = self._entry.data.get("diameter", "N/A")
        else:
            attributes["installation_info"] = get_translation(
                self._hass,
                "unknown_installation_info",
                default="Informations d'installation non disponibles.",
            )
        attributes["depth"] = self._entry.data.get("depth", "N/A")
        return attributes
