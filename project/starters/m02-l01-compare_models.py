# Starter Lab 2.1 – kopieren nach: playground/compare_models.py
"""Lab 2.1: Vier Modelle, zwei Aufgaben, eine Vergleichstabelle.

Start:  python compare_models.py                 (2 lokale + 2 Cloud-Modelle)
        python compare_models.py --open-weight   (große Open-Weight-Modelle über OpenRouter)
"""

import json
import sys

from kestrel.llm import chat
from kestrel.settings import env

# Aufgabe A: Parameter aus einer Anfrage in Kestrel-Kürzeln lesen
EXTRACT = "Lies die Missionsparameter aus der Anfrage. Antworte nur mit JSON mit den Feldern takeoff_mass_kg, route_length_km, altitude_m, wind_ms, temperature_c, battery_soc_pct, cruise_speed_ms."
REQUEST = "Auftrag Deich Süd: SM 5,4 | RL 8 | FH 100 | WG 4 | TA 9 | SOC 90"
EXPECTED = {"takeoff_mass_kg": 5.4, "route_length_km": 8, "altitude_m": 100, "wind_ms": 4, "temperature_c": 9, "battery_soc_pct": 90, "cruise_speed_ms": 12}
# Aufgabe B: Handbuchfrage, der passende Abschnitt wird mitgeschickt
QUESTION = ("Bis zu welcher Windgeschwindigkeit darf die KX-4 eingesetzt werden? Handbuch 3.2: Die KX-4 darf bis zu einer "
            "Windgeschwindigkeit von 12 m/s eingesetzt werden, Böen eingeschlossen. Zusätzlich muss der Wind unter 75 % der Reisegeschwindigkeit liegen.")


def correct_fields(text: str) -> int:
    """Wie viele der 7 Felder stimmen? JSON auch aus ```json ...``` herauslesen."""
    try:
        data = json.loads(text[text.find("{"): text.rfind("}") + 1])
    except ValueError:
        return 0
    return sum(1 for key, value in EXPECTED.items() if data.get(key) == value)


runs = [("local", None), ("judge_local", None)]  # TODO(Aufgabe 2): ("cloud_small", None) und ("cloud", None) ergänzen
if "--open-weight" in sys.argv:  # z. B. GPT-OSS, Gemma 3, Granite 4 in voller Größe
    runs = [("cloud", model) for model in env("CLOUD_MODELS_OPEN_WEIGHT").split(",")]

print(f"{'Modell':<32} {'Felder':>6} {'Antwort':>8} {'Latenz':>8} {'Tokens/s':>9}")
for endpoint, model in runs:
    a = chat([{"role": "system", "content": EXTRACT}, {"role": "user", "content": REQUEST}], endpoint, model=model, temperature=0)
    b = chat([{"role": "user", "content": QUESTION}], endpoint, model=model, temperature=0)
    seconds = a.seconds + b.seconds
    tokens_per_s = 0.0  # TODO(Aufgabe 3): Ausgabe-Tokens (a und b) geteilt durch seconds
    answer_ok = "12 m/s" in b.text  # einfache Stichwortprüfung
    print(f"{a.model:<32} {correct_fields(a.text):>4}/7 {('ja' if answer_ok else 'nein'):>8} {seconds:>7.1f}s {tokens_per_s:>9.1f}")
