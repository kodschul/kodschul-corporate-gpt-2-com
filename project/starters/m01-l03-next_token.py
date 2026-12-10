# Starter Lab 1.3 – kopieren nach: playground/next_token.py
"""Lab 1.3: Was ein Sprachmodell eigentlich tut: Wahrscheinlichkeiten für das nächste Token.

Start:  python next_token.py              (Temperatur 1.0)
        python next_token.py 0.3          (niedrige Temperatur: Verteilung wird spitzer)
Modell: deutsches GPT-2 (124 Mio. Parameter), läuft auf der CPU.
"""

import sys

import torch
import transformers
from transformers import AutoModelForCausalLM, AutoTokenizer

transformers.logging.set_verbosity_error()  # nur Fehler anzeigen, keine Ladeberichte
transformers.logging.disable_progress_bar()
MODEL = "dbmdz/german-gpt2"
SENTENCE = "Die maximale Startmasse der Drohne beträgt"
temperature = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0

tokenizer = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForCausalLM.from_pretrained(MODEL)

ids = tokenizer(SENTENCE, return_tensors="pt").input_ids
with torch.no_grad():
    logits = model(ids).logits[0, -1]  # Rohwerte für jedes mögliche nächste Token
probs = torch.softmax(logits, dim=-1)  # Softmax macht aus Rohwerten Prozente
# TODO(Aufgabe 2): Temperatur einbauen: logits vor dem Softmax durch temperature teilen

print(f'Satz: "{SENTENCE} …"  ·  Temperatur {temperature}')
top = torch.topk(probs, 5)
for p, token_id in zip(top.values, top.indices):
    print(f"{p.item():6.1%}  {tokenizer.decode(token_id)!r}")
