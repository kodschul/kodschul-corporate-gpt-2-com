# Starter Lab 3.2 – kopieren nach: playground/simulate.py
"""Simulationstool KX-4: Leistung, Flugzeit, Reichweite und Energiebedarf (Formeln: docs/simtool-doku.md).

Das Tool prüft keine Eingaben; das macht die Prüfschicht ab Lab 5.2.
"""

K_POWER = 54.0           # W je kg^1,5 Startmasse
C_WIND = 0.004           # Mehrbedarf durch Wind, quadratisch
BATTERY_WH = 360.0       # Nennenergie Akku KX-B360
RESERVE_WH = 72.0        # Pflichtreserve bei der Landung
COLD_FACTOR = 0.85       # nutzbare Energie unter 0 °C
START_LANDING_WH = 4.0   # Start, Steigflug und Landung


def power_w(takeoff_mass_kg: float, wind_ms: float) -> float:
    """Leistungsbedarf P = K × m^1,5 × (1 + C × Wind²)."""
    mass_15 = takeoff_mass_kg * abs(takeoff_mass_kg) ** 0.5  # m^1,5 (auch bei unsinniger negativer Masse ohne Absturz)
    return K_POWER * mass_15 * (1 + C_WIND * wind_ms**2)


def simulate_range(takeoff_mass_kg: float, wind_ms: float, temperature_c: float, battery_soc_pct: float,
                   cruise_speed_ms: float = 12.0, **_: float) -> dict:
    """Flugzeit (min) und Reichweite (km) bis zur Reserve."""
    usable_wh = BATTERY_WH * battery_soc_pct / 100 * (COLD_FACTOR if temperature_c < 0 else 1) - RESERVE_WH
    hours = usable_wh / power_w(takeoff_mass_kg, wind_ms)
    return {"power_w": round(power_w(takeoff_mass_kg, wind_ms), 1),
            "flight_time_min": round(hours * 60, 1),
            "range_km": round(hours * 3600 * cruise_speed_ms / 1000, 1)}


def mission_energy_wh(takeoff_mass_kg: float, route_length_km: float, wind_ms: float, cruise_speed_ms: float = 12.0) -> float:
    """Energiebedarf einer Mission in Wh (Lab 3.2, per TDD entstanden)."""
    # TODO(Aufgabe 4): erst Tests schreiben lassen (Skill test-writer), dann vom Agenten implementieren lassen.
    # Formel und Rechenbeispiel: docs/simtool-doku.md, Referenzwerte: data/energy_reference.csv
    raise NotImplementedError("mission_energy_wh ist noch nicht implementiert (TDD, Lab 3.2)")


if __name__ == "__main__":
    print("Referenzlauf (3,8 kg, kein Wind, 20 °C, Akku 100 %):", simulate_range(3.8, 0, 20, 100))
    try:
        print("Energiebedarf 5,0 kg, 10 km, kein Wind:", mission_energy_wh(5.0, 10, 0), "Wh")
    except NotImplementedError as todo:
        print("TODO:", todo)
