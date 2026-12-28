"""Tests du flux de configuration Piscinexa."""
from __future__ import annotations

from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from custom_components.piscinexa.const import DOMAIN


async def test_user_flow_manual(hass: HomeAssistant) -> None:
    """Parcours manuel complet jusqu'à la création de l'entrée."""
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "user"

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"name": "jardin", "pool_type": "square"}
    )
    assert result["step_id"] == "dimensions"

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"depth": 1.5, "length": 5.0, "width": 4.0}
    )
    assert result["step_id"] == "ph_config"

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"ph_config_choice": "manual"}
    )
    assert result["step_id"] == "ph_manual"

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"ph_current": 7.1, "ph_target": 7.4}
    )
    assert result["step_id"] == "chlore_config"

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"chlore_config_choice": "manual"}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"chlore_current": 1.2, "chlore_target": 2.0}
    )
    assert result["step_id"] == "temperature_config"

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"temperature_config_choice": "manual"}
    )
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {"temperature": 24.0})
    assert result["step_id"] == "power_config"

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"power_config_choice": "manual"}
    )
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["step_id"] == "treatment_config"

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {
            "ph_plus_treatment": "Liquid",
            "ph_minus_treatment": "Liquid",
            "chlore_treatment": "Shock chlorine (powder)",
        },
    )
    assert result["step_id"] == "summary"

    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Piscinexa jardin"
    assert result["data"]["length"] == 5.0
    assert result["data"]["ph_target"] == 7.4


async def test_duplicate_name(hass: HomeAssistant) -> None:
    """Un nom déjà utilisé est refusé."""
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    MockConfigEntry(domain=DOMAIN, data={"name": "jardin"}, title="Piscinexa jardin").add_to_hass(hass)
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"name": "jardin", "pool_type": "square"}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"]["base"] == "name_duplicate"


async def test_invalid_dimensions(hass: HomeAssistant) -> None:
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"name": "spa", "pool_type": "round"}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"depth": 0, "diameter": 4.0}
    )
    assert result["errors"]["base"] == "dimensions_invalid"
