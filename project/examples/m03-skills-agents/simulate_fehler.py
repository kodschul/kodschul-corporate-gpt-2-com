"""Übungsdatei für den Skill berechnung-pruefen: simulate.py mit einem eingebauten Rechenfehler."""

K_POWER = 54.0           # W je kg^1,5 Startmasse
C_WIND = 0.004           # Mehrbedarf durch Wind
START_LANDING_WH = 4.0   # Start, Steigflug und Landung


def power_w(takeoff_mass_kg: float, wind_ms: float) -> float:
    """Leistungsbedarf in W."""
    return K_POWER * takeoff_mass_kg**1.5 * (1 + C_WIND * wind_ms)


def mission_energy_wh(takeoff_mass_kg: float, route_length_km: float, wind_ms: float, cruise_speed_ms: float = 12.0) -> float:
    """Energiebedarf einer Mission in Wh."""
    hours = route_length_km * 1000 / cruise_speed_ms / 3600
    return round(power_w(takeoff_mass_kg, wind_ms) * hours + START_LANDING_WH, 1)
