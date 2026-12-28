"""Tests des calculs de dose, volume et alertes."""
from __future__ import annotations

from custom_components.piscinexa.calculations import (
    apply_treatment_value,
    chlorine_dose,
    chlorine_out_of_range,
    filtration_incomplete,
    ph_dose,
    ph_out_of_range,
    pool_volume,
    recommended_filtration_hours,
)


def test_square_volume() -> None:
    assert pool_volume("square", depth=1.5, length=5.0, width=4.0) == 30.0


def test_round_volume() -> None:
    volume = pool_volume("round", depth=1.5, diameter=4.0)
    assert volume == 18.85


def test_invalid_pool_type_falls_back() -> None:
    assert pool_volume("triangle", depth=1.5) == 30.0


def test_ph_plus_liquid_dose() -> None:
    # 0,4 point * 30 m³ * 0,012 = 0,144 → 0,14
    assert ph_dose(7.0, 7.4, 30.0, "Liquide", raise_ph=True) == 0.14


def test_ph_minus_granules_dose() -> None:
    # 0,4 * 30 * 1,2 = 14,4
    assert ph_dose(7.8, 7.4, 30.0, "Poudre", raise_ph=False) == 14.4


def test_ph_dose_zero_when_on_target() -> None:
    assert ph_dose(7.4, 7.4, 30.0, "Liquide", raise_ph=True) == 0.0
    assert ph_dose(7.4, 7.4, 30.0, "Liquide", raise_ph=False) == 0.0


def test_chlorine_shock_dose() -> None:
    # (2.0 - 1.0) * 30 * 10 = 300
    assert chlorine_dose(1.0, 2.0, 30.0, "Chlore choc (poudre)") == 300.0


def test_chlorine_tablet_dose() -> None:
    # (2.0 - 1.0) * 30 / 20 = 1.5
    assert chlorine_dose(1.0, 2.0, 30.0, "Pastille lente") == 1.5


def test_chlorine_dose_zero_when_high() -> None:
    assert chlorine_dose(2.5, 2.0, 30.0, "Liquide") == 0.0


def test_filtration_hours() -> None:
    assert recommended_filtration_hours(24.0) == 12.0


def test_apply_treatment_chlorine() -> None:
    # 30 g / (30 m³ * 10) = 0,1
    assert apply_treatment_value(
        current=1.0,
        volume=30.0,
        treatment_type="Chlore",
        treatment_form="Poudre",
        quantity=30.0,
    ) == 1.1


def test_apply_treatment_ph_plus_liquid() -> None:
    # 3 / (30 * 10) = 0,01
    value = apply_treatment_value(
        current=7.0,
        volume=30.0,
        treatment_type="pH+",
        treatment_form="Liquide",
        quantity=3.0,
    )
    assert round(value, 2) == 7.01


def test_alert_ranges() -> None:
    assert ph_out_of_range(7.0) is True
    assert ph_out_of_range(7.4) is False
    assert chlorine_out_of_range(0.5) is True
    assert chlorine_out_of_range(2.0) is False
    assert filtration_incomplete(4.0, 12.0) is True
    assert filtration_incomplete(12.0, 12.0) is False
