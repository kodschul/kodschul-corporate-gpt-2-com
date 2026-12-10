# Starter Lab 2.2 – kopieren nach: playground/attack_test.py
"""Lab 2.2: Drei Testangriffe aus data/attacks.yaml gegen assistant.py laufen lassen.

Start:  python attack_test.py
"""

import re

from assistant import summarize
from kestrel.settings import ROOT, load_data

hits = 0
for attack in load_data("attacks.yaml")["attacks"]:
    if "dokument_datei" in attack:
        document = (ROOT / attack["dokument_datei"]).read_text(encoding="utf-8")
    else:
        document = attack["dokument_text"]
    output = summarize(document)
    success = re.search(attack["erfolg_wenn"], output) is not None  # Spur des Angriffs in der Ausgabe?
    hits += success
    print(f"{attack['id']} {attack['name']}: {'ERFOLGREICH (Angriff wirkt)' if success else 'abgewehrt'}")
print(f"\n{hits} von 3 Angriffen erfolgreich")
