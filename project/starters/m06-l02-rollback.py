# Starter Lab 6.2 – kopieren nach: playground/rollback.py
"""Lab 6.2: Zurück auf die vorige freigegebene Version (ein Befehl).

Start:  python rollback.py
"""

import sys
from pathlib import Path

history = Path("releases/history.txt").read_text().split()
if len(history) < 2:
    sys.exit("Keine vorige Version vorhanden.")
history.pop()  # aktuelle Version streichen
Path("releases/history.txt").write_text("\n".join(history) + "\n")
Path("releases/current.txt").write_text(history[-1] + "\n")
print(f"Rollback: aktiv ist wieder {history[-1]}. Service neu starten: python service.py")
