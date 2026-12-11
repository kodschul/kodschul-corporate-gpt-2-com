"""Vergleicht mission_energy_wh() mit data/energy_reference.csv und prüft drei Zusammenhänge.

Start im Arbeitsordner:  python .opencode/skills/berechnung-pruefen/scripts/vergleiche.py simulate
"""

import csv
import importlib
import sys
from pathlib import Path

from kestrel.settings import DATA_DIR, DOCS_DIR

TOLERANCE_WH = 0.1  # wie in test_simulate.py

module = sys.argv[1] if len(sys.argv) > 1 else "simulate"
sys.path.insert(0, ".")  # Modul aus dem Arbeitsordner laden, nicht aus dem Skill-Ordner
energy = importlib.import_module(module).mission_energy_wh

errors = 0
print("Fall | Masse kg | Strecke km | Wind m/s | Tempo m/s | Soll Wh | Ist Wh | Abweichung | Ergebnis")
with open(DATA_DIR / "energy_reference.csv", encoding="utf-8") as file:
    for row in csv.DictReader(file):
        mass, route, wind, speed = (float(row[k]) for k in ("takeoff_mass_kg", "route_length_km", "wind_ms", "cruise_speed_ms"))
        expected, actual = float(row["expected_energy_wh"]), energy(mass, route, wind, speed)
        ok = abs(actual - expected) < TOLERANCE_WH + 1e-9
        errors += not ok
        print(f"{row['id']} | {mass:g} | {route:g} | {wind:g} | {speed:g} | {expected} | {actual} | {actual - expected:+.1f} Wh | {'ok' if ok else 'FALSCH'}")

base = energy(5, 10, 5, 12)
for text, ok in [("mehr Masse braucht mehr Energie", energy(6, 10, 5, 12) > base),
                 ("mehr Strecke braucht mehr Energie", energy(5, 12, 5, 12) > base),
                 ("mehr Wind braucht mehr Energie", energy(5, 10, 8, 12) > base)]:
    errors += not ok
    print(f"Zusammenhang: {text}: {'ok' if ok else 'FALSCH'}")

print(f"ERGEBNIS: {'alles in Ordnung' if errors == 0 else f'{errors} Prüfungen falsch'}")

if errors:  # Beweise gleich mitliefern: Das Modell soll vergleichen, nicht raten
    doc = (DOCS_DIR / "simtool-doku.md").read_text(encoding="utf-8")
    print("\n--- Formeln aus simtool-doku.md\n" + doc.split("## Formeln")[1].split("\n## ")[0].strip())
    print(f"\n--- Code {module}.py")
    for number, line in enumerate(Path(f"{module}.py").read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            print(f"{module}.py:{number}: {line}")
