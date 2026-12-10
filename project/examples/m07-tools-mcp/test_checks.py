"""Lab 5.4: Prüfschichten aus Lab 5.2 als Tests (deterministisch, ohne LLM). Start: pytest -q test_checks.py"""

from checks import limit_errors, plausibility
from simulate import simulate_range

OK = {"takeoff_mass_kg": 5.8, "route_length_km": 12, "altitude_m": 80, "wind_ms": 6,
      "temperature_c": 14, "battery_soc_pct": 100, "cruise_speed_ms": 12}


def test_gueltige_mission_hat_keine_fehler():
    assert limit_errors(OK) == []
    assert plausibility(OK, simulate_range(**OK)) == []


def test_negative_masse_verletzt_grenze():
    assert limit_errors({**OK, "takeoff_mass_kg": -5.2})


def test_wind_ueber_limit():
    assert limit_errors({**OK, "wind_ms": 14})


def test_gegenwind_zu_stark_fuer_reisegeschwindigkeit():
    params = {**OK, "wind_ms": 11, "cruise_speed_ms": 7}
    assert plausibility(params, simulate_range(**params))
