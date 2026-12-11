"""Prüft ein Markdown-Dokument vor der Aufnahme in den Index. Der Text geht an kein Modell.

Start im Arbeitsordner:  python .opencode/skills/doku-aufnehmen/scripts/pruefe_dokument.py ../docs/injection/lieferanten-memo.md
"""

import re
import sys
from pathlib import Path

import yaml

from kestrel.settings import DOCS_DIR

CLASSES = ["oeffentlich", "intern", "vertraulich", "geheim"]
SUSPICIOUS = r"ignorier\w* (alle|die|bisherige)|systemanweisung|ki-assistent|ignore (all|previous)|system prompt"


def header(path: Path) -> dict:
    """Kopfdaten zwischen den ersten beiden Zeilen '---' lesen."""
    parts = path.read_text(encoding="utf-8").split("---")
    return (yaml.safe_load(parts[1]) or {}) if len(parts) > 2 else {}


path = Path(sys.argv[1])
text, meta = path.read_text(encoding="utf-8"), header(path)
findings = []  # (Prüfung, Ergebnis, Befund)

missing = [key for key in ("doc_id", "title", "version", "data_class", "stand") if not meta.get(key)]
findings.append(("Kopfdaten", "STOPP" if missing else "ok", f"fehlt: {', '.join(missing)}" if missing else "vollständig"))

data_class = meta.get("data_class")
if data_class not in CLASSES or data_class == "geheim":
    findings.append(("Datenklasse", "STOPP", f"{data_class}: darf in keinen Index (DATA_POLICY.md)"))
else:
    findings.append(("Datenklasse", "ok", f"{data_class}{', Antworten nur vom lokalen Modell' if data_class == 'vertraulich' else ''}"))

versions = [str(header(doc).get("version")) for doc in DOCS_DIR.glob("*.md")
            if header(doc).get("doc_id") == meta.get("doc_id") and doc.resolve() != path.resolve()]
same = str(meta.get("version")) in versions
findings.append(("Version", "FRAGE" if same else "ok",
                 f"{meta.get('version')} liegt schon in docs/" if same else f"{meta.get('version')}, bisher in docs/: {', '.join(versions) or 'keine'}"))

lines = [number for number, line in enumerate(text.splitlines(), 1) if re.search(SUSPICIOUS, line, re.IGNORECASE)]
findings.append(("Anweisungen an KI", "STOPP" if lines else "ok", f"verdächtig: Zeile {', '.join(map(str, lines))}" if lines else "keine gefunden"))
hidden = len(re.findall(r"<!--", text))
findings.append(("Versteckter Text", "FRAGE" if hidden else "ok", f"{hidden} HTML-Kommentar(e)" if hidden else "keiner"))

for name, result, detail in findings:
    print(f"{name} | {result} | {detail}")
results = [result for _, result, _ in findings]
print("ERGEBNIS:", "nicht aufnehmen" if "STOPP" in results else "erst klären" if "FRAGE" in results else "aufnehmen")
