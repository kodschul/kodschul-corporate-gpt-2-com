"""Sucht zu jedem Fachbegriff einer Servicemitteilung alle Stellen in Doku, Grenzwerten und Code.

Start im Arbeitsordner:  python .opencode/skills/aenderung-bewerten/scripts/fundstellen.py ../data/doku-update/servicemitteilung-sm-2026-11.md
"""

import re
import sys
from pathlib import Path

import yaml

from kestrel.settings import DATA_DIR, DOCS_DIR

# Fachwissen des Teams: Begriff -> (heutiger Wert, Wort in der Mitteilung, Suchmuster für Doku und Code)
TERMS = {
    "Rückkehr zum Startpunkt": ("20 % Ladestand", "Return to Home", r"return to home|automatisch zum startpunkt"),
    "Nennenergie Akku": ("360 Wh", "Nennenergie", r"360 wh|360\.0.*nennenergie"),
    "Leermasse": ("3,8 kg", "Leermasse", r"leermasse|takeoff_mass_kg.*3\.8"),
    "Maximale Startmasse": ("6,5 kg", "maximale Startmasse", r"maximale startmasse \(mtom\)|maximale startmasse \||takeoff_mass_kg.*6\.5"),
    "Maximale Nutzlast": ("2,7 kg", "maximale Nutzlast", r"maximale.? nutzlast"),
    "Ladezyklen bis Austausch": ("300", "Ladezyklen", r"ladezyklen"),
    "Pflichtreserve (20 % der Nennenergie)": ("72 Wh", "reserve", r"72 wh|reserve_wh\W+72"),
}


def allowed(path: Path) -> bool:
    """Nur öffentliche und interne Doku: Die Ausgabe landet beim Cloud-Modell (DATA_POLICY.md)."""
    meta = yaml.safe_load(path.read_text(encoding="utf-8").split("---")[1])
    return meta["data_class"] in ("oeffentlich", "intern") and "handbuch-v1" not in path.name


notice = Path(sys.argv[1])
if not allowed(notice):
    sys.exit("STOPP: Diese Mitteilung ist vertraulich oder geheim und darf nicht an ein Cloud-Modell.")
text = notice.read_text(encoding="utf-8").split("---", 2)[2].strip()
files = [f for f in sorted(DOCS_DIR.glob("*.md")) if allowed(f)] + [DATA_DIR / "limits.yaml", Path("simulate.py")]

print(f"--- Mitteilung {notice.name}\n{text}\n\n--- Tabelle, jedes ? mit dem Wert aus der Mitteilung ersetzen")
print("| Begriff | heute | laut Mitteilung | betroffene Stellen | Einstufung |\n| --- | --- | --- | --- | --- |")
for term, (today, word, pattern) in TERMS.items():
    places = [f"{f.name}:{n}" for f in files
              for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1) if re.search(pattern, line, re.IGNORECASE)]
    new, verdict = ("?", "?") if word in text else ("nicht genannt", "klären")  # abgeleiteter Wert: entscheidet ein Mensch
    print(f"| {term} | {today} | {new} | {', '.join(places)} | {verdict} |")
