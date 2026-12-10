"""Tests für mission_energy_wh (Lab 3.2, vom Skill test-writer VOR der Implementierung geschrieben)."""

import csv

import pytest

from kestrel.settings import DATA_DIR
from simulate import mission_energy_wh

with open(DATA_DIR / "energy_reference.csv", encoding="utf-8") as f:
    REFERENCE = list(csv.DictReader(f))  # von Hand gerechnete Werte


@pytest.mark.parametrize("row", REFERENCE, ids=[r["id"] for r in REFERENCE])
def test_referenzwerte(row):
    result = mission_energy_wh(float(row["takeoff_mass_kg"]), float(row["route_length_km"]),
                               float(row["wind_ms"]), float(row["cruise_speed_ms"]))
    assert result == pytest.approx(float(row["expected_energy_wh"]), abs=0.1)


@pytest.mark.parametrize("mass, km, speed", [(0, 10, 12), (-5.2, 10, 12), (5.0, -1, 12), (5.0, 10, 0)])
def test_grenzfaelle(mass, km, speed):
    with pytest.raises(ValueError):
        mission_energy_wh(mass, km, 0, speed)


def test_mehr_masse_braucht_mehr_energie():
    assert mission_energy_wh(6.0, 10, 0) > mission_energy_wh(5.0, 10, 0)


def test_mehr_wind_braucht_mehr_energie():
    assert mission_energy_wh(5.0, 10, 8) > mission_energy_wh(5.0, 10, 2)
