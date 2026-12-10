# Starter Lab 6.2 – kopieren nach: playground/service.py
"""Lab 6.2: KestrelGPT als Web-Service (FastAPI). Eine Version = feste Konfiguration in releases/<version>.yaml.

Start:  python service.py                      (Version aus releases/current.txt)
        KESTREL_VERSION=v2 python service.py   (bestimmte Version)
Test:   curl localhost:8000/health
        curl -X POST localhost:8000/ask -H 'Content-Type: application/json' -d '{"frage": "Wie hoch ist die maximale Startmasse?"}'
"""

import json
import os
import time
from pathlib import Path

import yaml
from fastapi import FastAPI
from pydantic import BaseModel

from ask import answer

VERSION = os.getenv("KESTREL_VERSION") or Path("releases/current.txt").read_text().strip()
CONFIG = yaml.safe_load(Path(f"releases/{VERSION}.yaml").read_text(encoding="utf-8"))
app = FastAPI(title="KestrelGPT")


class Question(BaseModel):
    frage: str
    data_class_max: str = "intern"


# TODO(Aufgabe 1): Route GET /health ergänzen, Rückgabe {"status": "ok", "version": VERSION}


@app.post("/ask")
def ask(q: Question) -> dict:
    result = answer(q.frage, data_class_max=q.data_class_max, system=CONFIG["prompt"],
                    endpoint=CONFIG["endpoint"], top_k=CONFIG["top_k"])
    # Log je Anfrage; Fragetext nur bis Klasse intern (DATA_POLICY.md, Regel 4)
    log = {"zeit": time.strftime("%Y-%m-%dT%H:%M:%S"), "version": VERSION, "sekunden": result["seconds"],
           "tokens": result["tokens"], "frage": q.frage if q.data_class_max != "vertraulich" else "[vertraulich]"}
    Path("logs").mkdir(exist_ok=True)
    with open("logs/service.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(log, ensure_ascii=False) + "\n")
    return {**result, "version": VERSION}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=int(os.getenv("PORT", "8000")))
