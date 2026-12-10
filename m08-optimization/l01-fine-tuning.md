# Lab 8.1: Gesamtsystem feintunen und Varianten messen

**Leitfragen:**

<details>
<summary>Wann lohnt es sich, einem Modell etwas „beizubringen", statt es ihm jedes Mal mitzugeben?</summary>

Wenn sich das Gelernte selten ändert (Format, Fachsprache, Kürzel wie `SM 5,4 | WG 4`) und sehr viele Anfragen kommen: Eine Erklärung im Prompt kostet bei jeder Anfrage Tokens und Zeit, ein angepasstes Modell bringt sie schon mit.

</details>

<details>
<summary>Was ändert sich am Aufwand, wenn sich die Doku jeden Monat ändert?</summary>

Ein angepasstes Modell müsste jeden Monat neu trainiert und neu geprüft werden. Bei RAG reicht es, den Index neu aufzubauen (`python ingest.py`, wie bei der Drift in Lab 6.3). Wissen, das sich ändert, gehört deshalb in RAG.

</details>

<details>
<summary>Was wiegt schwerer: ein größeres Modell oder ein kleines, das genau eine Aufgabe gut kann?</summary>

Das entscheidet die Messung an denselben Fällen gegen die Schwelle aus Lab 5.4 (`parameter_exakt` ≥ 0,80): Ein größeres Modell trifft ohne Training eher, ein kleines angepasstes ist schneller und braucht weniger Hardware.

</details>

- Erst Prompt, dann RAG, dann Fine-Tuning: Fine-Tuning lohnt für Format, Fachsprache und Kürzel und um ein kleines Modell für genau eine Aufgabe tauglich zu machen; aktuelles Wissen bleibt in RAG.
- LoRA trainiert nur kleine Zusatzgewichte: bei Gemma 3 270M 737 280 von 268,8 Mio. Parametern (0,27 %), 440 s für 300 Schritte auf einem Apple-M-Chip.

## Begriffe

| Begriff | Bedeutung |
| --- | --- |
| Fine-Tuning | Ein fertig trainiertes Modell mit eigenen Beispielen weitertrainieren, damit es eine Aufgabe besser löst. Vergleich: Einarbeitung einer erfahrenen Fachkraft in die Hauskürzel. |
| Basismodell | Unverändertes Ausgangsmodell eines Fine-Tunings, hier Gemma 3 270M (270 Mio. Parameter, kleinstes Modell der Familie aus Lab 2.1); nicht verwechseln mit dem lokalen Arbeitsmodell `granite4:micro`. |
| Datensatz (Chat-Format) | Trainingsbeispiele als JSONL (eine JSON-Zeile je Beispiel), jedes mit Systemprompt, Anfrage und erwarteter Antwort. |
| Verlust (Loss) | Zahl, die misst, wie weit die Ausgabe des Modells von der erwarteten Antwort entfernt ist; Training senkt sie Schritt für Schritt. |
| Trainingsschritt, Epoche | Ein Schritt = ein Beispiel verarbeiten und die Gewichte leicht anpassen. Eine Epoche = einmal durch alle Beispiele. |
| Überanpassung (Overfitting) | Das Modell lernt die Trainingsbeispiele auswendig statt das Muster; erkennbar an Fehlern bei neuen Fällen. |
| LoRA (Low-Rank Adaptation) | Fine-Tuning, bei dem die Originalgewichte eingefroren bleiben und nur zwei kleine Zusatzmatrizen je Schicht trainiert werden. Vergleich: Einlegeblatt im Handbuch statt Neudruck. |
| Adapter | Die gespeicherten LoRA-Zusatzgewichte, hier ca. 3 MB in `finetune/output/adapter`; ohne Basismodell nutzlos. |
| Rang `r` | Größe der Zusatzmatrizen; kleiner Rang = wenige trainierbare Parameter (hier `r=8`). |
| Transformers, PEFT | Python-Bibliotheken von Hugging Face (Plattform für Modelle und Datensätze): Transformers lädt und rechnet Modelle, PEFT (Parameter-Efficient Fine-Tuning) bringt LoRA mit. |
| MPS | Schnittstelle, über die PyTorch (Rechenbibliothek unter Transformers) den Grafikteil von Apple-M-Chips nutzt; `train_lora.py` wählt sie automatisch, wenn vorhanden. |
| Few-Shot | Beispiele aus Anfrage und richtiger Antwort im Prompt mitgeben, ohne zu trainieren; hier per Embedding-Suche aus dem Datensatz geholt (Mini-RAG, Prinzip aus Lab 4.2). |

## Prompt, RAG oder Fine-Tuning

