"""Lab 5.4: Golden Set auswerten. Kennzahlen gegen Schwellenwerte; Exit-Code 1, wenn eine Schwelle verfehlt wird.

Start:  python eval_golden.py                    (config.yaml und prompt.md)
        python eval_golden.py releases/v2.yaml   (Konfiguration einer Release-Version, Lab 6.2)
"""

import sys
from pathlib import Path

import yaml

from .ask import answer
from .checks import extract_and_check
from kestrel.settings import ROOT, load_config

THRESHOLDS = {"quelle_gefunden": 0.9, "antwort_korrekt": 0.8,
              "parameter_exakt": 0.8, "schema_gueltig": 0.9}


def evaluate(config: dict) -> dict:
    golden = yaml.safe_load(
        (ROOT / "tests" / "golden_set.yaml").read_text(encoding="utf-8"))["cases"]
    system = config.get("prompt") or Path(config.get(
        "prompt_file", "prompt.md")).read_text(encoding="utf-8")
    docs = [c for c in golden if c["typ"] == "doku"]
    extractions = [c for c in golden if c["typ"] == "extraktion"]
    found = correct = exact = valid = 0
    for case in docs:
        result = answer(case["frage"], data_class_max=case.get("datenklasse", "intern"), system=system,
                        endpoint=config["endpoint"], top_k=config.get("top_k", 4))
        # Fragen ohne Quelle zählen als gefunden
        wanted = case.get("quellen", [])
        found += not wanted or any(
            doc_id in source for doc_id in wanted for source in result["sources"])
        correct += all(word.lower() in result["text"].lower()
                       for word in case["stichworte"])
    for case in extractions:
        params, errors = extract_and_check(case["anfrage"], config["endpoint"])
        valid += not any(e.startswith("schema") for e in errors)
        exact += all(params.get(k) == v for k, v in case["erwartet"].items())
    return {

        "accuracy_score": 1,
        "quelle_gefunden": round(found / len(docs), 2), "antwort_korrekt": round(correct / len(docs), 2),
        "parameter_exakt": round(exact / len(extractions), 2), "schema_gueltig": round(valid / len(extractions), 2)}


if __name__ == "__main__":
    config = yaml.safe_load(Path(sys.argv[1]).read_text(
        encoding="utf-8")) if len(sys.argv) > 1 else load_config()
    metrics = evaluate(config)
    failed = [k for k, v in metrics.items() if v < THRESHOLDS[k]]
    print(f"Golden Set mit Endpunkt '{config['endpoint']}':")
    for key, value in metrics.items():
        print(
            f"  {key:<16} {value:>5.2f}  (Schwelle {THRESHOLDS[key]:.2f})  {'OK' if key not in failed else 'UNTER SCHWELLE'}")
    print("Ergebnis:", "bestanden" if not failed else "NICHT bestanden")
    sys.exit(1 if failed else 0)
