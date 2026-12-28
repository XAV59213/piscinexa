"""Tests de chargement, déchargement, number et services."""
from __future__ import annotations

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.piscinexa.const import DOMAIN


def _eid(hass: HomeAssistant, entry_id: str, platform: str, suffix: str) -> str:
    entity_id = er.async_get(hass).async_get_entity_id(platform, DOMAIN, f"{entry_id}_{suffix}")
    assert entity_id, f"entité {platform} {suffix} introuvable"
    return entity_id


async def _setup_pool(hass: HomeAssistant, pool_config: dict) -> MockConfigEntry:
    entry = MockConfigEntry(domain=DOMAIN, data=pool_config, title="Piscinexa jardin")
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def test_setup_unload(hass: HomeAssistant, pool_config: dict) -> None:
    entry = await _setup_pool(hass, pool_config)
    assert entry.state is ConfigEntryState.LOADED
    assert hass.states.get(_eid(hass, entry.entry_id, "sensor", "ph")) is not None
    assert hass.states.get(_eid(hass, entry.entry_id, "sensor", "volume_eau")) is not None
    assert hass.states.get(_eid(hass, entry.entry_id, "number", "number_ph_target")) is not None
    assert hass.states.get(_eid(hass, entry.entry_id, "binary_sensor", "ph_problem")) is not None

    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is ConfigEntryState.NOT_LOADED


async def test_volume_and_doses(hass: HomeAssistant, pool_config: dict) -> None:
    entry = await _setup_pool(hass, pool_config)
    volume = hass.states.get(_eid(hass, entry.entry_id, "sensor", "volume_eau"))
    assert volume is not None
    assert float(volume.state) == 30.0
    ph_plus = hass.states.get(_eid(hass, entry.entry_id, "sensor", "ph_plus_ajouter"))
    assert ph_plus is not None
    # pH 7.0 → 7.4, liquide : 0,4 * 30 * 0,012 = 0,14
    assert float(ph_plus.state) == 0.14
    chlore = hass.states.get(_eid(hass, entry.entry_id, "sensor", "chlore_a_ajouter"))
    assert chlore is not None
    # pas d'input_select historique pour "jardin" : traitement par défaut choc
    assert float(chlore.state) == 300.0


async def test_number_target_updates_calculations(hass: HomeAssistant, pool_config: dict) -> None:
    entry = await _setup_pool(hass, pool_config)
    await hass.services.async_call(
        "number",
        "set_value",
        {"entity_id": _eid(hass, entry.entry_id, "number", "number_ph_target"), "value": 7.2},
        blocking=True,
    )
    await hass.async_block_till_done()
    target = hass.states.get(_eid(hass, entry.entry_id, "sensor", "ph_target"))
    assert target is not None
    assert float(target.state) == 7.2
    # 7.0 → 7.2 : 0,2 * 30 * 0,012 = 0,07
    ph_plus = hass.states.get(_eid(hass, entry.entry_id, "sensor", "ph_plus_ajouter"))
    assert float(ph_plus.state) == 0.07


async def test_measurement_persists_in_runtime(hass: HomeAssistant, pool_config: dict) -> None:
    entry = await _setup_pool(hass, pool_config)
    await hass.services.async_call(
        "number",
        "set_value",
        {"entity_id": _eid(hass, entry.entry_id, "number", "number_ph_current"), "value": 7.6},
        blocking=True,
    )
    await hass.async_block_till_done()
    assert float(hass.states.get(_eid(hass, entry.entry_id, "sensor", "ph")).state) == 7.6
    runtime = hass.data[DOMAIN][entry.entry_id]["runtime"]
    assert runtime.get("ph_current") == 7.6


async def test_services_reset_and_apply(hass: HomeAssistant, pool_config: dict) -> None:
    entry = await _setup_pool(hass, pool_config)
    await hass.services.async_call(
        DOMAIN,
        "apply_treatment",
        {
            "name": "jardin",
            "treatment_type": "Chlore",
            "treatment_form": "Poudre",
            "quantity": 30.0,
        },
        blocking=True,
    )
    await hass.async_block_till_done()
    # 1.0 + 30/(30*10) = 1.1
    assert float(hass.states.get(_eid(hass, entry.entry_id, "sensor", "chlore")).state) == 1.1

    await hass.services.async_call(DOMAIN, "reset_valeurs", {"name": "jardin"}, blocking=True)
    await hass.async_block_till_done()
    assert float(hass.states.get(_eid(hass, entry.entry_id, "sensor", "ph")).state) == 7.0
    assert float(hass.states.get(_eid(hass, entry.entry_id, "sensor", "chlore")).state) == 1.0

    await hass.services.async_call(DOMAIN, "test_calcul", {"name": "jardin"}, blocking=True)
    await hass.async_block_till_done()
    assert hass.states.get(_eid(hass, entry.entry_id, "sensor", "volume_eau")).state == "30.0"


async def test_unique_ids_unchanged(hass: HomeAssistant, pool_config: dict, entity_registry) -> None:
    entry = await _setup_pool(hass, pool_config)
    expected = {
        f"{entry.entry_id}_volume_eau",
        f"{entry.entry_id}_ph",
        f"{entry.entry_id}_ph_target",
        f"{entry.entry_id}_chlore",
        f"{entry.entry_id}_chlore_target",
        f"{entry.entry_id}_temps_filtration_recommande",
        f"{entry.entry_id}_temps_filtration_effectue",
    }
    found = {
        item.unique_id
        for item in entity_registry.entities.values()
        if item.config_entry_id == entry.entry_id and item.domain == "sensor"
    }
    assert expected.issubset(found)
