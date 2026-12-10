# Starter Lab 1.1 – kopieren nach: playground/hello_llm.py
"""Lab 1.1: Erster API-Aufruf. Derselbe Code spricht das lokale Modell und die Cloud an.

Start:  python hello_llm.py            (Frage aus dem Skript)
        python hello_llm.py "Frage"    (eigene Frage)
"""

import os
import sys
import time

import yaml
from dotenv import find_dotenv, load_dotenv
from openai import OpenAI

load_dotenv(find_dotenv(usecwd=True))  # .env im Projektordner suchen und laden
config = yaml.safe_load(open("config.yaml", encoding="utf-8"))

# Lokal und Cloud unterscheiden sich nur in Adresse (BASE_URL), Modell (MODEL) und Schlüssel
if config["endpoint"] == "local":
    base_url = os.getenv("LOCAL_BASE_URL", "http://localhost:11434/v1")
    model = os.getenv("LOCAL_MODEL", "granite4:micro")
    api_key = "ollama"  # Ollama prüft den Key nicht, der Client braucht aber einen Wert
    extra = None  # lokal: keine Zusatzfelder, die Daten bleiben auf dem Rechner
else:
    base_url = os.getenv("CLOUD_BASE_URL", "https://openrouter.ai/api/v1")
    model = os.getenv("CLOUD_MODEL", "mistralai/mistral-small-2603")
    api_key = os.getenv("CLOUD_API_KEY", "")
    if not api_key:
        sys.exit("CLOUD_API_KEY fehlt in .env. Key eintragen oder in config.yaml 'endpoint: local' setzen.")
    extra = {"provider": {"data_collection": "deny"}}  # OpenRouter: nur Anbieter ohne Speicherung und Training

question = sys.argv[1] if len(sys.argv) > 1 else "Erkläre in zwei Sätzen, was eine Vermessungsdrohne macht."
client = OpenAI(base_url=base_url, api_key=api_key)

start = time.perf_counter()
response = client.chat.completions.create(
    model=model,
    messages=[
        {"role": "system", "content": config["system_prompt"]},  # Rolle und Regeln
        {"role": "user", "content": question},                    # die eigentliche Frage
    ],
    temperature=config["temperature"],
    extra_body=extra,  # Zusatzfelder im Anfragetext, hier die Datenschutz-Einstellung für OpenRouter
)
seconds = time.perf_counter() - start

print(f"Endpunkt: {config['endpoint']} · Modell: {model} · Temperatur: {config['temperature']}")
print(response.choices[0].message.content)
# TODO(Aufgabe 3): Tokenverbrauch ausgeben. Die Zahlen stehen in response.usage
# (prompt_tokens = Eingabe, completion_tokens = Ausgabe), die Laufzeit in seconds.
print(f"Laufzeit: {seconds:.1f} s · Tokens: TODO(Aufgabe 3)")
