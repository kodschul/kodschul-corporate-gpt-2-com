# Lab 2.1: Open-Weight-Modelle und Cloud im Vergleich

**Leitfragen:**

<details>
<summary>Welche Daten aus dem eigenen Team dürften auf keinen Fall einen Cloud-Dienst erreichen?</summary>

Konstruktionsdaten, Prüf- und Wartungsberichte, Kundendaten, alles mit Geheimhaltungsvermerk. Für solche Daten kommt nur ein Modell im eigenen Netz in Frage, also ein Open-Weight-Modell auf eigener Hardware; die Regel dafür entsteht in Lab 2.3.

</details>

<details>
<summary>Was kostet es, ein Modell selbst zu betreiben, außer der Hardware?</summary>

Strom, Rechenzentrumsplatz, Updates von Server und Modellen, Überwachung, Ausfallvorsorge, Lizenzprüfung und vor allem Personal, das das alles kann. Dazu kommt das regelmäßige Nachmessen, ob ein neues Modell besser ist.

</details>

<details>
<summary>Woran lässt sich festmachen, dass ein kleineres Modell „gut genug" ist?</summary>

An Messwerten auf den eigenen Aufgaben: Anteil richtiger Ergebnisse, Antwortzeit, Kosten je Anfrage. Die Übung misst genau das für vier Modelle mit denselben zwei Aufgaben.

</details>

- Zwei Fragen getrennt halten: Wo läuft das Modell (Cloud-Dienst oder eigenes Netz)? Sind die Gewichte offen (Open Weight) oder geschlossen? Ob Daten das Haus verlassen, entscheidet nur der Ort; im eigenen Netz laufen nur Open-Weight-Modelle, Hardware und Betrieb sind dann eigene Aufgabe.
- Speicherbedarf ≈ Parameter × Bits je Parameter / 8, plus rund 20 % im Betrieb. Erst Quantisierung auf etwa 4 Bit macht große Modelle lokal bezahlbar.
- „Gut genug" wird gemessen: gleiche Aufgabe, gleiche Prüfung, mehrere Modelle.

## Begriffe

| Begriff | Bedeutung |
| --- | --- |
| Cloud-Modell | Modell, das bei einem Anbieter läuft und per API genutzt wird; die Eingaben gehen dorthin. Sagt nichts über die Gewichte: Mistral Small 4 ist Open Weight und läuft im Kurs trotzdem in der Cloud (über OpenRouter) |
| Geschlossenes Modell | Modell, dessen Gewichte beim Hersteller bleiben; nutzbar nur über dessen API oder Produkte, z. B. GPT-5 mini (OpenAI) oder Claude Sonnet 5.5 (Anthropic) |
| Lizenz Apache 2.0 | freie Open-Source-Lizenz: Nutzung, Änderung und Weitergabe auch kommerziell, mit Lizenz- und Copyright-Hinweis |
| Gemma Terms of Use | eigene Nutzungsbedingungen von Google für Gemma 1–3 mit verbotenen Einsatzzwecken und Pflichten bei Weitergabe |
| Mixture of Experts (MoE) | jede Schicht hat viele Teil-Netze (Experten); ein kleiner Verteiler wählt je Token nur wenige aus. Gegenteil: dichtes Modell, jedes Token läuft durch alle Parameter |
| Aktive Parameter | Parameter, die für ein Token tatsächlich rechnen; bei MoE ein Bruchteil der gesamten |
| Quantisierung | Parameter mit weniger Bits speichern, z. B. 4 statt 16 Bit: viermal kleiner, etwas ungenauer |
| Q4_K_M | 4-Bit-Format mit ca. 4,9 Bit je Parameter; `ollama show` zeigt es als `quantization` |
| VRAM | Arbeitsspeicher der Grafikkarte (GPU); dort muss das Modell für schnelles Rechnen liegen |
| Latenz, Tokens pro Sekunde | Zeit bis zur fertigen Antwort; Ausgabe-Tokens geteilt durch Laufzeit (Tempo eines Modells auf einer Hardware) |

