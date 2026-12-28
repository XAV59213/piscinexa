"""Constantes pour l'intégration Piscinexa."""

DOMAIN = "piscinexa"

# Version de l'intégration
VERSION = "1.2.0"

# Frontend : cartes Lovelace et panneau latéral
# Distinct du chemin du panneau (/piscinexa) : un chemin statique identique
# ferait répondre 403 au rechargement de la page du panneau.
URL_BASE = "/piscinexa_static"
CARD_FILENAME = "piscinexa-card.js"
STATIC_CARD_PATH = f"{URL_BASE}/{CARD_FILENAME}"
PANEL_FILENAME = "piscinexa-panel.js"
PANEL_URL_PATH = "piscinexa"
PANEL_COMPONENT_NAME = "piscinexa-panel"
PANEL_ICON = "mdi:pool"
PANEL_TITLE = "Piscinexa"

# Types de piscine
POOL_TYPE_SQUARE = "square"
POOL_TYPE_ROUND = "round"

# Constantes mathématiques
PI = 3.141592653589793

# Unités de mesure
UNIT_CUBIC_METERS = "m³"
UNIT_HOURS = "h"
UNIT_LITERS = "L"
UNIT_GRAMS = "g"
UNIT_MG_PER_LITER = "mg/L"
UNIT_KWH = "kWh"

# Clés de configuration
CONF_POOL_TYPE = "pool_type"
CONF_LENGTH = "length"
CONF_WIDTH = "width"
CONF_DEPTH = "depth"
CONF_DIAMETER = "diameter"
CONF_PH_TARGET = "ph_target"
CONF_CHLORE_TARGET = "chlore_target"

# Valeurs par défaut
DEFAULT_PH_CURRENT = 7.0
DEFAULT_PH_TARGET = 7.4
DEFAULT_CHLORE_CURRENT = 1.0
DEFAULT_CHLORE_TARGET = 2.0
DEFAULT_TEMPERATURE = 20.0
DEFAULT_VOLUME = 30.0

# Plages d'alerte (identiques à l'état global historique)
PH_MIN = 7.2
PH_MAX = 7.6
CHLORINE_MIN = 1.0
CHLORINE_MAX = 3.0

# Heure locale à partir de laquelle une filtration incomplète devient un problème
FILTRATION_ALERT_HOUR = 20

# Persistance
STORAGE_VERSION = 1

# Clés dont le changement d'options nécessite un rechargement de l'entrée
RELOAD_OPTION_KEYS = (
    "ph_sensor",
    "chlore_sensor",
    "temperature_sensor",
    "power_sensor_entity_id",
    "pool_type",
    "length",
    "width",
    "depth",
    "diameter",
)
