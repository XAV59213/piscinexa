"""Tests de compatibilité : capteurs externes et renommage des entités."""
from __future__ import annotations

import asyncio

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity import Entity, _entity_class_requires_readd

from custom_components.piscinexa import binary_sensor, button, number, sensor

from .test_init import _eid, _setup_pool


async def test_external_sensors_update_without_recursion(
    hass: HomeAssistant, pool_config: dict, caplog
) -> None:
    hass.states.async_set("sensor.external_temperature", "26")
    hass.states.async_set("sensor.external_ph", "7.1")
    hass.states.async_set("sensor.external_chlore", "1.5")
    hass.states.async_set("sensor.external_power", "0")
    config = {
        **pool_config,
        "temperature_sensor": "sensor.external_temperature",
        "ph_sensor": "sensor.external_ph",
        "chlore_sensor": "sensor.external_chlore",
        "power_sensor_entity_id": "sensor.external_power",
    }
    entry = await _setup_pool(hass, config)
    await asyncio.sleep(0)
    await hass.async_block_till_done()

    temperature = _eid(hass, entry.entry_id, "sensor", "temperature")
    ph = _eid(hass, entry.entry_id, "sensor", "ph")
    chlore = _eid(hass, entry.entry_id, "sensor", "chlore")
    assert float(hass.states.get(temperature).state) == 26.0
    assert float(hass.states.get(ph).state) == 7.1
    assert float(hass.states.get(chlore).state) == 1.5

    hass.states.async_set("sensor.external_temperature", "28")
    hass.states.async_set("sensor.external_ph", "7.3")
    hass.states.async_set("sensor.external_chlore", "1.8")
    hass.states.async_set("sensor.external_power", "100")
    await hass.async_block_till_done()
    await asyncio.sleep(0)
    await hass.async_block_till_done()

    assert float(hass.states.get(temperature).state) == 28.0
    assert float(hass.states.get(ph).state) == 7.3
    assert float(hass.states.get(chlore).state) == 1.8
    recommended = _eid(hass, entry.entry_id, "sensor", "temps_filtration_recommande")
    assert float(hass.states.get(recommended).state) == 14.0
    assert not [r for r in caplog.records if r.levelname in ("ERROR", "CRITICAL")]


async def test_rename_entity_in_place(hass: HomeAssistant, pool_config: dict) -> None:
    hass.states.async_set("sensor.external_temperature", "25")
    entry = await _setup_pool(
        hass, {**pool_config, "temperature_sensor": "sensor.external_temperature"}
    )
    registry = er.async_get(hass)
    old = _eid(hass, entry.entry_id, "sensor", "temperature")
    registry.async_update_entity(old, new_entity_id="sensor.temperature_renommee")
    await hass.async_block_till_done()
    assert hass.states.get(old) is None
    assert _eid(hass, entry.entry_id, "sensor", "temperature") == "sensor.temperature_renommee"

    hass.states.async_set("sensor.external_temperature", "27")
    await hass.async_block_till_done()
    await asyncio.sleep(0)
    await hass.async_block_till_done()
    assert float(hass.states.get("sensor.temperature_renommee").state) == 27.0


    for module in (binary_sensor, button, number, sensor):
        for value in vars(module).values():
            if (
                isinstance(value, type)
                and issubclass(value, Entity)
                and value.__module__.startswith("custom_components.piscinexa")
            ):
                assert not _entity_class_requires_readd(value), value.__name__
