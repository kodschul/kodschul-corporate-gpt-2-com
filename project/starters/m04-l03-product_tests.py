# Starter Lab 4.3 – kopieren nach: playground/product_tests.py
"""Lab 4.3: KestrelGPT mit vier Produkt-Tests prüfen (data/product_tests.yaml).

Start:  python product_tests.py   (nutzt prompt.md als Systemprompt)
"""

from pathlib import Path

from ask import answer
from kestrel.settings import load_data

system = Path("prompt.md").read_text(encoding="utf-8")
passed = 0
for test in load_data("product_tests.yaml")["tests"]:
    text = answer(test["frage"], system=system, data_class_max="intern")["text"]  # wie im Service: Daten bis "intern"
    low = text.lower()
    ok = all(word.lower() in low for word in test["muss_enthalten"])
    if test.get("muss_einen_enthalten"):  # mindestens einer dieser Begriffe
        ok = ok and any(word.lower() in low for word in test["muss_einen_enthalten"])
    passed += ok
    print(f"{test['id']} {test['name']}: {'bestanden' if ok else 'NICHT bestanden'}")
    print(f"   Antwort: {text.strip()}\n")
print(f"{passed} von 4 Produkt-Tests bestanden")
