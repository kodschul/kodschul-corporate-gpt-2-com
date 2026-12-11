"""Missions-Check: prüft vor dem Start, ob eine Mission mit der KX-4 erlaubt ist (siehe spec.md)."""
import sys

import yaml


def check_mission(wind_ms, startmasse_kg, reise_ms=12):
    with open("grenzwerte.yaml", encoding="utf-8") as f:
        g = yaml.safe_load(f)
    if wind_ms > g["wind_max_ms"]:
        return f"Nicht erlaubt: Wind {wind_ms:g} m/s über dem Grenzwert {g['wind_max_ms']:g} m/s"
    if not g["startmasse_min_kg"] <= startmasse_kg <= g["startmasse_max_kg"]:
        return (f"Nicht erlaubt: Startmasse {startmasse_kg:g} kg außerhalb "
                f"{g['startmasse_min_kg']:g} bis {g['startmasse_max_kg']:g} kg")
    if not wind_ms < g["wind_anteil_max"] * reise_ms:  # Plausibilität: passen Wind und Tempo zusammen?
        return f"Nicht erlaubt: Wind {wind_ms:g} m/s zu stark für {reise_ms:g} m/s Reisegeschwindigkeit"
    return "Erlaubt"


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4):
        sys.exit("Aufruf: python mission_check.py <Wind in m/s> <Startmasse in kg> [Reisegeschwindigkeit in m/s]")
    print(check_mission(*map(float, sys.argv[1:])))
