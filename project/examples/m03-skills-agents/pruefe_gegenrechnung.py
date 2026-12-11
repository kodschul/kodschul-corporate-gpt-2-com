"""Vergleicht die unabhängige Gegenrechnung des Agenten rechenpruefer mit jedem simulate*.py im Arbeitsordner.

Start im Arbeitsordner:  python pruefe_gegenrechnung.py
"""

import importlib
import random
import sys
from pathlib import Path

from kestrel.settings import load_data

from gegenrechnung import energie_wh  # vom Agenten aus der Doku geschrieben, ohne den Code zu kennen

example = energie_wh(5.0, 10, 0, 12)
print(f"Rechenbeispiel der Doku: {example:.1f} Wh, Soll 143.8 Wh")
if abs(example - 143.8) > 0.1:
    sys.exit("ERGEBNIS: Gegenrechnung fehlerhaft, zuerst gegenrechnung.py korrigieren")

limits = load_data("limits.yaml")["params"]
names = ["takeoff_mass_kg", "route_length_km", "wind_ms", "cruise_speed_ms"]
random.seed(1)  # gleiche Fälle bei jedem Lauf
cases = [(5.8, 12, 6, 12)] + [tuple(round(random.uniform(limits[n]["min"], limits[n]["max"]), 1) for n in names) for _ in range(199)]

print(f"{len(cases)} Missionen innerhalb der Grenzwerte, erlaubte Abweichung 0,1 Wh")
failed = []
for path in sorted(Path(".").glob("simulate*.py")):
    tool = importlib.import_module(path.stem).mission_energy_wh
    wrong = [case for case in cases if abs(energie_wh(*case) - tool(*case)) > 0.1]
    print(f"{path.name}: {'NICHT BESTÄTIGT' if wrong else 'bestätigt'}, {len(wrong)} Abweichungen")
    if wrong:
        failed.append(path.name)
        mass, route, wind, speed = wrong[0]
        print(f"   z. B. {mass} kg, {route} km, Wind {wind} m/s, {speed} m/s: "
              f"Gegenrechnung {energie_wh(*wrong[0]):.1f} Wh, Tool {tool(*wrong[0]):.1f} Wh")
print(f"ERGEBNIS: Fehler in {', '.join(failed)}, nicht freigeben" if failed else "ERGEBNIS: alle geprüften Dateien bestätigt")
