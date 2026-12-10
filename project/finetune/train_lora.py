"""Lab 8.1 (optional, braucht requirements-finetune.txt): LoRA-Fine-Tuning von Gemma 3 270M für die Parameter-Extraktion, auf CPU oder Apple MPS.

Start (im Projektordner):  python finetune/train_lora.py
Ablauf: Basismodell laden -> LoRA-Zusatzgewichte trainieren -> Extraktionsfälle E1-E6 des Golden Set prüfen
Ergebnis: finetune/output/adapter (LoRA-Gewichte, ca. 3 MB) und finetune/output/results.json (liest finetune_eval.py
vor der mitgelieferten Messung finetune/results.json; diese bleibt unverändert, finetune/output/ wird nicht versioniert)
"""

import json
import os
import time
from pathlib import Path

import torch
import transformers
import yaml
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer

transformers.logging.set_verbosity_error()  # nur Fehler anzeigen
transformers.logging.disable_progress_bar()
HERE = Path(__file__).parent
BASE = os.getenv("FT_BASE", "google/gemma-3-270m-it")  # Original (gesperrt: Hugging-Face-Login nötig)
FALLBACK = "unsloth/gemma-3-270m-it"                   # frei ladbare Kopie derselben Gewichte
EPOCHS, LR = 2, 1e-4
device = "mps" if torch.backends.mps.is_available() else "cpu"

try:
    tokenizer = AutoTokenizer.from_pretrained(BASE)
except OSError:  # kein Login / Lizenz nicht bestätigt
    print(f"{BASE} nicht ladbar, nutze {FALLBACK}", flush=True)
    BASE = FALLBACK
    tokenizer = AutoTokenizer.from_pretrained(BASE)
model = AutoModelForCausalLM.from_pretrained(BASE, dtype=torch.float32).to(device)

# LoRA: nur kleine Zusatzmatrizen in den Attention-Schichten werden trainiert
lora = LoraConfig(r=8, lora_alpha=16, lora_dropout=0.05, target_modules=["q_proj", "k_proj", "v_proj", "o_proj"], task_type="CAUSAL_LM")
model = get_peft_model(model, lora)
model.print_trainable_parameters()

examples = [json.loads(line)["messages"] for line in open(HERE / "dataset.jsonl", encoding="utf-8")]
optimizer = torch.optim.AdamW(model.parameters(), lr=LR)
model.train()
start, step = time.time(), 0
for epoch in range(EPOCHS):
    for messages in examples:
        prompt = tokenizer.apply_chat_template(messages[:-1], add_generation_prompt=True, tokenize=False)
        full = prompt + messages[-1]["content"] + "<end_of_turn>"
        ids = tokenizer(full, return_tensors="pt", add_special_tokens=False).input_ids.to(device)
        labels = ids.clone()
        labels[0, : len(tokenizer(prompt, add_special_tokens=False).input_ids)] = -100  # nur die Antwort lernen
        loss = model(input_ids=ids, labels=labels).loss
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)  # zu große Schritte kappen (stabileres Training)
        optimizer.step()
        optimizer.zero_grad()
        step += 1
        if step % 25 == 0:  # Verlustkurve in der Konsole
            print(f"Epoche {epoch + 1} · Schritt {step:4d} · Verlust {loss.item():.3f} · {time.time() - start:.0f} s", flush=True)
model.save_pretrained(HERE / "output" / "adapter")
print(f"Training fertig nach {time.time() - start:.0f} s, Adapter in finetune/output/adapter\n", flush=True)

# Kurztest mit den Extraktionsfällen des Golden Set (direkt in Python, ohne Ollama)
model.eval()
cases = [c for c in yaml.safe_load((HERE.parent / "tests/golden_set.yaml").read_text(encoding="utf-8"))["cases"] if c["typ"] == "extraktion"]
exact, seconds = 0, 0.0
for case in cases:
    messages = [examples[0][0], {"role": "user", "content": case["anfrage"]}]  # gleicher Systemprompt wie im Training
    prompt = tokenizer.apply_chat_template(messages, add_generation_prompt=True, tokenize=False)
    ids = tokenizer(prompt, return_tensors="pt", add_special_tokens=False).input_ids.to(device)
    t = time.time()
    with torch.no_grad():
        out = model.generate(input_ids=ids, max_new_tokens=120, do_sample=False)
    seconds += time.time() - t
    text = tokenizer.decode(out[0, ids.shape[1]:], skip_special_tokens=True).strip()
    try:
        params = json.loads(text[text.find("{"): text.rfind("}") + 1])
        ok = all(params.get(k) == v for k, v in case["erwartet"].items())
    except ValueError:
        ok = False
    exact += ok
    print(f"{case['id']} {'richtig' if ok else 'falsch '}  {text[:110]}", flush=True)

result = {"name": "Fine-Tune gemma3:270m + LoRA", "basis": BASE, "geraet": device, "datum": time.strftime("%Y-%m-%d"),
          "parameter_exakt": round(exact / len(cases), 2), "sekunden_je_anfrage": round(seconds / len(cases), 1)}
(HERE / "output" / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(f"\nparameter_exakt {result['parameter_exakt']:.0%} · {result['sekunden_je_anfrage']} s je Anfrage -> finetune/output/results.json")
