# Starter Lab 7.1 – kopieren nach: playground/agent_loop.py
"""Lab 7.1: Dieselben drei Anfragen fest (pipeline.py) und agentisch (Modell wählt Werkzeuge) lösen und vergleichen.

Start:  python agent_loop.py
"""

import json

from kestrel.llm import TOTAL, chat
from kestrel.settings import load_data
from pipeline import run
from tools import FUNCTIONS, TOOLS

SYSTEM = ("Du planst Missionen für die Vermessungsdrohne KX-4 mit den Werkzeugen. Rechne nie selbst. "
          "Fehlt eine Pflichtangabe (z. B. Wind), frage nach statt zu raten. Prüfe immer erst die Grenzwerte. "
          "Unter 0 °C schlage in der Doku nach.")


def run_agent(request: str, max_steps: int = 6) -> tuple[str, list[str], int, float]:
    """Tool-Calling-Schleife: Modell fragen -> Werkzeug ausführen -> Ergebnis zurückgeben -> bis Antwort."""
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": request}]
    log, tokens, seconds = [], 0, 0.0
    for _ in range(max_steps):  # Abbruch nach max_steps: der Agent darf nicht endlos laufen
        reply = chat(messages, "cloud", tools=TOOLS, temperature=0)
        tokens += reply.prompt_tokens + reply.completion_tokens
        seconds += reply.seconds
        if not reply.tool_calls:
            return reply.text, log, tokens, seconds
        messages.append({"role": "assistant", "content": reply.text, "tool_calls": [
            {"id": c.id, "type": "function", "function": {"name": c.function.name, "arguments": c.function.arguments}}
            for c in reply.tool_calls]})
        for call in reply.tool_calls:
            args = json.loads(call.function.arguments)
            # TODO(Aufgabe 2, Handout Lab 7.1): Werkzeug über FUNCTIONS ausführen, seinen Namen an log anhängen
            #   und das Ergebnis als JSON in einer Nachricht mit Rolle "tool" zurückgeben (3 Zeilen;
            #   sie ersetzen die Platzhalter-Zeile darunter, die tool_call_id bleibt call.id)
            messages.append({"role": "tool", "tool_call_id": call.id, "content": "TODO: Werkzeug noch nicht ausgeführt"})
    return "Abbruch: zu viele Schritte", log, tokens, seconds


if __name__ == "__main__":
    missions = {m["id"]: m for m in load_data("missions.yaml")["missions"]}
    expected = {"N1": "ok", "F6": "abgelehnt", "N3": "ok"}  # N1 Standard, F6 unvollständig, N3 ungewöhnlich
    for mid, goal in expected.items():
        TOTAL.update(tokens=0, seconds=0.0)  # Zähler für die feste Pipeline zurücksetzen
        fixed = run(missions[mid]["anfrage"])
        fixed_tokens, fixed_seconds = TOTAL["tokens"], TOTAL["seconds"]
        text, log, tokens, seconds = run_agent(missions[mid]["anfrage"])
        steps = ("extrahieren -> prüfen -> simulieren -> Bericht" if fixed["status"] == "ok"
                 else f"extrahieren -> prüfen -> abgelehnt ({fixed['errors'][0].split(':')[0]})")
        agent_status = "ok" if text.startswith("Mission durchführbar") or "durchführbar" in text and "nicht" not in text else "abgelehnt"
        print(f"== {mid} ({missions[mid]['titel']}), erwartet: {goal}")
        print(f"   fest:      {fixed['status']:<9} {'richtig' if fixed['status'] == goal else 'FALSCH'} · {fixed_tokens} Tokens · "
              f"{fixed_seconds:.1f} s · Schritte: {steps}")
        print(f"   agentisch: {agent_status:<9} {'richtig' if agent_status == goal else 'FALSCH'} · {tokens} Tokens · "
              f"{seconds:.1f} s · Werkzeuge: {' -> '.join(log) or 'keine'}")
        print(f"   Antwort:   {text}\n")
