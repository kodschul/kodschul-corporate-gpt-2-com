# Starter Lab 7.1 – kopieren nach: playground/tools.py
"""Lab 7.1: Drei Werkzeuge für das Modell. Jedes Werkzeug = Python-Funktion + Beschreibung als JSON-Schema.

Das Modell ruft nichts selbst auf: Es liefert Name und Argumente, unser Code führt aus und prüft.
"""

from ask import search
from checks import limit_errors
from simulate import simulate_range as simulate


def search_docs(query: str) -> list[dict]:
    """Die 3 passendsten Abschnitte der Doku (nur Klassen oeffentlich und intern)."""
    return [{"quelle": f"{h['doc_id']} v{h['version']}", "text": h["text"]} for h in search(query, 3, "latest", "intern")]


def check_limits(**params: float) -> list[str]:
    """Grenzwerte prüfen (Code aus Lab 5.2). Leere Liste = alles zulässig."""
    return limit_errors(params)


def simulate_range(**params: float) -> dict:
    """Flugzeit und Reichweite berechnen (Simulationstool aus Lab 3.2)."""
    return simulate(**params)


FUNCTIONS = {"search_docs": search_docs, "check_limits": check_limits, "simulate_range": simulate_range}
MISSION = {"type": "object", "required": ["takeoff_mass_kg", "route_length_km", "altitude_m", "wind_ms", "temperature_c", "battery_soc_pct", "cruise_speed_ms"],
           "properties": {name: {"type": "number"} for name in ["takeoff_mass_kg", "route_length_km", "altitude_m", "wind_ms", "temperature_c", "battery_soc_pct", "cruise_speed_ms"]}}
TOOLS = [
    {"type": "function", "function": {"name": "search_docs", "description": "Durchsucht die KX-4-Doku. Für Fragen zu Regeln, Wartung, Kälte usw.",
                                      "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}}},
    {"type": "function", "function": {"name": "check_limits", "description": "Prüft Missionsparameter gegen die Grenzwerte. Leere Liste = zulässig.",
                                      "parameters": MISSION}},
    {"type": "function", "function": {"name": "simulate_range", "description": "Berechnet Flugzeit (min) und Reichweite (km) einer Mission.",
                                      "parameters": MISSION}},
]
