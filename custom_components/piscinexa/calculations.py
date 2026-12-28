"""Calculs purs Piscinexa (volume, doses, filtration, alertes).

Les formules reprennent celles de la version 1.1.0 afin que les tests
puissent les vérifier sans Home Assistant.
"""
from __future__ import annotations

from .const import (
    CHLORINE_MAX,
    CHLORINE_MIN,
    DEFAULT_VOLUME,
    PH_MAX,
    PH_MIN,
    PI,
    POOL_TYPE_ROUND,
    POOL_TYPE_SQUARE,
)


def safe_float(value, default: float) -> float:
    """Convertit une valeur en float, sinon renvoie le défaut."""
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def pool_volume(
    pool_type: str | None,
    *,
    depth: float | None = None,
    length: float | None = None,
    width: float | None = None,
    diameter: float | None = None,
) -> float:
    """Volume d'eau en m³. Repli 30 m³ si le type est invalide."""
    if pool_type not in (POOL_TYPE_SQUARE, POOL_TYPE_ROUND):
        return DEFAULT_VOLUME
    depth_val = safe_float(depth, 1.5)
    if pool_type == POOL_TYPE_SQUARE:
        volume = safe_float(length, 5.0) * safe_float(width, 4.0) * depth_val
    else:
        radius = safe_float(diameter, 4.0) / 2
        volume = PI * radius * radius * depth_val
    return round(volume, 2)


def recommended_filtration_hours(temperature: float | None) -> float | None:
    """Temps de filtration recommandé : température / 2, arrondi à 0,1 h."""
    if temperature is None:
        return None
    try:
        return round(float(temperature) / 2, 1)
    except (TypeError, ValueError):
        return None


def ph_dose(ph_current: float, ph_target: float, volume: float, treatment: str, *, raise_ph: bool) -> float:
    """Dose pH+ ou pH- : 0,012 L/m³ (liquide) ou 1,2 g/m³ (granulés) par point de pH."""
    if raise_ph:
        if ph_current >= ph_target:
            return 0.0
        difference = ph_target - ph_current
    else:
        if ph_current <= ph_target:
            return 0.0
        difference = ph_current - ph_target
    factor = 0.012 if treatment == "Liquide" else 1.2
    return round(difference * volume * factor, 2)


def chlorine_dose(chlore_current: float, chlore_target: float, volume: float, treatment: str) -> float:
    """Dose de chlore. 0 si le chlore est déjà au niveau ou au-dessus de la cible."""
    difference = chlore_target - chlore_current
    if treatment == "Pastille lente":
        dose = (difference * volume) / 20
    else:
        dose = difference * volume * 10
    if dose <= 0:
        return 0.0
    return round(dose, 2)


def chlorine_dose_unit(treatment: str) -> str:
    """Unité de la dose de chlore selon la forme du produit."""
    if treatment == "Pastille lente":
        return "unités"
    return "g"


def ph_dose_unit(treatment: str) -> str:
    """Unité de la dose pH selon la forme du produit."""
    return "L" if treatment == "Liquide" else "g"


def apply_treatment_value(
    *,
    current: float,
    volume: float,
    treatment_type: str,
    treatment_form: str,
    quantity: float,
) -> float:
    """Estime le nouveau pH ou chlore après un ajout (formules historiques)."""
    liquid = treatment_form.casefold() == "liquide"
    if treatment_type == "Chlore":
        divisor = 0.5 if treatment_form.casefold() == "pastille lente" else 10
        return max(current + quantity / (volume * divisor), 0.0)
    change = quantity / (volume * (10 if liquid else 100))
    new_value = current + change if treatment_type == "pH+" else current - change
    return min(max(new_value, 0.0), 14.0)


def ph_out_of_range(ph: float | None) -> bool:
    """True si le pH est hors de la plage 7,2–7,6."""
    if ph is None:
        return False
    return ph < PH_MIN or ph > PH_MAX


def chlorine_out_of_range(chlorine: float | None) -> bool:
    """True si le chlore est hors de la plage 1,0–3,0 mg/L."""
    if chlorine is None:
        return False
    return chlorine < CHLORINE_MIN or chlorine > CHLORINE_MAX


def filtration_incomplete(done: float | None, recommended: float | None) -> bool:
    """True si la filtration du jour n'atteint pas le temps recommandé."""
    if done is None or recommended is None:
        return False
    return done + 1e-9 < recommended
