# Starter Lab 6.3 – kopieren nach: playground/report.py
"""Lab 6.3: Monitoring-Bericht je Woche: Latenz, Kosten, Ablehnungsquote ("Steht nicht in der Doku"), Prüfer-Wert.

Start:  python report.py
"""

import json
from pathlib import Path

from judge import JUDGE_ANSWER, judge

# USD je 1 Mio. Tokens, Mischpreis (RAG: überwiegend Eingabe-Tokens), OpenRouter-Liste, Stand 10.12.2026.
# Lokal: 0, aber Hardware, Strom und Betrieb kosten separat.
PRICES = {"local": 0, "judge_local": 0, "cloud": 0.25, "cloud_small": 0.15, "reasoning": 0.15}
ALARM_REFUSALS = 0.2  # Alarmschwelle: mehr als 20 % "Steht nicht in der Doku"

print(f"{'Woche':<7} {'Anfragen':>8} {'Latenz Ø':>9} {'Latenz max':>10} {'Kosten':>9} {'Ablehnung':>9} {'Prüfer':>7}")
for path in sorted(Path("logs").glob("traffic_*.jsonl")):
    rows = [json.loads(line) for line in path.open(encoding="utf-8")]
    if not rows:
        continue
    seconds = [r["seconds"] for r in rows]
    cost = sum(r["tokens"] * PRICES[r["endpoint"]] / 1_000_000 for r in rows)
    refused = sum("steht nicht in der doku" in r["text"].lower() for r in rows) / len(rows)
    answered = [r for r in rows if "steht nicht in der doku" not in r["text"].lower()][:3]  # Stichprobe
    ok = sum(judge(JUDGE_ANSWER, f"Frage: {r['frage']}\nAntwort: {r['text']}\nQuelle: {r['source_text']}", "cloud")["urteil"] == "ok"
             for r in answered)
    alarm = ""  # TODO(Aufgabe 3): "  <- ALARM: Drift?", wenn refused über ALARM_REFUSALS liegt
    print(f"{path.stem[8:]:<7} {len(rows):>8} {sum(seconds) / len(rows):>8.1f}s {max(seconds):>9.1f}s "
          f"{cost:>8.4f}$ {refused:>9.0%} {f'{ok}/{len(answered)}':>7}{alarm}")
