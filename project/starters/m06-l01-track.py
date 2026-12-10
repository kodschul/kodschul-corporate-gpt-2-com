# Starter Lab 6.1 – kopieren nach: playground/track.py
"""Lab 6.1: Einen Lauf mit Konfiguration und Golden-Set-Kennzahlen in MLflow protokollieren.

Start:  python track.py                          (config.yaml wie sie ist)
        python track.py endpoint=cloud_small     (einen Wert für diesen Lauf ändern)
        python track.py top_k=2
        python ingest.py 100 && python track.py chunk_tokens=100   (Chunk-Größe: Index vorher neu bauen)
Ansehen: mlflow ui --backend-store-uri sqlite:///mlflow.db --port 5001   ->  http://127.0.0.1:5001
"""

import sys

from eval_golden import evaluate
from kestrel.llm import ENDPOINTS
from kestrel.settings import env, load_config

import mlflow  # nach kestrel importieren: kestrel schaltet MLflows Startmeldung ab

config = load_config()
for arg in sys.argv[1:]:  # Werte wie top_k=2 überschreiben
    key, value = arg.split("=", 1)
    config[key] = int(value) if value.isdigit() else value

mlflow.set_tracking_uri("sqlite:///mlflow.db")  # lokale Datei, kein Server nötig
mlflow.set_experiment("kestrel-gpt")
with mlflow.start_run(run_name=" ".join(sys.argv[1:]) or "standard"):
    model = env(ENDPOINTS[config["endpoint"]][1])  # Modellname aus .env
    mlflow.log_params({"endpoint": config["endpoint"], "model": model, "top_k": config.get("top_k", 4),
                       "chunk_tokens": config.get("chunk_tokens", 400), "prompt_file": config.get("prompt_file", "prompt.md")})
    metrics = evaluate(config)
    # TODO(Aufgabe 2): die Kennzahlen mit mlflow.log_metrics(metrics) speichern
    mlflow.log_artifact(config.get("prompt_file", "prompt.md"))  # der Prompt selbst als Datei am Lauf
print("Lauf gespeichert:", metrics)
