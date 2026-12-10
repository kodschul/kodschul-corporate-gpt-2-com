"""Erzeugt finetune/dataset.jsonl: 150 Chat-Beispiele für die Parameter-Extraktion mit Kestrel-Kürzeln.

Start (im Projektordner):  python finetune/make_dataset.py
Fester Zufallsstartwert: Jeder Lauf erzeugt dieselbe Datei.
"""

import json
import random
from pathlib import Path

# Identisch mit EXTRACT in checks.py (Lab 5.2), damit das feingetunte Modell denselben Prompt bekommt
SYSTEM = ("Lies die Missionsparameter aus der Anfrage. Übernimm Zahlen und Einheiten genau wie im Text. "
          "Fehlt eine Angabe, setze null. Fehlt die Reisegeschwindigkeit, setze 12.")
PLACES = ["Baufeld West", "Deich Nord", "Brücke B12", "Halle 4", "Steinbruch Süd", "Trasse 3", "Acker 7", "Dach Werk 2",
          "Windpark Ost", "Kiesgrube", "Hafenkante", "Bahndamm", "Solarpark", "Klärwerk", "Parkhaus", "Uferweg"]
random.seed(42)


def comma(x: float) -> str:
    """Deutsche Schreibweise: 5.4 -> '5,4'."""
    return f"{x:g}".replace(".", ",")


def example() -> dict:
    p = {"takeoff_mass_kg": round(random.uniform(3.8, 6.5), 1), "route_length_km": random.randint(1, 28),
         "altitude_m": random.choice([30, 40, 50, 60, 80, 90, 100, 110, 120]), "wind_ms": random.randint(0, 12),
         "temperature_c": random.randint(-10, 35), "battery_soc_pct": random.choice([40, 60, 75, 80, 90, 95, 100]),
         "cruise_speed_ms": random.choice([12, 12, 12, 10, 14])}
    place = random.choice(PLACES)
    style = random.random()
    if style < 0.6:  # Kestrel-Kürzel, Einheiten fest
        parts = [f"SM {comma(p['takeoff_mass_kg'])}", f"RL {p['route_length_km']}", f"FH {p['altitude_m']}",
                 f"WG {p['wind_ms']}", f"TA {p['temperature_c']}", f"SOC {p['battery_soc_pct']}"]
        if p["cruise_speed_ms"] != 12:
            parts.append(f"VR {p['cruise_speed_ms']}")
        random.shuffle(parts)
        text = f"Auftrag {place}: " + random.choice([" | ", ", ", "; ", " "]).join(parts)
    else:  # Alltagssprache
        speed = f", Reisegeschwindigkeit {p['cruise_speed_ms']} m/s" if p["cruise_speed_ms"] != 12 else ""
        text = (f"Flug {place}: Startmasse {comma(p['takeoff_mass_kg'])} kg, Strecke {p['route_length_km']} km, "
                f"Flughöhe {p['altitude_m']} m, Wind {p['wind_ms']} m/s, {p['temperature_c']} °C, Akku {p['battery_soc_pct']} %{speed}.")
    if random.random() < 0.1:  # manchmal fehlt der Wind -> null
        text = text.replace(f"WG {p['wind_ms']}", "").replace(f"Wind {p['wind_ms']} m/s, ", "")
        p["wind_ms"] = None
    return {"messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": text},
                         {"role": "assistant", "content": json.dumps(p)}]}


out = Path(__file__).parent / "dataset.jsonl"
with open(out, "w", encoding="utf-8") as f:
    for _ in range(150):
        f.write(json.dumps(example(), ensure_ascii=False) + "\n")
print(f"{out} geschrieben: 150 Beispiele")
