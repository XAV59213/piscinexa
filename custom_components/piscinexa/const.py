"""Constantes pour l'intégration Piscinexa."""

DOMAIN = "piscinexa"

# Version de l'intégration
VERSION = "1.1.0"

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

# Clés de configuration
CONF_POOL_TYPE = "pool_type"
CONF_LENGTH = "length"
CONF_WIDTH = "width"
CONF_DEPTH = "depth"
CONF_DIAMETER = "diameter"
