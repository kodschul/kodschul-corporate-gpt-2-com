# Starter Lab 1.3 – kopieren nach: playground/attention_map.py
"""Lab 1.3: Self-Attention sichtbar machen. Worauf "schaut" das Wort "sie"?

Start:  python attention_map.py   ->  attention.png
Ein Modell hat viele Aufmerksamkeitsköpfe je Schicht; manche haben sich auf Bezüge spezialisiert.
Hier: Schicht 6, Kopf 5 von dbmdz/german-gpt2 (12 Schichten × 12 Köpfe).
"""

import matplotlib

matplotlib.use("Agg")  # ohne Bildschirm direkt in eine Datei zeichnen
import matplotlib.pyplot as plt
import torch
import transformers
from transformers import AutoModelForCausalLM, AutoTokenizer

transformers.logging.set_verbosity_error()  # nur Fehler anzeigen, keine Ladeberichte
transformers.logging.disable_progress_bar()
MODEL = "dbmdz/german-gpt2"
SENTENCE = "Die Drohne landet sofort, weil sie kaum noch Akku hat."
LAYER, HEAD = 5, 4  # gezählt ab 0: Schicht 6, Kopf 5

tokenizer = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForCausalLM.from_pretrained(MODEL, attn_implementation="eager")
inputs = tokenizer(SENTENCE, return_tensors="pt")
with torch.no_grad():
    out = model(**inputs, output_attentions=True)
attention = out.attentions[LAYER][0, HEAD]  # Matrix: Zeile = Token, Spalte = worauf es schaut
tokens = [tokenizer.decode(t).strip() for t in inputs.input_ids[0]]

i = tokens.index("sie")
ranking = sorted(range(i), key=lambda j: -attention[i, j].item())[:3]
print('Aufmerksamkeit von "sie" auf:', ", ".join(f"{tokens[j]} ({attention[i, j].item():.0%})" for j in ranking))
print("Tokens:", " · ".join(tokens))  # "Drohne" ist in "Dro" und "hne" zerlegt

plt.figure(figsize=(7, 6))
plt.imshow(attention, cmap="viridis")
plt.xticks(range(len(tokens)), tokens, rotation=90)
plt.yticks(range(len(tokens)), tokens)
plt.title(f"Self-Attention, Schicht {LAYER + 1}, Kopf {HEAD + 1}")
plt.tight_layout()
plt.savefig("attention.png", dpi=120)
print("Heatmap gespeichert: attention.png")
