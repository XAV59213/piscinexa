"""Intégration Piscinexa pour Home Assistant."""
import json
import logging
import os

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv

from .const import DOMAIN, RELOAD_OPTION_KEYS, VERSION
from .frontend import JSModuleRegistration, async_sync_panel
from .runtime import PiscinexaRuntime, get_runtime
from .services import async_setup_services
from .websocket_api import async_register_websocket_api

_LOGGER = logging.getLogger(__name__)

PLATFORMS = [Platform.SENSOR, Platform.BUTTON, Platform.NUMBER, Platform.BINARY_SENSOR]

# Configuration uniquement via l'interface (pas de YAML)
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Configure l'intégration Piscinexa."""
    hass.data.setdefault(DOMAIN, {})
    async_setup_services(hass)
    async_register_websocket_api(hass)

    lang = hass.config.language
    translation_file = os.path.join(os.path.dirname(__file__), "messages", f"{lang}.json")
    if not os.path.exists(translation_file):
        translation_file = os.path.join(os.path.dirname(__file__), "messages", "en.json")
        _LOGGER.warning("Fichier de traduction pour la langue %s non trouvé, utilisation de en.json", lang)

    try:
        def read_file(file_path):
            with open(file_path, encoding="utf-8") as handle:
                return json.load(handle)

        translations = await hass.loop.run_in_executor(None, read_file, translation_file)
        hass.data[DOMAIN]["translations"] = translations
    except Exception as err:  # noqa: BLE001
        _LOGGER.error("Échec du chargement des traductions depuis %s: %s", translation_file, err)
        hass.data[DOMAIN]["translations"] = {}

    # Entités input_number / input_select historiques (tableaux de bord YAML).
    # Elles ne survivent pas à un redémarrage : les number Piscinexa et le Store
    # sont désormais la source persistante.
    input_numbers = [
        ("input_number.piscine_ph_current", {"name": "pH Actuel Piscine", "min": 0, "max": 14, "step": 0.1, "initial": 7.0}),
        ("input_number.piscine_ph_target", {"name": "pH Cible Piscine", "min": 0, "max": 14, "step": 0.1, "initial": 7.4}),
        ("input_number.piscine_chlore_current", {"name": "Chlore Actuel Piscine", "min": 0, "max": 10, "step": 0.1, "unit_of_measurement": "mg/L", "initial": 1.0}),
        ("input_number.piscine_chlore_target", {"name": "Chlore Cible Piscine", "min": 0, "max": 10, "step": 0.1, "unit_of_measurement": "mg/L", "initial": 2.0}),
        ("input_number.spa_ph_current", {"name": "pH Actuel Spa", "min": 0, "max": 14, "step": 0.1, "initial": 7.0}),
        ("input_number.spa_ph_target", {"name": "pH Cible Spa", "min": 0, "max": 14, "step": 0.1, "initial": 7.4}),
        ("input_number.spa_chlore_current", {"name": "Chlore Actuel Spa", "min": 0, "max": 10, "step": 0.1, "unit_of_measurement": "mg/L", "initial": 1.0}),
        ("input_number.spa_chlore_target", {"name": "Chlore Cible Spa", "min": 0, "max": 10, "step": 0.1, "unit_of_measurement": "mg/L", "initial": 2.0}),
        ("input_number.piscine_test_ph_current", {"name": "pH Actuel Piscine Test", "min": 0, "max": 14, "step": 0.1, "initial": 7.0}),
        ("input_number.piscine_test_ph_target", {"name": "pH Cible Piscine Test", "min": 0, "max": 14, "step": 0.1, "initial": 7.4}),
        ("input_number.piscine_test_chlore_current", {"name": "Chlore Actuel Piscine Test", "min": 0, "max": 10, "step": 0.1, "unit_of_measurement": "mg/L", "initial": 1.0}),
        ("input_number.piscine_test_chlore_target", {"name": "Chlore Cible Piscine Test", "min": 0, "max": 10, "step": 0.1, "unit_of_measurement": "mg/L", "initial": 2.0}),
    ]
    input_selects = [
        ("input_select.piscine_ph_plus_treatment", ["Liquide", "Poudre"]),
        ("input_select.piscine_ph_minus_treatment", ["Liquide", "Poudre"]),
        ("input_select.piscine_chlore_treatment", ["Liquide", "Pastille lente", "Chlore choc (poudre)"]),
        ("input_select.spa_ph_plus_treatment", ["Liquide", "Poudre"]),
        ("input_select.spa_ph_minus_treatment", ["Liquide", "Poudre"]),
        ("input_select.spa_chlore_treatment", ["Liquide", "Pastille lente", "Chlore choc (poudre)"]),
        ("input_select.piscine_test_ph_plus_treatment", ["Liquide", "Poudre"]),
        ("input_select.piscine_test_ph_minus_treatment", ["Liquide", "Poudre"]),
        ("input_select.piscine_test_chlore_treatment", ["Liquide", "Pastille lente", "Chlore choc (poudre)"]),
    ]

    for entity_id, attributes in input_numbers:
        if not hass.states.get(entity_id):
            hass.states.async_set(entity_id, attributes.get("initial", 0), attributes)

    for entity_id, options in input_selects:
        if not hass.states.get(entity_id):
            hass.states.async_set(entity_id, options[0], {
                "options": options,
                "name": entity_id.split(".")[1].replace("_", " ").title(),
            })

    return True


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Réagit aux changements d'options (cibles ou capteurs)."""
    bucket = hass.data.setdefault(DOMAIN, {}).setdefault(entry.entry_id, {})
    if bucket.pop("_skip_reload", False):
        runtime = get_runtime(hass, entry)
        runtime.sync_from_entry()
        await runtime.async_save()
        runtime.async_notify()
        return
    snapshot = bucket.get("_config_snapshot") or {}
    current = {**entry.data, **entry.options}
    if any(snapshot.get(key) != current.get(key) for key in RELOAD_OPTION_KEYS):
        await hass.config_entries.async_reload(entry.entry_id)
        return
    runtime = get_runtime(hass, entry)
    runtime.sync_from_entry()
    await runtime.async_save()
    runtime.async_notify()
    bucket["_config_snapshot"] = current


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Configure une entrée Piscinexa."""
    hass.data.setdefault(DOMAIN, {})
    runtime = PiscinexaRuntime(hass, entry)
    hass.data[DOMAIN][entry.entry_id] = {
        "temperature": entry.data.get("temperature", 20.0),
        "runtime": runtime,
        "_config_snapshot": {**entry.data, **entry.options},
    }
    await runtime.async_load()

    try:
        await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    except Exception as err:  # noqa: BLE001
        _LOGGER.error(
            hass.data[DOMAIN]["translations"].get(
                "platform_load_error",
                f"Error loading the Piscinexa platform: {err}",
            )
        )
        return False

    entry.async_on_unload(entry.add_update_listener(_async_update_listener))

    try:
        if not hass.data[DOMAIN].get("_frontend_registered"):
            await JSModuleRegistration(hass).async_register()
            hass.data[DOMAIN]["_frontend_registered"] = True
        await async_sync_panel(hass, including_entry=entry)
    except Exception:  # noqa: BLE001
        _LOGGER.exception("Frontend Piscinexa indisponible (entités inchangées)")
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Décharge une entrée Piscinexa."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        runtime = hass.data.get(DOMAIN, {}).get(entry.entry_id, {}).get("runtime")
        if runtime is not None:
            await runtime.async_save()
        hass.data[DOMAIN].pop(entry.entry_id, None)
        await async_sync_panel(hass, excluding_entry_id=entry.entry_id)
    return unload_ok
