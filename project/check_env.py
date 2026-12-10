"""Setup-Check: Pakete, Ollama mit den Kursmodellen, OpenRouter-Key und Werkzeuge prüfen.

Start (im Projektordner, venv aktiv):  python check_env.py
"""

import importlib
import shutil
import sys

import httpx

from kestrel.settings import ROOT, env, replay

ok_all = True


def report(ok: bool, text: str, required: bool = True) -> None:
    global ok_all
    print(("✓ " if ok else ("✗ " if required else "– ")) + text)
    ok_all = ok_all and (ok or not required)


report(sys.version_info >= (3, 12), f"Python {sys.version.split()[0]} (mindestens 3.12)")
if sys.version_info < (3, 12):
    # Häufigste Ursache: venv nicht aktiv oder ein Shell-Alias "python" zeigt auf ein anderes Python
    print(f"  Gestartet mit: {sys.executable}")
    print("  Erwartet: …/project/.venv/bin/python. Abhilfe: im Projektordner source .venv/bin/activate;")
    print("  zeigt type python danach einen Alias, diesen mit unalias python entfernen (oder .venv/bin/python check_env.py).")
report((ROOT / ".env").exists(), ".env vorhanden (sonst: cp .env.example .env)")
for package in ["openai", "yaml", "dotenv", "pydantic", "chromadb", "mlflow", "fastapi", "uvicorn", "mcp", "pytest"]:
    try:
        importlib.import_module(package)
        report(True, f"Paket {package}")
    except ImportError:
        report(False, f"Paket {package} fehlt (pip install -r requirements.txt)")
for package in ["torch", "transformers"]:
    report(importlib.util.find_spec(package) is not None,
           f"Paket {package} (Lab 1.3; LoRA-Training in Lab 8.1 optional)  ->  sonst: pip install -r requirements-finetune.txt")

# Ollama: läuft der Server, sind die Modelle da?
base = env("LOCAL_BASE_URL").removesuffix("/v1")
try:
    names = {m["name"] for m in httpx.get(f"{base}/api/tags", timeout=5).json()["models"]}
    report(True, f"Ollama erreichbar unter {base}")
    for var in ["LOCAL_MODEL", "LOCAL_JUDGE_MODEL", "EMBED_MODEL"]:
        model = env(var)
        report(model in names or f"{model}:latest" in names, f"Ollama-Modell {model} ({var})  ->  sonst: ollama pull {model}")
    report("gemma3:270m" in names, "Ollama-Modell gemma3:270m (Lab 8.1, Varianten-Vergleich)  ->  sonst: ollama pull gemma3:270m")
except httpx.HTTPError:
    report(False, f"Ollama nicht erreichbar unter {base} (starten: ollama serve bzw. brew services start ollama)")

# OpenRouter: Key gültig? Eine Mini-Anfrage an CLOUD_MODEL
if not env("CLOUD_API_KEY"):
    report(False, "CLOUD_API_KEY fehlt in .env (OpenRouter-Key eintragen)")
else:
    try:
        r = httpx.post(f"{env('CLOUD_BASE_URL')}/chat/completions", timeout=60,
                       headers={"Authorization": f"Bearer {env('CLOUD_API_KEY')}"},
                       json={"model": env("CLOUD_MODEL"), "max_tokens": 5, "messages": [{"role": "user", "content": "Sag OK"}],
                             "provider": {"data_collection": "deny"}})
        report(r.status_code == 200, f"OpenRouter antwortet mit {env('CLOUD_MODEL')} (HTTP {r.status_code})")
    except httpx.HTTPError as error:
        report(False, f"OpenRouter nicht erreichbar: {error}")

for tool, lab in [("node", "MCP Inspector, Lab 7.2"), ("npx", "MCP Inspector, Lab 7.2"), ("opencode", "Coding-Agent, ab Lab 3.1")]:
    report(shutil.which(tool) is not None, f"Werkzeug {tool} ({lab})", required=False)

if replay():
    print("Hinweis: LLM_MODE=replay ist gesetzt, die Skripte antworten mit aufgezeichneten Antworten.")
print("\nAlles bereit." if ok_all else "\nMindestens eine Pflichtprüfung ist fehlgeschlagen (✗).")
sys.exit(0 if ok_all else 1)