| Ansatz | Was sich ändert | gut für | Aufwand | Grenze |
| --- | --- | --- | --- | --- |
| Prompt | Text vor jeder Anfrage | Regeln, Format, Kürzel erklären | Minuten, jede Anfrage länger | kleines Modell versteht lange Erklärungen schlecht |
| RAG (Lab 4) | passende Abschnitte zur Laufzeit | aktuelles Wissen mit Quelle | Index pflegen | ersetzt kein fehlendes Können des Modells |
| Few-Shot aus RAG | ähnliche Beispiele im Prompt | Formate zeigen statt beschreiben | Beispielsammlung pflegen | jede Anfrage deutlich länger |
| Fine-Tuning (LoRA) | Zusatzgewichte im Modell | Format, Fachsprache, Kürzel; kleines Modell für eine Aufgabe | Datensatz, Training (kleine Modelle auch auf CPU, große auf GPU), neue Prüfung je Änderung | kein Wissensersatz, keine Quellen |
| größeres Modell | Modell tauschen | alles, ohne Training | mehr Hardware, langsamer | VRAM (Grafikspeicher, Lab 2.1) und Latenz |

- Kombination im Betrieb: angepasstes kleines Modell für die Extraktion, RAG für Wissen mit Quellen, Prompt für die Regeln.
- Für Wissen schlägt RAG das Fine-Tuning: Ovadia u. a., „Fine-Tuning or Retrieval?", arXiv 2312.05934, 10.12.2023: „RAG consistently outperforms it".
- Fine-Tuning bei Cloud-Anbietern (Stand 12/2026): OpenAI nimmt ab 15.12.2026 keine neuen Fine-Tuning-Aufträge per Selbstbedienung mehr an; die Cloud-KI-Plattformen Microsoft Foundry und Google Vertex AI bieten es weiter an; Mistral führt es als „deprecated". Für vertrauliche Daten bleibt ohnehin der eigene Rechner.

_Quellen: https://arxiv.org/abs/2312.05934; https://developers.openai.com/api/docs/deprecations; https://learn.microsoft.com/en-us/azure/foundry/fine-tuning/overview; https://docs.cloud.google.com/vertex-ai/generative-ai/docs/models/tune-models; https://docs.mistral.ai/llms/resources/deprecated/finetuning/llms.txt; abgerufen am 10.12.2026._

## LoRA-Zusatzmatrizen in den Attention-Schichten

<img src="https://arxiv.org/html/2106.09685v2/figure1.svg" alt="Abbildung 1 aus dem LoRA-Paper: eingefrorene vortrainierte Gewichte W parallel zu zwei kleinen trainierbaren Matrizen A und B, deren Ausgaben addiert werden" width="320" />

_Quelle: Hu u. a., „LoRA: Low-Rank Adaptation of Large Language Models", arXiv 2106.09685, 17.06.2021 (https://arxiv.org/abs/2106.09685), Abbildung 1, abgerufen am 10.12.2026._

- Jede Schicht rechnet mit einer großen Gewichtsmatrix W (Lab 1.3). LoRA lässt W unverändert und legt zwei schmale Matrizen A und B daneben; die Ausgabe ist W·x + B·A·x. Trainiert werden nur A und B.
- Im Kestrel-Training sitzen die Zusatzmatrizen in den Attention-Schichten (`q_proj`, `k_proj`, `v_proj`, `o_proj`, Self-Attention aus Lab 1.3) mit Rang 8: 737 280 trainierbare Parameter, 0,27 % des Modells.
- Im Original-Paper sank die Zahl trainierbarer Parameter für GPT-3 175B um das 10 000-Fache, der GPU-Speicher auf etwa ein Drittel. QLoRA (Dettmers u. a., 23.05.2023) lädt das Basismodell zusätzlich quantisiert (mit weniger Bits je Gewicht, Lab 2.1) und trainiert so ein 65B-Modell auf einer GPU mit 48 GB.

Der Kern aus `finetune/train_lora.py` (Bibliotheken Transformers und PEFT 0.22, Stand 12/2026):

```python
lora = LoraConfig(r=8, lora_alpha=16, lora_dropout=0.05,               # Rang 8, Skalierung 16
                  target_modules=["q_proj", "k_proj", "v_proj", "o_proj"], task_type="CAUSAL_LM")
model = get_peft_model(model, lora)                                       # Basis einfrieren, A und B anlegen
model.print_trainable_parameters()
...
labels[0, : len(tokenizer(prompt, add_special_tokens=False).input_ids)] = -100   # nur die Antwort lernen
loss = model(input_ids=ids, labels=labels).loss                           # Verlust für dieses Beispiel
loss.backward()                                                           # Richtung der Korrektur berechnen
optimizer.step()                                                          # A und B ein Stück anpassen
```

## Datensatz, Training und Auswertung bei Kestrel

| Baustein | Kestrel |
| --- | --- |
| Aufgabe | Missionsanfrage → 7 Parameter als JSON (Extraktion aus Lab 5.2), auch mit Kestrel-Kürzeln (`SM` Startmasse, `RL` Routenlänge, `FH` Flughöhe, `WG` Wind, `TA` Temperatur, `SOC` Ladestand, `VR` Reisegeschwindigkeit) |
| Datensatz | `finetune/dataset.jsonl`, 150 Beispiele, erzeugt von `make_dataset.py` mit festem Zufallsstartwert: ca. 60 % Kürzel, 40 % Alltagssprache, ca. 10 % ohne Windangabe (Antwort `null`) |
| Training | 2 Epochen × 150 = 300 Schritte, Lernrate 1e-4 (Größe der Anpassung je Schritt) |
| Prüfung | Extraktionsfälle E1–E6 des Golden Set (Lab 5.4), nicht im Datensatz enthalten |
| Ergebnis | gespeicherte Messung `finetune/results.json`: 83 % exakt, 2,7 s je Anfrage (Referenzrechner, 10.12.2026); ein eigenes Training schreibt nach `finetune/output/results.json` |

