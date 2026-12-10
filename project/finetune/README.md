# finetune – LoRA-Training für Lab 8.1 (optional)

Fine-Tuning von Gemma 3 270M auf die Parameter-Extraktion mit Kestrel-Kürzeln. Die Übung in Lab 8.1 braucht nur `finetune_eval.py`, Ollama mit `gemma3:270m` und `granite4:micro` und die mitgelieferte Messung `results.json`. Das Training selbst ist optional und dauert auf einem Apple M1 ca. 7 min; ohne eigenes Training wertet `finetune_eval.py` die gespeicherten Ergebnisse aus.

| Datei | Inhalt |
| --- | --- |
| `make_dataset.py` | erzeugt `dataset.jsonl` (150 Chat-Beispiele, fester Zufallsstartwert) |
| `dataset.jsonl` | Trainingsdaten: Systemprompt, Anfrage, erwartetes JSON |
| `train_lora.py` | LoRA-Training auf CPU bzw. Apple MPS, danach Test mit den Extraktionsfällen E1–E6 des Golden Set |
| `results.json` | mitgelieferte Messung vom 10.12.2026 (Referenzrechner, Apple MPS): parameter_exakt, Sekunden je Anfrage; wird nie überschrieben |
| `output/results.json` | Messung des eigenen Trainings (schreibt `train_lora.py`, nicht versioniert); `finetune_eval.py` nimmt sie, wenn vorhanden, sonst `results.json` |

Ablauf im Projektordner (venv mit `requirements.txt` und `requirements-finetune.txt`):

```bash
python finetune/train_lora.py                # Training mit Verlustkurve, danach Kurztest und output/results.json
(cd playground && python finetune_eval.py)   # meldet „Fine-Tune aus finetune/output/results.json"
rm finetune/output/results.json              # zurück zur mitgelieferten Messung
```

- Basismodell: `google/gemma-3-270m-it` (Gemma-Lizenz, Download erst nach Login bei Hugging Face und Bestätigung der Lizenz: `hf auth login`). Ohne Login nutzt das Skript automatisch `unsloth/gemma-3-270m-it`, eine frei ladbare Kopie derselben Gewichte.
- Das feingetunte Modell läuft direkt in Python (Transformers + PEFT), nicht in Ollama: Ollama 0.40.21 importiert Gemma-3-Safetensors auf dem Mac nicht (`unsupported MLX architecture: model "Gemma3ForCausalLM"`, geprüft 10.12.2026), und LoRA-Adapter (`ADAPTER`) sind nicht mehr dokumentiert.
- Linux ohne GPU: vor `requirements-finetune.txt` zuerst `pip install torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu`, sonst lädt `pip` mehrere GB CUDA-Bibliotheken.
- `output/` (Adapter, ca. 3 MB, und `results.json` des eigenen Trainings) wird nicht versioniert; ein Adapter wird nicht mitgeliefert. Ohne eigenes Training gilt die gespeicherte Messung `results.json` vom 10.12.2026 (Referenzrechner, Apple MPS).
- Dauer: 440 s auf Apple M1 (MPS), auf reiner CPU hochgerechnet ca. 5 min (M1, 4 Threads); in einer VM ohne GPU nicht gemessen, vorher im Trockenlauf prüfen.
