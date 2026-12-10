# Starter Lab 8.1 – kopieren nach: playground/finetune_eval.py
"""Lab 8.1: Varianten der Parameter-Extraktion messen: Basis, besserer Prompt, Prompt + Beispiele aus RAG,
größeres Modell. Dazu kommt das feingetunte Modell aus der Messung von train_lora.py: zuerst
../finetune/output/results.json (eigenes Training, falls vorhanden), sonst die mitgelieferte ../finetune/results.json.
Jede Variante wird ein Lauf in MLflow.

Start:  python finetune_eval.py   (4 Varianten × 6 Fälle über Ollama; auf CPU 8–15 Minuten, ein Punkt je Fall)
"""

import json

import yaml

from checks import EXTRACT, SCHEMA
from kestrel.llm import chat, embed
from kestrel.settings import ROOT

import mlflow  # nach kestrel importieren: kestrel schaltet MLflows Startmeldung ab

GLOSSARY = (" Kestrel-Kürzel (Einheiten fest, werden weggelassen): SM = Startmasse kg, RL = Routenlänge km, "
            "FH = Flughöhe m, WG = Windgeschwindigkeit m/s, TA = Außentemperatur °C, SOC = Ladestand %, VR = Reisegeschwindigkeit m/s. "
            "Dezimalkomma beachten: 5,4 bedeutet 5.4.")
VARIANTS = [  # (Name, Modell am Endpunkt local, Systemprompt, Beispiele aus RAG?)
    ("Basis gemma3:270m", "gemma3:270m", EXTRACT, False),
    ("Prompt mit Kürzeln", "gemma3:270m", EXTRACT + GLOSSARY, False),
    ("Prompt + Beispiele aus RAG", "gemma3:270m", EXTRACT + GLOSSARY, True),
    ("Granite 4 Micro + Prompt", "granite4:micro", EXTRACT + GLOSSARY, False),
]
cases = [c for c in yaml.safe_load((ROOT / "tests/golden_set.yaml").read_text(encoding="utf-8"))["cases"] if c["typ"] == "extraktion"]
examples = [json.loads(line)["messages"] for line in open(ROOT / "finetune/dataset.jsonl", encoding="utf-8")]
example_vectors = embed([e[1]["content"] for e in examples])  # Beispiele einmal einbetten (Mini-RAG)


def similar_examples(request: str, k: int = 3) -> list[dict]:
    """Die k ähnlichsten Trainingsbeispiele als Chat-Verlauf (Few-Shot)."""
    q = embed([request])[0]
    ranked = sorted(range(len(examples)), key=lambda i: -sum(a * b for a, b in zip(q, example_vectors[i])))
    return [m for i in ranked[:k] for m in examples[i][1:]]  # Nutzer + Assistent, ohne Systemprompt


mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment("kestrel-finetune")
results = []
print(f"{len(VARIANTS)} Varianten × {len(cases)} Extraktionsfälle über Ollama, ein Punkt je Fall:", flush=True)
for number, (name, model, system, use_rag) in enumerate(VARIANTS, 1):
    exact, seconds = 0, 0.0
    print(f"[{number}/{len(VARIANTS)}] {name:<30}", end=" ", flush=True)  # Fortschritt, damit der Lauf nicht hängend wirkt
    try:
        for case in cases:
            shots = similar_examples(case["anfrage"]) if use_rag else []
            reply = chat([{"role": "system", "content": system}, *shots, {"role": "user", "content": case["anfrage"]}],
                         "local", model=model, temperature=0, response_format=SCHEMA)  # gleiches JSON-Schema wie Lab 5.2
            seconds += reply.seconds
            try:
                params = json.loads(reply.text)
                exact += all(params.get(k) == v for k, v in case["erwartet"].items())
            except json.JSONDecodeError:
                pass  # kein JSON = falsch
            print(".", end="", flush=True)
    except Exception as error:  # z. B. Modell nicht in Ollama vorhanden
        print(f"übersprungen ({str(error)[:80]})", flush=True)
        continue
    print(f" {exact}/{len(cases)} exakt · {seconds:.0f} s", flush=True)
    with mlflow.start_run(run_name=name):
        mlflow.log_params({"model": model, "prompt": "Kürzel" if system != EXTRACT else "Basis", "rag_beispiele": use_rag})
        mlflow.log_metrics({"parameter_exakt": exact / len(cases), "sekunden_je_anfrage": seconds / len(cases)})
    results.append((exact / len(cases), seconds / len(cases), name))

# Fine-Tune: mit train_lora.py gemessen (ohne Ollama). Eigenes Training schreibt nach finetune/output/results.json,
# die mitgelieferte Messung (Referenzrechner, Apple MPS) liegt in finetune/results.json und wird nie überschrieben.
own = ROOT / "finetune/output/results.json"
finetuned = own if own.exists() else ROOT / "finetune/results.json"
if finetuned.exists():
    print(f"Fine-Tune aus {finetuned.relative_to(ROOT)}", flush=True)
    ft = json.loads(finetuned.read_text(encoding="utf-8"))
    with mlflow.start_run(run_name=ft["name"]):
        mlflow.log_params({"model": ft["basis"], "prompt": "Basis", "rag_beispiele": False, "lora": True})
        mlflow.log_metrics({"parameter_exakt": ft["parameter_exakt"], "sekunden_je_anfrage": ft["sekunden_je_anfrage"]})
    results.append((ft["parameter_exakt"], ft["sekunden_je_anfrage"], ft["name"] + " *"))

print(f"\n{'Rang':<5} {'Variante':<30} {'exakt':>6} {'s/Anfrage':>10}")
for rank, (score, secs, name) in enumerate(sorted(results, key=lambda r: (-r[0], r[1])), 1):
    print(f"{rank:<5} {name:<30} {score:>6.0%} {secs:>10.1f}")
print("* gemessen von finetune/train_lora.py (Transformers + PEFT, ohne Ollama), Datei siehe oben")