<img src="../assets/images/m08/lora-verlust.png" alt="Liniendiagramm: Verlust fällt von 0,587 bei Schritt 25 auf 0,001 bei Schritt 75 und liegt in Epoche 2 bei 0,000" width="640" />

_Quelle: eigene Aufnahme, Kestrel-Projekt, 10.12.2026 (Ausgabe von `python finetune/train_lora.py`)._

- Verlust 0,000 in Epoche 2 heißt: Die Trainingsbeispiele sitzen. Ob das Muster sitzt, zeigt erst die Prüfung mit neuen Fällen: E2 („nicht höher als 50 m" bei −6 °C) scheitert, das Modell setzt die Temperatur als Flughöhe ein. Solche Formulierungen fehlen im Datensatz; das ist Überanpassung an dessen Satzmuster.

| Rechner | Training (300 Schritte) | Auswertung `finetune_eval.py` |
| --- | --- | --- |
| Apple M1, Grafikteil (MPS) | 440 s gemessen (10.12.2026) | ja |
| Apple M1, nur CPU mit 4 Threads | 50 Schritte in 49 s gemessen (10.12.2026), hochgerechnet ca. 5 min | ja |
| Linux-VM mit 4 vCPU (virtuelle Prozessorkerne), ohne GPU | nicht gemessen | ja; die Sekunden je Anfrage hängen an der CPU |
| Rechner mit NVIDIA-GPU | nicht gemessen; Standardweg für größere Modelle | ja |

Die Auswertung braucht kein eigenes Training: `finetune_eval.py` übernimmt die Fine-Tune-Zeile aus den gespeicherten Ergebnissen. Ein Adapter wird nicht mitgeliefert. Das Training ist optional und dauert auf einem Apple M1 ca. 7 min (Tabelle oben). Ein eigener Trainingslauf schreibt nach `finetune/output/results.json` und überschreibt die mitgelieferte `finetune/results.json` nie; `finetune_eval.py` nimmt die eigene Messung, wenn sie existiert, sonst die mitgelieferte, und nennt die Datei in der Ausgabe. Wer selbst trainiert, braucht zusätzlich `requirements-finetune.txt` (PyTorch, Transformers, PEFT) und ca. 1 GB Download für das Basismodell. Bei Modellen mit einigen Milliarden Parametern führt kein Weg an einer GPU vorbei: Googles QLoRA-Anleitung für Gemma 4 E2B (Nachfolger von Gemma 3, 31.03.2026 laut Releaseliste gemma.ai, Launch-Blog 02.04.2026, Apache 2.0; „E2B" steht für effektiv rund 2 Mrd. Parameter) nennt „under 10 GB of VRAM" (https://gemma.ai/tuning/qlora.md, abgerufen am 10.12.2026).

- Warum nicht über Ollama: Ollama lädt keine LoRA-Adapter mehr (`ADAPTER` entfernt, Code seit 15.09.2026); der Import des zusammengeführten Gemma-3-Modells scheiterte mit Ollama 0.40.21 auf dem Mac (`Error: unsupported MLX architecture: model "Gemma3ForCausalLM"`, geprüft 10.12.2026). Deshalb rechnet `train_lora.py` die Prüfung direkt in Python mit Transformers und PEFT.

_Quellen: Ollama `server/create.go` und Modelfile-Doku (https://github.com/ollama/ollama/blob/main/server/create.go, https://docs.ollama.com/modelfile); PEFT (https://github.com/huggingface/peft); QLoRA (https://arxiv.org/abs/2305.14314); abgerufen am 10.12.2026._

## Typische Fehler

| Symptom | Ursache | Lösung |
| --- | --- | --- |
| Zeile `Basis gemma3:270m: übersprungen (…)` statt eines Werts | Modell fehlt in Ollama | `ollama pull gemma3:270m` (bzw. `granite4:micro`) |
| Zeile `Fine-Tune gemma3:270m + LoRA *` fehlt in der Rangliste | `../finetune/results.json` fehlt | Datei aus dem Kursprojekt wiederherstellen |
| Fine-Tune-Zeile zeigt andere Werte als 83 % / 2,7 s, Ausgabe nennt `Fine-Tune aus finetune/output/results.json` | auf diesem Rechner lief ein eigenes Training | erwartet; zurück zur mitgelieferten Messung: `rm ../finetune/output/results.json` |
| `finetune_eval.py` läuft mehrere Minuten | 4 Varianten × 6 Fälle auf CPU; Granite 4 Micro braucht je Anfrage am längsten | abwarten, nicht neu starten (sonst doppelte MLflow-Läufe); je Fall erscheint ein Punkt |
| Beim ersten Lauf zusätzliche Zeilen `INFO mlflow.store.db.utils: Creating initial MLflow database tables...` und `Experiment with name 'kestrel-finetune' does not exist. Creating a new experiment.` | MLflow legt `mlflow.db` bzw. das Experiment neu an | erwartet, kein Fehler |
| Zeile `INFO mlflow.agent.hint: Load the mlflow-trace-instrumentation skill …` vor einer Abfrage per Python | Hinweis von MLflow 3.18 für KI-Assistenten | harmlos; `MLFLOW_DISABLE_AGENT_HINT=1` vor den Befehl setzen |
| `train_lora.py` meldet `google/gemma-3-270m-it nicht ladbar, nutze unsloth/gemma-3-270m-it` | Originalgewichte bei Hugging Face nur nach Login und Lizenzbestätigung | erwartet; die Kopie enthält dieselben Gewichte |
| `pip` lädt auf Linux mehrere GB CUDA-Bibliotheken | PyTorch-Standardpaket bringt CUDA mit (Rechenschnittstelle für NVIDIA-GPUs) | vorher `pip install torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu` |
| Browser zeigt `403 Forbidden` (macOS) | Oberfläche ohne `--port 5001` gestartet; auf Port 5000 antwortet der AirPlay-Empfänger | Oberfläche beenden (`Strg+C`), mit `--port 5001` neu starten, http://127.0.0.1:5001 öffnen |
| `Address already in use` beim Start der Oberfläche | Port 5001 ist belegt (z. B. läuft die Oberfläche aus Lab 6.1 noch) | die laufende Oberfläche weiter nutzen und im Browser neu laden, oder `--port 5002` und http://127.0.0.1:5002 |
| Oberfläche zeigt „Send your first trace" statt der Läufe | Ansicht „GenAI" aktiv (Lab 6.1) | oben links auf **Model training** umschalten |

## Fazit

- Reihenfolge: Prompt → RAG → Fine-Tuning; jede Stufe wird mit denselben Fällen gemessen, nicht geschätzt.
- LoRA macht aus einem 270M-Modell, das ohne Hilfe 0 % schafft, einen Extraktor mit 83 %; trainiert werden 0,27 % der Gewichte.
- Ein 270M-Modell trainiert in Minuten auch ohne GPU; ab einigen Mrd. Parametern braucht es eine GPU. Die Auswertung läuft überall; Wissen bleibt in RAG.

In der Übung laufen alle Varianten gegen die Extraktionsfälle des Golden Set und landen als Läufe in MLflow.

## Übung: Basis, Prompt, RAG und Fine-Tune gegeneinander messen

**Dauer:** ca. 35 Minuten
**Ändert die Kestrel-Projektbasis?** Ja — `finetune_eval.py` und neue Läufe in `mlflow.db`; Modul 9 baut nicht darauf auf.

### Vorbereitung

Im Terminal aus dem Vor-Lab weiterarbeiten (Ordner `playground/`, venv aktiv). In einem neuen Terminal zuerst:

```bash
cd ~/project              # Projektordner; auf dem eigenen Rechner: Ordner project/ der Kursunterlagen
source .venv/bin/activate
cd playground
```

Wiedereinstieg, falls Modul 7 nicht abgeschlossen ist:

```bash
cp -r ../examples/m07-tools-mcp/. .
```

Ollama läuft. Im Arbeitsordner liegt `checks.py` aus Lab 5.2 (liefert Prompt `EXTRACT` und JSON-Schema `SCHEMA`). Starter kopieren und die lokalen Modelle prüfen:

```bash
cp ../starters/m08-l01-finetune_eval.py finetune_eval.py
ollama list
```

Erwartete Ausgabe (Spalte `MODIFIED` variiert):

```text
NAME                      ID              SIZE      MODIFIED
granite4:micro            89962fcc7523    2.1 GB    About an hour ago
gemma3:270m               e7d36fb2c3b3    291 MB    2 hours ago
gemma3:1b                 97558784bdc9    806 MB    2 hours ago
granite-embedding:278m    1a37926bf842    562 MB    2 hours ago
```

`finetune_eval.py` misst vier Varianten über Ollama (Endpunkt `local`) und übernimmt die fünfte aus den gespeicherten Ergebnissen `../finetune/results.json` (nach einem eigenen Training aus `../finetune/output/results.json`):

| Variante | Modell | Systemprompt | Beispiele im Prompt |
| --- | --- | --- | --- |
| Basis gemma3:270m | `gemma3:270m` | `EXTRACT` aus Lab 5.2 | – |
| Prompt mit Kürzeln | `gemma3:270m` | `EXTRACT` + Kürzel-Erklärung `GLOSSARY` | – |
| Prompt + Beispiele aus RAG | `gemma3:270m` | wie oben | 3 ähnlichste Beispiele aus `dataset.jsonl` |
| Granite 4 Micro + Prompt | `granite4:micro` | `EXTRACT` + `GLOSSARY` | – |
| Fine-Tune gemma3:270m + LoRA | Gemma 3 270M + Adapter | `EXTRACT` | – (gemessen von `train_lora.py`) |

### Aufgaben

#### Aufgabe 1: Datensatz ansehen

Zähle die Trainingsbeispiele und lass das erste schön formatiert ausgeben:

```bash
wc -l ../finetune/dataset.jsonl
head -n 1 ../finetune/dataset.jsonl | python -m json.tool --no-ensure-ascii
```

Erwartete Ausgabe (`wc -l` rückt die Zahl unter macOS mit Leerzeichen ein):

```text
150 ../finetune/dataset.jsonl
{
    "messages": [
        {
            "role": "system",
            "content": "Lies die Missionsparameter aus der Anfrage. Übernimm Zahlen und Einheiten genau wie im Text. Fehlt eine Angabe, setze null. Fehlt die Reisegeschwindigkeit, setze 12."
        },
        {
            "role": "user",
            "content": "Auftrag Brücke B12: RL 1 | FH 80 | WG 3 | TA 4 | SOC 60 | SM 5,5"
        },
        {
            "role": "assistant",
            "content": "{\"takeoff_mass_kg\": 5.5, \"route_length_km\": 1, \"altitude_m\": 80, \"wind_ms\": 3, \"temperature_c\": 4, \"battery_soc_pct\": 60, \"cruise_speed_ms\": 12}"
        }
    ]
}
```

#### Aufgabe 2: Messung des Trainings

Lies die Messung des Fine-Tunings aus dem Training:

```bash
cat ../finetune/results.json
```

Erwartete Ausgabe:

```text
{
 "name": "Fine-Tune gemma3:270m + LoRA",
 "basis": "unsloth/gemma-3-270m-it",
 "geraet": "mps",
 "datum": "2026-12-10",
 "parameter_exakt": 0.83,
 "sekunden_je_anfrage": 2.7
}
```

#### Aufgabe 3: Varianten messen

Miss alle Varianten mit den Extraktionsfällen E1–E6. **Dauer:** 24 Modellaufrufe über Ollama; auf dem Referenzrechner (Apple Silicon) 2 bis 8 Minuten je nach Last, in einer VM ohne Grafikkarte 8–15 Minuten. Je Fall erscheint ein Punkt, je Variante eine Zeile; den Lauf nicht abbrechen. In der Wartezeit Aufgabe 4 vorbereiten (zweites Terminal) und die Deutung der Varianten in der Tabelle oben lesen; Erweiterung 1 erst nach dem Lauf starten (sie nutzt dieselben Modelle).

```bash
python finetune_eval.py
```

Erwartete Ausgabe (lokal live über Ollama, Referenzrechner Apple Silicon, 10.12.2026, Laufzeit 1 min 58 s; die Prozentwerte kamen in drei Läufen gleich heraus, die Sekunden hängen von Rechner und Last ab, z. B. 8,4 bis 17,4 s je Anfrage für Granite 4 Micro):

```text
4 Varianten × 6 Extraktionsfälle über Ollama, ein Punkt je Fall:
[1/4] Basis gemma3:270m              ...... 0/6 exakt · 21 s
[2/4] Prompt mit Kürzeln             ...... 0/6 exakt · 17 s
[3/4] Prompt + Beispiele aus RAG     ...... 1/6 exakt · 12 s
[4/4] Granite 4 Micro + Prompt       ...... 6/6 exakt · 59 s
Fine-Tune aus finetune/results.json

Rang  Variante                        exakt  s/Anfrage
1     Granite 4 Micro + Prompt         100%        9.9
2     Fine-Tune gemma3:270m + LoRA *    83%        2.7
3     Prompt + Beispiele aus RAG        17%        2.0
4     Prompt mit Kürzeln                 0%        2.9
5     Basis gemma3:270m                  0%        3.5
* gemessen von finetune/train_lora.py (Transformers + PEFT, ohne Ollama), Datei siehe oben
```

#### Aufgabe 4: Läufe in MLflow vergleichen

Vergleiche die fünf Läufe in MLflow (aus Lab 6.1). Läuft die Oberfläche aus Lab 6.1 noch, genügt es, http://127.0.0.1:5001 im Browser neu zu laden (in einer Browser-IDE über die Port-Weiterleitung der IDE öffnen, Bereich „Ports“, Port 5001); sonst in einem zweiten Terminal (venv aktiv, Ordner `playground/`) starten:

```bash
mlflow ui --backend-store-uri sqlite:///mlflow.db --port 5001
```

Erwartete Ausgabe (gekürzt):

```text
INFO:     Uvicorn running on http://127.0.0.1:5001 (Press CTRL+C to quit)
```

Öffne http://127.0.0.1:5001, schalte oben links auf **Model training** (wie in Lab 6.1), öffne **Experiments** → `kestrel-finetune` → **Runs**, markiere alle fünf Läufe und klicke **Compare**. Beende MLflow danach mit `Strg+C`.

### Checkpoint

- `dataset.jsonl` hat 150 Zeilen; jede enthält Systemprompt, Anfrage und erwartetes JSON.
- Die Rangliste zeigt fünf Varianten mit `exakt` und `s/Anfrage`; die Zeile mit `*` stammt aus der Datei, die die Ausgabe nennt (ohne eigenes Training `finetune/results.json`).
- MLflow zeigt im Experiment `kestrel-finetune` fünf Läufe mit den Kennzahlen `parameter_exakt` und `sekunden_je_anfrage`.

<img src="../assets/images/m08/varianten-vergleich.png" alt="Zwei Balkendiagramme: Parameter exakt Granite 4 Micro 100 %, Fine-Tune 83 %, Prompt plus Beispiele 17 %, Prompt mit Kürzeln und Basis 0 %; Sekunden je Anfrage 8,4, 2,7, 1,7, 2,5 und 3,1" width="720" />

_Quelle: eigene Aufnahme, Kestrel-Projekt, 10.12.2026 (Ausgabe von `python finetune_eval.py` auf dem Referenzrechner, Apple Silicon)._

### Abschlusskriterien

- `python finetune_eval.py` läuft durch und gibt die Rangliste aus.
- Fünf Läufe stehen in MLflow und lassen sich vergleichen.

### Erweiterung 1: Eigene Kürzel-Anfrage an zwei Modelle (ohne Training)

Schicke eine eigene Anfrage mit Kestrel-Kürzeln an das kleinste und an das größere lokale Modell, beide mit dem Basis-Prompt `EXTRACT` (ca. 15 s):

```bash
python -c "from checks import EXTRACT, SCHEMA; from kestrel.llm import chat; q = 'Inspektion Mast 7: SM 5,2 | RL 4 | FH 60 | WG 5 | TA 8 | SOC 95'; [print(m, chat([{'role': 'system', 'content': EXTRACT}, {'role': 'user', 'content': q}], 'local', model=m, temperature=0, response_format=SCHEMA).text) for m in ('gemma3:270m', 'granite4:micro')]"
```

Erwartete Ausgabe (lokal live über Ollama, Referenzrechner Apple Silicon, 10.12.2026; gekürzt auf die abweichende Zeile):

```text
gemma3:270m {
  ...
  "temperature_c": 20,
  ...
granite4:micro {
  ...
  "temperature_c": 8,
  ...
```

Ändere danach die Anfrage `q` (eigene Werte, ein Kürzel weglassen) und vergleiche erneut.

### Erweiterung 2: Eigenes Trainingsbeispiel

Ergänze den Datensatz um ein eigenes Beispiel mit Kestrel-Kürzeln und trainiere neu. Das Beispiel unten zielt auf die Lücke aus der Prüfung (Formulierung „nicht höher als"); weitere Zeilen, bis zu fünf, folgen demselben Muster (system = Text von `EXTRACT`, user = Anfrage, assistant = JSON der 7 Parameter):

```bash
echo '{"messages": [{"role": "system", "content": "Lies die Missionsparameter aus der Anfrage. Übernimm Zahlen und Einheiten genau wie im Text. Fehlt eine Angabe, setze null. Fehlt die Reisegeschwindigkeit, setze 12."}, {"role": "user", "content": "Kontrollflug Halle 3 bei Frost: RL 3 | nicht höher als 40 m | WG 2 | TA -4 | SOC 90 | SM 4,9"}, {"role": "assistant", "content": "{\"takeoff_mass_kg\": 4.9, \"route_length_km\": 3, \"altitude_m\": 40, \"wind_ms\": 2, \"temperature_c\": -4, \"battery_soc_pct\": 90, \"cruise_speed_ms\": 12}"}]}' >> ../finetune/dataset.jsonl
wc -l ../finetune/dataset.jsonl
```

Erwartete Ausgabe:

```text
151 ../finetune/dataset.jsonl
```

Optional, nur mit installierter `requirements-finetune.txt` (Apple-Chip, GPU oder ausreichend schnelle CPU; in einer VM ohne GPU nicht gemessen): danach das Training starten (im Projektordner, ca. 7 min auf Apple MPS). Es schreibt die eigene Messung nach `finetune/output/results.json`; `finetune_eval.py` nimmt sie beim nächsten Lauf statt der mitgelieferten. `python finetune/make_dataset.py` stellt die 150 Original-Beispiele wieder her, `rm finetune/output/results.json` die mitgelieferte Messung:

```bash
cd ..
python finetune/train_lora.py
```

Erwartete Ausgabe mit den 150 Original-Beispielen (gekürzt, Apple MPS; Verlustwerte und Zeiten variieren, mit eigenen Beispielen auch die Prüfergebnisse):

```text
google/gemma-3-270m-it nicht ladbar, nutze unsloth/gemma-3-270m-it
trainable params: 737,280 || all params: 268,835,456 || trainable%: 0.2742
Epoche 1 · Schritt   25 · Verlust 0.587 · 38 s
Epoche 1 · Schritt   50 · Verlust 0.193 · 75 s
...
Epoche 2 · Schritt  300 · Verlust 0.000 · 439 s
Training fertig nach 440 s, Adapter in finetune/output/adapter

E1 richtig  {"takeoff_mass_kg": 5.8, "route_length_km": 12, "altitude_m": 80, "wind_ms": 6, "temperature_c": 14, "battery_
E2 falsch   {"takeoff_mass_kg": 5.1, "route_length_km": 7, "altitude_m": -6, "wind_ms": 3, "temperature_c": -6, "battery_s
...
parameter_exakt 83% · 2.7 s je Anfrage -> finetune/output/results.json
```

### Fallback

- Fehlt ein Ollama-Modell oder ist die CPU zu langsam: die Rangliste oben und die gespeicherten Ergebnisse `../finetune/results.json` nutzen.
- Ohne Ollama: `LLM_MODE=replay python finetune_eval.py` (aus Lab 2.1) ersetzt die vier Ollama-Varianten durch aufgezeichnete Profile. Die Rangliste weicht dann ab: Prompt + Beispiele aus RAG 100 %, Granite 4 Micro 100 %, Fine-Tune 83 % (aus `results.json`), Prompt mit Kürzeln 50 %, Basis 0 %. Die Reihenfolge Basis → Prompt → Beispiele bleibt, die Zahlen sind keine Messung; für den Vergleich die Live-Rangliste aus Aufgabe 3 nutzen.
- `finetune_eval.py` läuft nicht: `cp ../examples/m08-optimization/finetune_eval.py .` und Aufgabe 3 wiederholen.

## Lösung

### Aufgabe 1: Datensatz ansehen

<details>
<summary>Lösung Aufgabe 1</summary>

150 Beispiele im Chat-Format: `system` = derselbe Prompt wie `EXTRACT` in `checks.py`, `user` = Anfrage (hier mit Kürzeln und Dezimalkomma „5,5"), `assistant` = erwartetes JSON mit 7 Feldern und Dezimalpunkt `5.5`. Genau diese Umwandlung von Kürzel und Komma in Feld und Punkt soll das Modell lernen.

</details>

### Aufgabe 2: Messung des Trainings

<details>
<summary>Lösung Aufgabe 2</summary>

`parameter_exakt` 0,83 = 5 von 6 Fällen mit allen 7 Feldern exakt; 2,7 s je Anfrage auf `mps` (Apple-M-Chip). `basis` zeigt die frei ladbare Kopie der Gemma-Gewichte. Die Zeile übernimmt `finetune_eval.py` als fünfte Variante, weil das Fine-Tune nicht über Ollama läuft.

</details>

### Aufgabe 3: Varianten messen

<details>
<summary>Lösung Aufgabe 3</summary>

| Variante | exakt | Deutung |
| --- | --- | --- |
| Basis gemma3:270m | 0 % | kennt die Kürzel nicht und überliest das Dezimalkomma |
| Prompt mit Kürzeln | 0 % | die Erklärung im Prompt hilft dem 270M-Modell nicht |
| Prompt + Beispiele aus RAG | 17 % | gezeigte Beispiele helfen etwas mehr als beschriebene Regeln |
| Fine-Tune gemma3:270m + LoRA | 83 % | besteht die Schwelle 0,80; schnell, weil klein |
| Granite 4 Micro + Prompt | 100 % | 3 Mrd. Parameter, rund 11-mal größer, liest Kürzel mit Erklärung; deutlich langsamer je Anfrage |

- Sekunden: Die Zeit des Fine-Tunes stammt aus Transformers auf Apple MPS (`results.json`), die übrigen aus Ollama. Das zeigt die Größenordnung, ist aber kein exakter Vergleich.
- Kosten: Alle Varianten laufen lokal, je Anfrage fällt nur Strom an. Kosten entstehen beim Fine-Tune für Datensatz und Training, beim größeren Modell für Hardware (Arbeitsspeicher, Lab 9.1).

Entscheidung: Läuft die Extraktion sehr oft auf schwacher Hardware, lohnt das angepasste kleine Modell; zählt jede einzelne Anfrage (Sicherheit), das größere Modell plus Prüfschichten aus Modul 5. Wissen aus der Doku kommt in beiden Fällen weiter über RAG.

</details>

### Aufgabe 4: Läufe in MLflow vergleichen

<details>
<summary>Lösung Aufgabe 4</summary>

Die Vergleichsansicht zeigt je Lauf die Parameter `model`, `prompt`, `rag_beispiele` (beim Fine-Tune zusätzlich `lora`) und die Kennzahlen. Dieselbe Abfrage per Python (`MLFLOW_DISABLE_AGENT_HINT=1` blendet eine Hinweiszeile von MLflow aus):

```text
$ MLFLOW_DISABLE_AGENT_HINT=1 python -c "import mlflow; mlflow.set_tracking_uri('sqlite:///mlflow.db'); print(mlflow.search_runs(experiment_names=['kestrel-finetune'])[['tags.mlflow.runName','params.model','metrics.parameter_exakt']].to_string(index=False))"
         tags.mlflow.runName            params.model  metrics.parameter_exakt
Fine-Tune gemma3:270m + LoRA unsloth/gemma-3-270m-it                 0.830000
    Granite 4 Micro + Prompt          granite4:micro                 1.000000
  Prompt + Beispiele aus RAG             gemma3:270m                 0.166667
          Prompt mit Kürzeln             gemma3:270m                 0.000000
           Basis gemma3:270m             gemma3:270m                 0.000000
```

</details>

### Erweiterung 1: Eigene Kürzel-Anfrage an zwei Modelle

<details>
<summary>Lösung Erweiterung 1</summary>

Beide Modelle lesen Masse, Strecke, Höhe, Wind und Ladestand richtig; Gemma 3 270M setzt aber für `TA 8` den Wert 20 °C ein (falsch, aber zulässig), Granite 4 Micro liest 8 °C. Dasselbe Muster wie in der Rangliste: Das 270M-Modell versteht die Kürzel ohne Training nur teilweise, und ein einzelner falscher Wert macht die Extraktion für `parameter_exakt` falsch. Die Prüfschichten aus Lab 5.2 fangen 20 °C nicht ab (zulässiger Wert); genau hier helfen Fine-Tuning oder ein größeres Modell.

</details>

### Erweiterung 2: Eigenes Trainingsbeispiel

<details>
<summary>Lösung Erweiterung 2</summary>

Die Zeile ist gültiges JSON in derselben Form wie die 150 Beispiele; geprüft mit Python:

```text
$ tail -n 1 ../finetune/dataset.jsonl | python -c "import json, sys; d = json.loads(sys.stdin.read()); print(json.loads(d['messages'][2]['content']))"
{'takeoff_mass_kg': 4.9, 'route_length_km': 3, 'altitude_m': 40, 'wind_ms': 2, 'temperature_c': -4, 'battery_soc_pct': 90, 'cruise_speed_ms': 12}
```

- Das Beispiel zeigt dem Modell die Formulierung „nicht höher als 40 m" zusammen mit einer Minustemperatur, genau die Lücke, an der E2 scheitert. Ob E2 danach sitzt, zeigt erst ein neues Training mit der Prüfung E1–E6; mehrere Varianten desselben Musters (bis zu fünf) erhöhen die Chance, weil ein einzelnes Beispiel unter 151 wenig Gewicht hat.
- Ohne neues Training ändert die Zeile nichts: `finetune_eval.py` liest weiter die mitgelieferte Messung `finetune/results.json`. Ein neues Training schreibt nach `finetune/output/results.json`; erst dann zeigt die Rangliste die eigene Messung.
- `python finetune/make_dataset.py` (im Projektordner) stellt die 150 Original-Beispiele wieder her.

</details>

## Vertiefung

- Weg in den Betrieb mit Ollama (Stand 12/2026): Adapter in das Basismodell einrechnen (`merge_and_unload()` in PEFT), mit `convert_hf_to_gguf.py` aus llama.cpp (Open-Source-Programm, auf dem Ollama für solche Modelle aufbaut) in das Dateiformat GGUF umwandeln (Modelldatei für llama.cpp und Ollama), optional quantisieren (Lab 2.1), dann `FROM ./model.gguf` in einer Modelfile (Bauanleitung für ein Ollama-Modell) und `ollama create`. Quelle: Gemma-Doku „Export" (https://gemma.ai/tuning/export.md), abgerufen am 10.12.2026.
- Unsloth (Apache 2.0) beschleunigt LoRA-Training auf GPUs und exportiert direkt nach GGUF; Herstellerangabe „2× faster with 70% less VRAM". Quelle: https://unsloth.ai/docs, abgerufen am 10.12.2026.
- Gemma 4 (31.03.2026 laut Releaseliste gemma.ai, Launch-Blog 02.04.2026, Apache 2.0) ist ohne Hugging-Face-Freigabe ladbar; die aktuellen Tuning-Anleitungen von Google nutzen Gemma 4 E2B. Quelle: https://gemma.ai/models/releases.md, abgerufen am 10.12.2026.

## Spickzettel Modul 8

| Befehl | Wirkung |
| --- | --- |
| `head -n 1 ../finetune/dataset.jsonl \| python -m json.tool --no-ensure-ascii` | ein Trainingsbeispiel lesbar anzeigen |
| `python finetune/make_dataset.py` | Datensatz neu erzeugen (150 Beispiele, fester Zufallsstartwert; im Projektordner) |
| `python finetune/train_lora.py` | optional: LoRA-Training mit Verlust alle 25 Schritte, danach Prüfung E1–E6 und `finetune/output/results.json` (im Projektordner; braucht `requirements-finetune.txt`) |
| `python finetune_eval.py` | Basis, Prompt, Few-Shot aus RAG, Granite 4 Micro und Fine-Tune messen, Rangliste, je Variante ein MLflow-Lauf |
| `wc -l ../finetune/dataset.jsonl` | Zahl der Trainingsbeispiele (eine Zeile je Beispiel) |
| `mlflow ui --backend-store-uri sqlite:///mlflow.db --port 5001` | Läufe vergleichen unter http://127.0.0.1:5001 (Model training → Experiments → `kestrel-finetune`) |
| `ollama pull gemma3:270m` | fehlendes Basismodell laden |

| Frage | Antwort |
| --- | --- |
| Wissen ändert sich, Quelle nötig | RAG |
| Format, Kürzel, Fachsprache | erst Prompt und Beispiele, dann Fine-Tuning |
| kleines Modell für genau eine Aufgabe, viele Anfragen | Fine-Tuning mit LoRA |
| keine Zeit für Daten und Training, Hardware vorhanden | größeres Modell |
| LoRA-Ablauf | Datensatz (Chat-Format) → Basismodell laden → `LoraConfig` + `get_peft_model` → trainieren (Verlust beobachten) → mit neuen Fällen prüfen → Adapter speichern |