## Cloud oder eigenes Netz, offene oder geschlossene Gewichte

| | Cloud-Dienst (z. B. Mistral Small 4, Open Weight, über OpenRouter) | eigenes Netz (z. B. Granite 4 Micro über Ollama) |
| --- | --- | --- |
| Daten | gehen zum Anbieter | bleiben im Haus |
| Qualität | große Modelle, sehr gut | hängt von der Größe ab, die die eigene Hardware schafft |
| Kosten | je Token (0,15 / 0,60 USD je Mio. Ein-/Ausgabe) | Hardware, Strom, Betrieb; je Anfrage fast nichts |
| Tempo | schnell, abhängig vom Netz | abhängig von GPU oder CPU |
| Kontrolle | Anbieter kann Modell ändern oder abschalten | Version bleibt, solange gewünscht |

Ob die Daten das Haus verlassen, entscheidet der Ort, an dem das Modell läuft, nicht die Lizenz. Offene Gewichte machen den Umzug ins eigene Netz möglich: Mistral Small 4 (119 Mrd. Parameter, Apache 2.0, [Model Card](https://huggingface.co/mistralai/Mistral-Small-4-119B-2603), abgerufen am 10.12.2026) ließe sich auf eigener Hardware betreiben, ein geschlossenes Modell nie. Über OpenRouter (Lab 1.1) laufen auch große Open-Weight-Modelle der Kursfamilien (GPT-OSS 120B/20B, Gemma 3 27B, Granite 4.2 8B, Erweiterung der Übung); Granite 4 Micro und Gemma 3 1B führt OpenRouter nicht, sie laufen lokal. Datenschutz bei OpenRouter: siehe Vertiefung.

## Speicherbedarf und Auswahlkriterien

Faustregel: Speicher ≈ Parameter × Bits je Parameter / 8 (16 Bit: 2 Byte, Q4_K_M: ca. 0,61 Byte), plus rund 20 % im Betrieb; langer Kontext braucht zusätzlich Speicher (Vertiefung).

| Modell | Parameter | 16 Bit | 4 Bit | Download bei Ollama |
| --- | --- | --- | --- | --- |
| Gemma 3 1B | 1,0 Mrd. | 2,0 GB | 0,6 GB | 0,8 GB |
| Granite 4 Micro | 3,4 Mrd. | 6,8 GB | 2,1 GB | 2,1 GB |
| Gemma 3 27B | 27 Mrd. | 54 GB | 16,5 GB | 17 GB |
| GPT-OSS 20B (MoE) | 21 Mrd. | 42 GB | 12,8 GB | 14 GB, „läuft in 16 GB" |
| GPT-OSS 120B (MoE) | 117 Mrd. | 234 GB | 71 GB | 65 GB, „eine 80-GB-GPU" |

_Eigene Rechnung nach der Faustregel, ohne Aufschlag; Downloads laut [Ollama-Bibliothek](https://ollama.com/library), Zitate laut OpenAI (Stand 10.12.2026)._

MoE spart Rechenzeit, nicht Speicher: Alle Experten müssen geladen sein, weil jedes Token andere wählen kann. GPT-OSS 120B rechnet mit 5,1 Mrd. aktiven Parametern, belegt aber den Speicher von 117 Mrd.

Ein Rechner mit 8 GB Arbeitsspeicher ohne GPU lässt Ollama nach Betriebssystem und Editor ca. 4,5–5 GB: genug für Granite 4 Micro, Gemma 3 1B und das Embedding-Modell, nicht für 27B oder GPT-OSS. Auswahl nach Qualität (Anteil richtiger Ergebnisse auf eigenen Aufgaben), Tempo (Latenz, Tokens/s), Datenschutz (Datenklasse, Lab 2.3), Kosten (je Token oder Hardware und Betrieb) sowie Lizenz und Betrieb.

## Typische Fehler

| Symptom | Ursache | Lösung |
| --- | --- | --- |
| `ModuleNotFoundError: No module named 'kestrel'` | venv nicht aktiv oder Paket nicht installiert | im Projektordner `source .venv/bin/activate`, ggf. `pip install -e .` (installiert das Projektpaket `kestrel`) |
| `CLOUD_API_KEY fehlt in .env (OpenRouter). Key eintragen oder LLM_MODE=replay setzen.` | Schlüssel fehlt | Schlüssel in `../.env` oder Fallback |
| lokale Zeilen brauchen 10–60 s | 3B-Modell auf der CPU, erster Aufruf lädt das Modell | abwarten; die Latenz ist Teil des Ergebnisses |
| `gemma3:1b` hat `0/7` | kleines Modell liefert leere Werte | kein Fehler im Skript, sondern Messergebnis |

## Fazit

- Cloud oder lokal ist eine Frage von Datenklasse, Kosten und Betrieb, nicht nur von Qualität.
- Parameterzahl × Bits bestimmt den Speicher; MoE spart Rechenzeit, nicht Speicher.
- Ob ein Modell reicht, zeigt eine Messung mit eigenen Aufgaben.

In der Übung misst ein Skript zwei lokale und zwei Cloud-Modelle an derselben Kestrel-Aufgabe.

## Übung: Modellvergleich mit compare_models.py

**Dauer:** ca. 20 Minuten
**Ändert die Kestrel-Projektbasis?** Ja — `compare_models.py` ist das erste Skript mit dem Hilfspaket `kestrel`; alle weiteren Labs rufen Modelle über `chat()` auf.

### Vorbereitung

Ab diesem Lab ruft der Code Modelle über das gegebene Hilfspaket `kestrel` auf statt direkt über `OpenAI(...)` (Lab 1.1). `chat(messages, endpoint)` schickt die Nachrichten an den Endpunkt aus `../.env` und gibt Text, Tokens und Laufzeit zurück. `endpoint` ist ein Name (`local`, `judge_local`, `cloud`, `cloud_small`) statt Adresse und Schlüssel:

```python
from kestrel.llm import chat

answer = chat([{"role": "user", "content": "Frage"}], "local", temperature=0)
answer.text                  # Antworttext
answer.model                 # Modellname, z. B. granite4:micro
answer.completion_tokens     # Ausgabe-Tokens (prompt_tokens = Eingabe)
answer.seconds               # Laufzeit in Sekunden
```

Im Terminal aus dem Vor-Lab weiterarbeiten (Ordner `playground/`, venv aktiv). In einem neuen Terminal zuerst:

```bash
cd ~/project              # Projektordner; auf dem eigenen Rechner: Ordner project/ der Kursunterlagen
source .venv/bin/activate
cd playground
```

`compare_models.py` stellt jedem Modell zwei Aufgaben. A: Missionsparameter aus einem Auftrag in Kestrel-Kürzeln als JSON lesen (`SM 5,4 | RL 8 | FH 100 | WG 4 | TA 9 | SOC 90`: Startmasse kg, Routenlänge km, Flughöhe m, Wind m/s, Temperatur °C, Ladestand %); `Felder` zählt, wie viele der 7 Werte stimmen (Reisegeschwindigkeit fehlt im Auftrag, Standard 12 m/s). B: Handbuchfrage zur Windgrenze mit mitgeschicktem Abschnitt; `Antwort` ist `ja`, wenn „12 m/s" vorkommt.

```bash
cp ../starters/m02-l01-compare_models.py compare_models.py
python compare_models.py
```

Erwartete Ausgabe (Beispiel; Latenz je Rechner, auf CPU deutlich länger):

```text
Modell                           Felder  Antwort   Latenz  Tokens/s
granite4:micro                      5/7       ja    13.4s       0.0
gemma3:1b                           0/7       ja    11.5s       0.0
```

### Aufgaben

#### Aufgabe 1: Lokales Modell untersuchen

Lass Ollama die Eckdaten des lokalen Arbeitsmodells anzeigen:

```bash
ollama show granite4:micro
```

Erwartete Ausgabe (Anfang):

```text
  Model
    architecture        granite        
    parameters          3.4B           
    context length      131072         
    embedding length    2560           
    quantization        Q4_K_M         
    template source     go_template    

  Capabilities
    completion    
    tools         

  License
    Apache License               
    Version 2.0, January 2004    
```

#### Aufgabe 2: Zwei Cloud-Modelle ergänzen

Ergänze in `compare_models.py` in der Liste `runs` die Einträge `("cloud_small", None)` und `("cloud", None)` (`TODO(Aufgabe 2)`) und starte das Skript:

```bash
python compare_models.py
```

Beispielausgabe (lokale Zeilen live gemessen, Cloud-Zeilen aufgezeichnet; Wortlaut und Werte variieren je Modell und Lauf, Latenz je Rechner):

```text
Modell                           Felder  Antwort   Latenz  Tokens/s
granite4:micro                      5/7       ja    21.7s       0.0
gemma3:1b                           0/7       ja    11.5s       0.0
mistralai/ministral-8b-2512         2/7       ja     1.5s       0.0
mistralai/mistral-small-2603        7/7       ja     2.5s       0.0
```

#### Aufgabe 3: Tokens pro Sekunde berechnen

Ersetze in `compare_models.py` die Zeile `tokens_per_s = 0.0` (`TODO(Aufgabe 3)`): Ausgabe-Tokens beider Aufgaben (`a.completion_tokens + b.completion_tokens`) geteilt durch `seconds`. Jeder Lauf rechnet die lokalen Modelle neu, auf der CPU bis zu einer Minute je Modell; wer Wartezeit sparen will, baut Aufgabe 2 und 3 zusammen ein und startet nur einmal. Starte das Skript:

```bash
python compare_models.py
```

Beispielausgabe (lokale Zeilen live gemessen, Cloud-Zeilen aufgezeichnet; Wortlaut und Werte variieren je Modell und Lauf, Latenz je Rechner):

```text
Modell                           Felder  Antwort   Latenz  Tokens/s
granite4:micro                      5/7       ja    19.1s       6.5
gemma3:1b                           0/7       ja     9.7s      19.1
mistralai/ministral-8b-2512         2/7       ja     1.5s      44.5
mistralai/mistral-small-2603        7/7       ja     2.5s      29.8
```

### Checkpoint

- `ollama show` nennt `parameters 3.4B` und `quantization Q4_K_M`.
- Die Tabelle hat vier Zeilen, zwei lokale und zwei Cloud-Modelle.
- `Tokens/s` ist für jede Zeile größer als 0.

### Abschlusskriterien

- `compare_models.py` vergleicht vier Modelle und berechnet Tokens pro Sekunde.
- Für jedes Modell sind Felder, Antwort, Latenz und Tokens/s ablesbar.

### Erweiterung

Vergleiche die großen Open-Weight-Modelle der Familien GPT-OSS, Gemma 3 und Granite, die OpenRouter betreibt (Liste in `CLOUD_MODELS_OPEN_WEIGHT` in `../.env`):

```bash
python compare_models.py --open-weight
```

Erwartete Ausgabe: dieselbe Tabelle mit den Zeilen `openai/gpt-oss-120b`, `openai/gpt-oss-20b`, `google/gemma-3-27b-it` und `ibm-granite/granite-4.2-8b`; Werte variieren je Modell und Anbieter. Nur mit Schlüssel sinnvoll: Im Replay-Modus stehen in allen vier Zeilen dieselben aufgezeichneten Werte (`7/7 ja 2.5s 30.2`), ohne Aussage über die Modelle.

### Fallback

- Nur der Schlüssel fehlt, Ollama läuft: Lokale Zeilen live messen, Cloud-Zeilen vom Replay-Server holen (spielt aufgezeichnete Antworten ab). Im zweiten Terminal (drei Startzeilen, dann Terminal offen lassen) `python -m kestrel.replay.server` starten, im ersten:

  ```bash
  CLOUD_BASE_URL=http://127.0.0.1:11500/v1 CLOUD_API_KEY=replay python compare_models.py
  ```

  Beispielausgabe nach Aufgabe 3 (lokale Zeilen live gemessen, Cloud-Zeilen aufgezeichnet):

  ```text
  Modell                           Felder  Antwort   Latenz  Tokens/s
  granite4:micro                      5/7       ja    16.1s       7.8
  gemma3:1b                           0/7       ja    11.4s      16.2
  mistralai/ministral-8b-2512         2/7       ja     1.5s      44.8
  mistralai/mistral-small-2603        7/7       ja     2.5s      30.0
  ```

- Kein Netz oder Ollama nicht erreichbar: Das Projekt spielt alle Antworten aus der Aufzeichnung ab (`LLM_MODE=replay`, ab hier für alle Skripte mit `kestrel`):

  ```bash
  LLM_MODE=replay python compare_models.py
  ```

  Ausgabe nach Aufgabe 3 (aufgezeichnet, auch die lokalen Zeilen; sie weichen vom Live-Lauf ab, die Erklärungen in der Lösung gelten für den Live-Lauf):

  ```text
  Modell                           Felder  Antwort   Latenz  Tokens/s
  granite4:micro                      2/7       ja    10.2s       6.3
  gemma3:1b                           2/7     nein     4.1s      15.0
  mistralai/ministral-8b-2512         2/7       ja     1.4s      45.8
  mistralai/mistral-small-2603        7/7       ja     2.5s      30.2
  ```

- Ollama zu langsam: Lokale Zeilen dauern auf CPU bis zu einer Minute je Modell; mit `LLM_MODE=replay` weiterarbeiten.
- Fertiger Stand: `../examples/m02-models-security/compare_models.py`.

## Lösung

### Aufgabe 1: Lokales Modell untersuchen

<details>
<summary>Lösung Aufgabe 1</summary>

`granite4:micro` hat 3,4 Mrd. Parameter im Format Q4_K_M: 3,4 Mrd. × 4,9 Bit / 8 ≈ 2,1 GB, genau die Downloadgröße. Kontext bis 131.072 Tokens, Werkzeugaufrufe (`tools`, Modul 7) und Apache 2.0. Zum Vergleich `ollama show gemma3:1b`: 999,89M Parameter, ebenfalls Q4_K_M, Kontext 32.768, Lizenz „Gemma Terms of Use", Voreinstellungen `temperature 1`, `top_p 0.95` (Lab 1.3).

</details>

### Aufgabe 2: Zwei Cloud-Modelle ergänzen

<details>
<summary>Lösung Aufgabe 2</summary>

```python
runs = [("local", None), ("judge_local", None), ("cloud_small", None), ("cloud", None)]
```

`None` heißt: das Standardmodell des Endpunkts aus `../.env`. Die echten Rohantworten der lokalen Modelle auf Aufgabe A erklären die Punkte:

```text
granite4:micro:  {"takeoff_mass_kg": 5400, "route_length_km": 8, "altitude_m": 100, "wind_ms": 4, "temperature_c": 9, "battery_soc_pct": 90}
gemma3:1b:       {"takeoff_mass_kg": null, "route_length_km": null, …, "cruise_speed_ms": null}
```

Live gemessen am 10.12.2026: Granite liest `5,4` als 5400 (Komma als Tausendertrennzeichen) und lässt die Reisegeschwindigkeit weg, die nur im Handbuch steht: 5 von 7. Gemma 3 1B erkennt die Kürzel nicht und liefert leere Werte: 0 von 7. Die Handbuchfrage (B) schaffen alle, weil der Abschnitt mitgeschickt wird. Im reinen Replay-Modus (`LLM_MODE=replay`) stehen bei den lokalen Modellen andere, aufgezeichnete Werte (2/7); sie sind Platzhalter, keine Messung.

</details>

### Aufgabe 3: Tokens pro Sekunde berechnen

<details>
<summary>Lösung Aufgabe 3</summary>

```python
tokens_per_s = (a.completion_tokens + b.completion_tokens) / max(seconds, 0.01)  # Ausgabe-Tokens pro Sekunde
```

`max(seconds, 0.01)` verhindert eine Division durch null. Im aufgezeichneten Beispiel liest das große Cloud-Modell alle 7 Felder, das kleine Cloud-Modell nur 2; live gemessen liest Granite 4 Micro 5. Die Cloud-Werte sind vorbereitete Beispielantworten, keine Live-Messung; mit eigenem Schlüssel entsteht die echte Tabelle. Tempo: lokal entstanden am 10.12.2026 auf einem Notebook mit Apple Silicon 6–20 Tokens pro Sekunde (auf Rechnern ohne GPU weniger), in der Aufzeichnung der Cloud 30–45. Schon das Tempo von 3B lokal auf der CPU zeigt, warum ernsthafter Eigenbetrieb eine GPU und größere Modelle braucht.

</details>

### Erweiterung

<details>
<summary>Lösung Erweiterung</summary>

Mit `--open-weight` ersetzt das Skript die Liste `runs` durch die Modelle aus `CLOUD_MODELS_OPEN_WEIGHT`, alle über den Endpunkt `cloud` mit anderem Modellnamen (`chat(..., "cloud", model="openai/gpt-oss-20b")`). Das zeigt, was dieselben Familien in voller Größe auf GPU-Servern leisten, bevor eigene Hardware dafür beschafft wird.

</details>

## Vertiefung

### GPT-OSS, Granite 4 und Gemma 3 im Steckbrief

| | GPT-OSS | Granite 4 | Gemma 3 |
| --- | --- | --- | --- |
| Hersteller, erschienen | OpenAI, 05.08.2025 | IBM, 02.10.2025 | Google, 12.03.2025 |
| Größen | 20B (3,6B aktiv), 120B (5,1B aktiv) | Micro 3B bis H-Small 32B (9B aktiv) | 270M, 1B, 4B, 12B, 27B |
| Bauart | MoE: 32 bzw. 128 Experten, 4 aktiv je Token | Micro dicht; H-Varianten hybrid aus Mamba-2 und Transformer (Bild unten), Small/Tiny mit MoE | dicht |
| Lizenz | Apache 2.0 + Nutzungsrichtlinie | Apache 2.0 | Gemma Terms of Use |
| Ollama-Download | 14 GB / 65 GB | Micro 2,1 GB, H-Small 19 GB | 1B 0,8 GB, 27B 17 GB |
| im Kurs | `openai/gpt-oss-120b` über OpenRouter (Lab 1.3) | `granite4:micro` lokal (`local`) | `gemma3:1b` lokal (`judge_local`) |

_Quellen: [OpenAI](https://openai.com/index/introducing-gpt-oss/), [IBM](https://www.ibm.com/new/announcements/ibm-granite-4-0-hyper-efficient-high-performance-hybrid-models), [Google](https://blog.google/technology/developers/gemma-3/), [Gemma Terms](https://gemma.ai/resources/terms/), abgerufen am 10.12.2026. Neuere Generationen: Gemma 4 (31.03.2026 laut [Releaseliste gemma.ai](https://gemma.ai/models/releases.md), Launch-Blog 02.04.2026, Apache 2.0, [Google](https://blog.google/innovation-and-ai/technology/developers-tools/gemma-4/)), Granite 4.1 (29.04.2026, [IBM Research](https://research.ibm.com/blog/granite-4-1-ai-foundation-models)) und 4.2 (25.08.2026, mit Reasoning, [IBM Research](https://research.ibm.com/blog/introducing-granite-4-2))._

<img src="https://www.ibm.com/content/adobe-cms/us/en/new/announcements/ibm-granite-4-0-hyper-efficient-high-performance-hybrid-models/jcr:content/root/table_of_contents/body-article-8/image_1477467573.coreimg.png/1763589874328/granite-4-hybrid-architecture.png" alt="Granite-4.0-Hybridarchitektur: Stapel aus Mamba-2-Blöcken und Attention-Blöcken mit MoE-Block; Zoom auf den MoE-Block mit Router, der auf Experten 0 bis 63 plus zwei Shared-Experten verteilt" width="520" />

_Granite 4.0 H: Mamba-2-Blöcke (Schichtart, die lange Texte mit wenig Speicher verarbeitet) und Attention-Blöcke im Verhältnis 9:1, jeweils mit MoE-Block, in dem ein Router je Token wenige von 64 Experten wählt. Quelle: IBM (https://www.ibm.com/new/announcements/ibm-granite-4-0-hyper-efficient-high-performance-hybrid-models), abgerufen am 10.12.2026._

### Speicherformate und Kontextspeicher

- **FP16** = 16 Bit (2 Byte) je Parameter, das übliche Format beim Training. **Q4_K_M** ist ein 4-Bit-Verfahren von llama.cpp (Open-Source-Programm, das Modelle auf CPU und GPU ausführt; Ollama baut darauf auf) mit ca. 4,9 Bit, also 0,61 Byte je Parameter ([Hugging Face Accelerate](https://huggingface.co/docs/accelerate/usage_guides/model_size_estimator), [llama.cpp quantize](https://github.com/ggml-org/llama.cpp/blob/master/tools/quantize/README.md), abgerufen am 10.12.2026).
- **KV-Cache** = Kontextspeicher: Zwischenergebnisse der Self-Attention (Lab 1.3) für jedes Token im Kontext; er wächst mit der Kontextlänge und der Zahl paralleler Anfragen. Granite 4 Micro: 80 KiB je Token, also 0,31 GiB bei 4096 Tokens, aber 10 GiB bei 128K Kontext (eigene Rechnung nach [NVIDIA](https://developer.nvidia.com/blog/mastering-llm-techniques-inference-optimization/)).

### Datenschutz bei OpenRouter

Prompts speichert OpenRouter nur nach Opt-in; `provider.data_collection: "deny"` lässt nur Anbieter zu, die Eingaben weder speichern noch zum Training nutzen, das Kursprojekt sendet es bei jedem Cloud-Aufruf; `provider.zdr: true` verlangt Zero Data Retention; Routing nur in der EU gibt es erst im Business- oder Enterprise-Plan ([Data Collection](https://openrouter.ai/docs/guides/privacy/data-collection), abgerufen am 10.12.2026).

### Herstellergrafiken

Qualität über Größe: Ein kleineres Modell kann größere schlagen, wenn es gut trainiert ist; Speicherbedarf bei langem Kontext steigt vor allem durch den KV-Cache.

<img src="https://storage.googleapis.com/gweb-developer-goog-blog-assets/images/model-performance-v-size-gemma-3.original.png" alt="Diagramm Model Performance vs. Size: ELO-Score über Modellgröße in Milliarden Parametern, Gemma 3 27B hervorgehoben gegenüber deutlich größeren Modellen wie DeepSeek R1 und Llama 3.1 405B" width="560" />

_Herstellervergleich 03/2025: Qualität (ELO-Wertung aus Nutzervergleichen) über Modellgröße. Quelle: Google Developers Blog (https://developers.googleblog.com/en/introducing-gemma3/), abgerufen am 10.12.2026._

<img src="https://www.ibm.com/content/adobe-cms/us/en/new/announcements/ibm-granite-4-0-hyper-efficient-high-performance-hybrid-models/jcr:content/root/table_of_contents/body-article-8/image_1363588221.coreimg.png/1775575729505/granite-4-0-ram-requirements.png" alt="Blasendiagramm Estimated RAM required in GB in drei Größenklassen Micro, Tiny und Small; Granite-4.0-H-Micro 10,5 GB gegenüber Llama-3.2-3B 63,7 GB; Fußnote FP16, Batch 8, Kontext 64K" width="640" />

_Herstellerangabe zum Speicherbedarf bei langem Kontext (FP16, 8 parallele Anfragen, 64K Tokens). Quelle: IBM (https://www.ibm.com/new/announcements/ibm-granite-4-0-hyper-efficient-high-performance-hybrid-models), abgerufen am 10.12.2026._
