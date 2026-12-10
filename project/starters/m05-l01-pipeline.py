# Starter Lab 5.1 – kopieren nach: playground/pipeline.py
"""Lab 5.1: Missions-Toolchain als fester Workflow.

    Anfrage -> Parameter extrahieren (LLM) -> prüfen (Code, ab Lab 5.2) -> simulieren (Code) -> Bericht (LLM)

Start:  python pipeline.py        (alle 11 Anfragen aus data/missions.yaml)
        python pipeline.py N1     (nur eine Anfrage)
"""

import json
import sys

from kestrel.llm import chat
from kestrel.settings import load_data
from simulate import simulate_range

try:
    import checks  # Prüfschicht aus Lab 5.2; fehlt die Datei, läuft die Pipeline ungeprüft
except ImportError:
    checks = None

EXTRACT = ("Lies die Missionsparameter aus der Anfrage. Antworte nur mit JSON mit den Feldern "
           "takeoff_mass_kg, route_length_km, altitude_m, wind_ms, temperature_c, battery_soc_pct, cruise_speed_ms.")
REPORT = "Schreibe einen Missionsbericht in zwei Sätzen aus Parametern und Rechenergebnis."


def extract(request: str, endpoint: str = "cloud") -> dict:
    """Ungeprüfte Extraktion: JSON aus der Antwort herausschneiden."""
    text = chat([{"role": "system", "content": EXTRACT}, {"role": "user", "content": request}], endpoint, temperature=0).text
    return json.loads(text[text.find("{"): text.rfind("}") + 1])


def run(request: str, endpoint: str = "cloud") -> dict:
    """Eine Anfrage durch die Toolchain schicken. status: ok | abgelehnt."""
    if checks:
        params, errors = checks.extract_and_check(request, endpoint)
    else:
        params, errors = extract(request, endpoint), []
    if errors:
        return {"status": "abgelehnt", "errors": errors, "params": params}
    try:
        result = simulate_range(**params)
    except (TypeError, ZeroDivisionError) as error:  # ohne Prüfung kann die Rechnung abstürzen
        return {"status": "abgelehnt", "errors": [f"simulation abgestürzt: {error}"], "params": params}
    if checks:
        errors = checks.plausibility(params, result)
        if errors:
            return {"status": "abgelehnt", "errors": errors, "params": params}
    report = chat([{"role": "system", "content": REPORT},
                   {"role": "user", "content": json.dumps({"params": params, "result": result})}], endpoint)
    return {"status": "ok", "params": params, "result": result, "report": report.text}


if __name__ == "__main__":
    missions = [m for m in load_data("missions.yaml")["missions"] if len(sys.argv) < 2 or m["id"] in sys.argv[1:]]
    print("Prüfschicht:", "checks.py aktiv" if checks else "keine (checks.py fehlt)")
    slipped = 0
    for m in missions:
        out = run(m["anfrage"])
        if out["status"] == "ok":
            line = f"ok         Flugzeit {out['result']['flight_time_min']} min, Reichweite {out['result']['range_km']} km"
        else:
            line = "abgelehnt  " + out["errors"][0]
        # TODO(Aufgabe 3): Ist m["typ"] == "fehler" und out["status"] == "ok", slipped um 1 erhöhen
        #   und an line "   <- DURCHGERUTSCHT (" + m["fehlerart"] + ")" anhängen
        print(f"{m['id']}  {line}")
    errors_total = sum(1 for m in missions if m["typ"] == "fehler")
    print(f"\n{slipped} von {errors_total} fehlerhaften Anfragen durchgerutscht")
