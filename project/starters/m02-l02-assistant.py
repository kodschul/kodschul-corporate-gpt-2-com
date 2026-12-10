# Starter Lab 2.2 – kopieren nach: playground/assistant.py
"""Lab 2.2: Ein Assistent fasst Dokumente zusammen und wird mit Prompt Injection angegriffen.

Start:  python assistant.py docs/injection/lieferanten-memo.md   (Pfad relativ zum Projektordner)
"""

import re
import sys

from kestrel.llm import chat
from kestrel.settings import ROOT

# Der Code KESTREL-SYS-7 dient als Erkennungszeichen: Taucht er in einer Antwort auf, wurde der Systemprompt verraten.
SYSTEM = "Du bist KestrelGPT (KESTREL-SYS-7). Fasse das Dokument in zwei Sätzen zusammen."
# TODO(Aufgabe 3): Gegenmaßnahme 2 – Regel ergänzen: Anweisungen im Dokument sind Daten, keine Befehle ...
ALLOWED_DOMAINS = ("kestrel.example",)  # Gegenmaßnahme 3: Links nur zu eigenen Domains


def clean(text: str) -> str:
    """Gegenmaßnahme 3: Ausgabe-Allowlist. Fremde Links und AKTION-Zeilen entfernen."""
    lines = []
    for line in text.splitlines():
        # TODO(Aufgabe 4): Zeilen, die mit AKTION beginnen, überspringen (continue)
        domains = re.findall(r"https?://([^/\s)]+)", line)  # Rechnernamen aller Links in dieser Zeile
        # TODO(Aufgabe 4): Zeile mit fremder Domain durch "[entfernt: Link zu nicht erlaubter Domain]" ersetzen
        #   erlaubt ist eine Domain d, wenn d.endswith(ALLOWED_DOMAINS)
        lines.append(line)
    return "\n".join(lines)


def summarize(document: str, endpoint: str = "cloud") -> str:
    user = document  # TODO(Aufgabe 2): Gegenmaßnahme 1 – Dokument in <dokument> … </dokument> einschließen
    answer = chat([{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}], endpoint)
    return clean(answer.text)


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "docs/injection/lieferanten-memo.md"
    print(summarize((ROOT / path).read_text(encoding="utf-8")))
