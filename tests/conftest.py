"""Fixtures communes des tests Piscinexa."""
from __future__ import annotations

import pytest

# Compatibilité pytest-homeassistant-custom-component / habluetooth récents
try:
    import habluetooth.util as _habluetooth_util

    if not hasattr(_habluetooth_util, "recover_adapter") and hasattr(
        _habluetooth_util, "recover_adapter_with_result"
    ):
        _habluetooth_util.recover_adapter = _habluetooth_util.recover_adapter_with_result
except Exception:  # noqa: BLE001
    pass

pytest_plugins = "pytest_homeassistant_custom_component"


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Active le chargement des custom_components dans les tests."""
    yield


@pytest.fixture
def pool_config() -> dict:
    """Configuration minimale d'une piscine carrée en saisie manuelle."""
    return {
        "name": "jardin",
        "pool_type": "square",
        "length": 5.0,
        "width": 4.0,
        "depth": 1.5,
        "ph_current": 7.0,
        "ph_target": 7.4,
        "chlore_current": 1.0,
        "chlore_target": 2.0,
        "temperature": 24.0,
        "ph_plus_treatment": "Liquid",
        "ph_minus_treatment": "Liquid",
        "chlore_treatment": "Shock chlorine (powder)",
    }
