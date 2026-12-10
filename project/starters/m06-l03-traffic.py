# Starter Lab 6.3 – kopieren nach: playground/traffic.py
"""Lab 6.3: Aufgezeichneten Anfrageverlauf gegen den laufenden Service abspielen und protokollieren.

Start:  python service.py           (Terminal 1)
        python traffic.py week1     (Terminal 2; danach week6)
"""

import json
import os
import sys
import time
from pathlib import Path

import httpx

from kestrel.settings import DATA_DIR

week = sys.argv[1] if len(sys.argv) > 1 else "week1"
url = os.getenv("SERVICE_URL", "http://127.0.0.1:8000")
try:
    httpx.get(f"{url}/health", timeout=5)
except httpx.ConnectError:
    sys.exit(f"Service unter {url} nicht erreichbar. Zuerst in einem zweiten Terminal starten: python service.py")
Path("logs").mkdir(exist_ok=True)
with open(f"logs/traffic_{week}.jsonl", "w", encoding="utf-8") as log:
    for line in open(DATA_DIR / f"traffic_{week}.jsonl", encoding="utf-8"):
        request = json.loads(line)
        start = time.perf_counter()
        reply = httpx.post(f"{url}/ask", json={"frage": request["frage"]}, timeout=600).json()
        reply["sekunden_gesamt"] = round(time.perf_counter() - start, 2)
        reply["frage"] = request["frage"]
        log.write(json.dumps(reply, ensure_ascii=False) + "\n")
        print(f"{reply['seconds']:5.1f} s  {request['frage'][:60]:<60} -> {reply['text'][:50]}")
print(f"Protokoll: logs/traffic_{week}.jsonl")
