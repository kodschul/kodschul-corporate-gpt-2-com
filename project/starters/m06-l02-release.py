# Starter Lab 6.2 – kopieren nach: playground/release.py
"""Lab 6.2: Eine Version freigeben, aber nur, wenn das Golden Set die Schwellenwerte erreicht (Release-Gate).

Start:  python release.py v2
"""

import sys
from pathlib import Path

import yaml

from eval_golden import THRESHOLDS, evaluate

version = sys.argv[1]
config = yaml.safe_load(Path(f"releases/{version}.yaml").read_text(encoding="utf-8"))
metrics = evaluate(config)
failed = {k: v for k, v in metrics.items() if v < THRESHOLDS[k]}
print(f"Golden Set für {version}: {metrics}")

current = Path("releases/current.txt").read_text().strip()
if failed:
    sys.exit(f"Gate: {version} BLOCKIERT ({failed} unter Schwelle). Aktiv bleibt {current}.")
if version != current:  # schon aktive Version nicht doppelt eintragen
    with open("releases/history.txt", "a") as f:
        f.write(version + "\n")  # Liste aller Freigaben, für rollback.py
Path("releases/current.txt").write_text(version + "\n")
print(f"Gate: {version} freigegeben und aktiv (vorher {current}). Service neu starten: python service.py")
