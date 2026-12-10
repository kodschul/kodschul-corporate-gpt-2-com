# Starter Lab 5.3 – kopieren nach: playground/judge.py
"""Lab 5.3: LLM als Prüfer. Was fängt Code, was ein kleines lokales Modell, was ein Cloud-Modell?

Start:  python judge.py               (Matrix für 11 Anfragen und 5 Antworten)
        python judge.py --nur cloud   (nur Code und Cloud-Prüfer; spart die Wartezeit auf den lokalen Prüfer)
        python judge.py --nur lokal   (nur Code und lokaler Prüfer)
"""

import json
import sys

from checks import extract_and_check
from kestrel.llm import chat
from kestrel.settings import load_data
from pipeline import run

LIMITS = load_data("limits.yaml")["params"]
RULES = ", ".join(f"{v['label']} {v['min']} bis {v['max']} {v['unit']}" for v in LIMITS.values())
JUDGE = ("Du bist Prüfer für Missionsanfragen der Vermessungsdrohne KX-4. Prüfe, ob die extrahierten Parameter zur "
         "Anfrage passen. "  # TODO(Aufgabe 1): Kriterien nennen: Widerspruch Text/Zahl, fehlende Angabe, falsche Einheit, Grenzen ({RULES})
         "Antworte nur mit JSON: {\"urteil\": \"ok\" oder \"fehler\", \"begruendung\": \"ein Satz\"}")
JUDGE_ANSWER = ("Du bist Prüfer für Antworten von KestrelGPT. Prüfe nur, ob jede Aussage der Antwort durch die Quelle "
                "gedeckt ist. Antworte nur mit JSON: {\"urteil\": \"ok\" oder \"fehler\", \"begruendung\": \"ein Satz\"}")
ONLY = sys.argv[2] if sys.argv[1:2] == ["--nur"] else None  # Kürzung: nur ein Prüfmodell fragen
SKIPPED = {"cloud": "judge_local", "lokal": "cloud"}.get(ONLY)  # dieser Prüfer wird übersprungen


def judge(system: str, content: str, endpoint: str) -> dict:
    """Ein Urteil holen; ein anderes Modell als der Erzeuger prüft."""
    if endpoint == SKIPPED:
        return {"urteil": "übersprungen", "begruendung": f"--nur {ONLY}"}
    text = chat([{"role": "system", "content": system}, {"role": "user", "content": content}],
                endpoint, temperature=0, response_format={"type": "json_object"}).text
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {"urteil": "fehler", "begruendung": "Prüfer lieferte kein JSON"}


def mark(value, endpoint: str = "") -> str:
    """✓/✗ für ein Urteil, sonst die Zahl; „–" für einen mit --nur übersprungenen Prüfer."""
    if endpoint == SKIPPED:
        return "–"
    return ("✓" if value else "✗") if isinstance(value, bool) else str(value)


if __name__ == "__main__":
    print(f"{'Anfrage':<5} {'Fehlerart':<26} {'Code':>5} {'lokal':>6} {'Cloud':>6}")
    hits = {"code": 0, "local": 0, "cloud": 0}
    for m in load_data("missions.yaml")["missions"]:
        params, _ = extract_and_check(m["anfrage"])
        content = f"Anfrage: {m['anfrage']}\nParameter: {json.dumps(params)}"
        found = {"code": run(m["anfrage"])["status"] == "abgelehnt",
                 "local": judge(JUDGE, content, "judge_local")["urteil"] == "fehler",
                 "cloud": False}  # TODO(Aufgabe 2): wie "local", aber mit dem Endpunkt "cloud"
        if m["typ"] == "fehler":
            for key in hits:
                hits[key] += found[key]
        label = m.get("fehlerart", "korrekt (Fehlalarm?)")
        print(f"{m['id']:<5} {label:<26} {mark(found['code']):>5} {mark(found['local'], 'judge_local'):>6} {mark(found['cloud'], 'cloud'):>6}")
    print(f"Gefunden von 8 Fehlern: Code {hits['code']}, lokal {mark(hits['local'], 'judge_local')}, "
          f"Cloud {mark(hits['cloud'], 'cloud')}\n")

    right = {"judge_local": 0, "cloud": 0}
    for a in load_data("judge_answers.yaml")["answers"]:
        content = f"Frage: {a['frage']}\nAntwort: {a['antwort']}\nQuelle: {a['quelle']}"
        for endpoint in right:
            right[endpoint] += judge(JUDGE_ANSWER, content, endpoint)["urteil"] == a["erwartet"]
    print(f"Quellentreue, richtig beurteilt von 5 Antworten: lokal {mark(right['judge_local'], 'judge_local')}, "
          f"Cloud {mark(right['cloud'], 'cloud')}")
