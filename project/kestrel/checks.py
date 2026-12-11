"""Lab 5.2: Prüfschichten im Code. Schema und Grenzen (Pydantic), Plausibilität, Wiederholung bei Formatfehlern.

Start:  python checks.py   (prüft die Beispiel-Parameter von Anfrage N1 und F1)
"""

import json

from pydantic import BaseModel, Field, ValidationError

from kestrel.llm import chat
from kestrel.settings import load_data
from .simulate import simulate_range

# Grenzwerte aus der Datei, nicht aus dem Prompt
LIMITS = load_data("limits.yaml")
P = LIMITS["params"]


class MissionParams(BaseModel):
    """Schicht 1 und 2: Typen (float) und Wertebereiche (ge = mindestens, le = höchstens)."""
    takeoff_mass_kg: float = Field(
        ge=P["takeoff_mass_kg"]["min"], le=P["takeoff_mass_kg"]["max"])
    route_length_km: float = Field(
        ge=P["route_length_km"]["min"], le=P["route_length_km"]["max"])
    altitude_m: float = Field(
        ge=P["altitude_m"]["min"], le=P["altitude_m"]["max"])
    wind_ms: float = Field(ge=P["wind_ms"]["min"], le=P["wind_ms"]["max"])
    temperature_c: float = Field(
        ge=P["temperature_c"]["min"], le=P["temperature_c"]["max"])
    battery_soc_pct: float = Field(
        ge=P["battery_soc_pct"]["min"], le=P["battery_soc_pct"]["max"])
    cruise_speed_ms: float = Field(
        ge=P["cruise_speed_ms"]["min"], le=P["cruise_speed_ms"]["max"])


EXTRACT = ("Lies die Missionsparameter aus der Anfrage. Übernimm Zahlen und Einheiten genau wie im Text. "
           "Fehlt eine Angabe, setze null. Fehlt die Reisegeschwindigkeit, setze 12.")
# Strukturierte Ausgabe: Das Modell darf nur JSON in genau dieser Form liefern
SCHEMA = {"type": "json_schema", "json_schema": {"name": "mission", "strict": True, "schema": {
    "type": "object", "additionalProperties": False, "required": list(P),
    "properties": {name: {"type": ["number", "null"]} for name in P}}}}


def limit_errors(params: dict) -> list[str]:
    """Schicht 2: Grenzwerte prüfen. Leere Liste = alles zulässig."""
    try:
        MissionParams(**params)
        return []
    except ValidationError as error:
        return [f"grenzen: {P[e['loc'][0]]['label']} {e['input']} {P[e['loc'][0]]['unit']} außerhalb "
                f"{P[e['loc'][0]]['min']} bis {P[e['loc'][0]]['max']}" for e in error.errors()]


def extract_and_check(request: str, endpoint: str = "cloud", retries: int = 2) -> tuple[dict, list[str]]:
    """Parameter strukturiert extrahieren; bei kaputtem JSON bis zu 'retries'-mal neu fragen."""
    messages = [{"role": "system", "content": EXTRACT},
                {"role": "user", "content": request}]
    for _ in range(retries + 1):
        text = chat(messages, endpoint, temperature=0,
                    response_format=SCHEMA).text
        try:
            params = json.loads(text)
        except json.JSONDecodeError:  # Schicht 1: Format kaputt -> Fehler zurückgeben, neu fragen
            messages += [{"role": "assistant", "content": text}, {"role": "user",
                                                                  "content": "Das war kein gültiges JSON. Bitte nur das JSON."}]
            continue
        missing = [P[name]["label"] for name in P if params.get(name) is None]
        if missing:  # Schicht 1: Pflichtangabe fehlt -> ablehnen und die Angabe nennen, statt zu raten
            return params, [f"schema: Angabe fehlt: {', '.join(missing)}"]
        # Grenzverletzung: ablehnen, nicht vom Modell "korrigieren" lassen
        return params, limit_errors(params)
    return {}, ["schema: kein gültiges JSON nach mehreren Versuchen"]


def plausibility(params: dict, result: dict) -> list[str]:
    """Schicht 3: Zusammenhänge und Rechenergebnis gegen den Referenzlauf prüfen."""
    errors = []
    if params["wind_ms"] >= LIMITS["plausibility"]["max_wind_to_speed_ratio"] * params["cruise_speed_ms"]:
        errors.append(
            f"plausibilitaet: Wind {params['wind_ms']} m/s zu stark für {params['cruise_speed_ms']} m/s Reisegeschwindigkeit")
    if result["range_km"] < params["route_length_km"]:
        errors.append(
            f"plausibilitaet: Reichweite {result['range_km']} km reicht nicht für {params['route_length_km']} km")
    reference = simulate_range(3.8, 0, 20, 100)  # günstigster zulässiger Fall
    if result["flight_time_min"] > reference["flight_time_min"]:
        errors.append(
            "plausibilitaet: Flugzeit länger als im Referenzlauf, Eingabe oder Rechnung prüfen")
    return errors


if __name__ == "__main__":
    for mission in load_data("missions.yaml")["missions"][:4:3]:  # N1 und F1
        params, errors = extract_and_check(mission["anfrage"])
        print(mission["id"], params, "->",
              errors or "alle Prüfungen bestanden")
