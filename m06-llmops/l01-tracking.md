# Lab 6.1: MLOps-Kreislauf und Experiment-Tracking

**Leitfragen:**

<details>
<summary>Was müsste festgehalten werden, um ein Ergebnis von vor drei Monaten exakt nachzustellen?</summary>

Bei einem LLM-System: Modellname und Endpunkt, Prompt im Wortlaut, Konfiguration des Retrievals (Chunk-Größe, `top_k`), Stand der Doku im Index und die damals gemessenen Kennzahlen. Fehlt eines davon, lässt sich das Ergebnis nicht reproduzieren (wieder genauso erzeugen).

</details>

<details>
<summary>Welche Software im eigenen Haus geht nur nach Freigabe in Betrieb, und wie läuft das ab?</summary>

Typisch sind Rechenwerkzeuge mit Sicherheitsbezug: Version festhalten, gegen Referenzfälle prüfen, Freigabe durch eine verantwortliche Person, dokumentieren. Für LLM-Systeme gilt derselbe Ablauf; die Referenzfälle sind das Golden Set aus Lab 5.4.

</details>

- MLOps heißt: ein KI-System betreiben wie Software, also reproduzieren, prüfen, freigeben, betreiben, verbessern.
- Bei LLM-Systemen wird selten ein Modell trainiert; versioniert und verglichen werden Prompt, Modell, Index und Konfiguration.
- Experiment-Tracking speichert jeden Lauf mit Parametern, Kennzahlen und Dateien; MLflow zeigt die Läufe nebeneinander.

## Begriffe

| Begriff | Bedeutung |
| --- | --- |
| MLOps | Arbeitsweise, mit der Systeme mit Modellen wie Software betrieben werden: Versionen festhalten, automatisch testen, freigeben, überwachen (laut Google Cloud „Entwicklung und Betrieb von ML-Systemen vereinen") |
| Experiment-Tracking | Jeden Versuch mit seinen Einstellungen und Ergebnissen automatisch festhalten, wie ein Laborbuch, das sich selbst schreibt |
| MLflow | Open-Source-Plattform für Experiment-Tracking und Modellverwaltung (Apache-2.0, seit 2020 bei der Linux Foundation, einer Stiftung für Open-Source-Projekte; im Kurs Version 3.18.1 vom 09.12.2026) |
| Experiment | Sammelmappe in MLflow für zusammengehörige Läufe, hier `kestrel-gpt` |
| Lauf (Run) | Ein Versuch: eine Auswertung mit einer bestimmten Konfiguration |
| Parameter (in MLflow) | Einstellung, mit der ein Lauf gestartet wurde (Endpunkt, Modell, `top_k`, Chunk-Größe, Prompt-Datei). Nicht zu verwechseln mit den Modell-Parametern aus Lab 1.1 (gelernte Zahlen im Modell) oder den Missionsparametern aus Lab 5.1 (Masse, Wind …) |
| Metrik | Messwert eines Laufs, hier die vier Golden-Set-Kennzahlen aus Lab 5.4 |
| Artefakt | Datei, die an einem Lauf hängt, hier `prompt.md` im Wortlaut |
| Tag | Freie Markierung an einem Lauf, z. B. `kandidat = ja` |
| `mlflow.db` | Datei, in der MLflow alle Läufe speichert (eine Datenbank in einer einzigen Datei, kein Server nötig) |

## MLOps-Kreislauf für KestrelGPT

Der Modellaufruf ist nur ein kleiner Teil des Systems; den meisten Aufwand machen Daten, Konfiguration, Tests und Betrieb. MLOps ordnet diese Arbeit als Kreislauf, für KestrelGPT so:

```mermaid
flowchart LR
    A[Entwickeln<br/>Prompt, Modell, Index] --> B[Evaluieren<br/>Golden Set, Lab 5.4]
    B --> C[Freigeben<br/>Release-Gate, Lab 6.2]
    C --> D[Bereitstellen<br/>Service, Lab 6.2]
    D --> E[Überwachen<br/>Monitoring, Lab 6.3]
    E --> F[Verbessern<br/>Drift beheben]
    F --> A
```

Bei KestrelGPT wird kein Modell trainiert. Versioniert und verglichen werden Prompt, Modellname, `top_k`, Chunk-Größe und der Doku-Stand im Index; gemessen wird mit den Golden-Set-Kennzahlen aus Lab 5.4.

## Experiment-Tracking mit MLflow

`track.py` macht aus einer Golden-Set-Auswertung einen MLflow-Lauf. Sechs Aufrufe genügen:

| Zeile in `track.py` | Wirkung |
| --- | --- |
| `mlflow.set_tracking_uri("sqlite:///mlflow.db")` | Läufe in der Datei `mlflow.db` im Arbeitsordner speichern (kein Server nötig) |
| `mlflow.set_experiment("kestrel-gpt")` | Experiment wählen, beim ersten Mal anlegen |
| `with mlflow.start_run(run_name=…):` | neuen Lauf öffnen; Name = die Überschreibungen auf der Kommandozeile, sonst `standard` |
| `mlflow.log_params({...})` | Endpunkt, Modellname aus `.env`, `top_k`, `chunk_tokens`, `prompt_file` speichern |
| `mlflow.log_metrics(metrics)` | die vier Kennzahlen aus `evaluate()` speichern (Aufgabe 2) |
| `mlflow.log_artifact("prompt.md")` | den Prompt als Datei an den Lauf hängen; Ablage im Ordner `mlruns/` |

Werte lassen sich für einen Lauf überschreiben, ohne `config.yaml` zu ändern: `python track.py top_k=2`.

Die Oberfläche startet mit `mlflow ui --backend-store-uri sqlite:///mlflow.db --port 5001` unter http://127.0.0.1:5001 (Port 5001, weil auf macOS der AirPlay-Empfänger den MLflow-Standardport 5000 belegt). Im Vergleich dreier Läufe stehen Parameter und Kennzahlen nebeneinander; Zeilen mit unterschiedlichen Werten sind farbig hinterlegt:

<img src="../assets/images/m06/mlflow-compare.png" alt="MLflow-Vergleich von drei Läufen standard, endpoint=cloud_small und top_k=2: Parameter chunk_tokens, endpoint, model, prompt_file, top_k und Metriken antwort_korrekt, parameter_exakt, quelle_gefunden, schema_gueltig" width="720" />

_Quelle: eigene Aufnahme, Kestrel-Projekt (aufgezeichnete Antworten, `LLM_MODE=replay`), MLflow 3.18.1, 10.12.2026._

## Vertiefung (nicht nötig für die Übung)

- **DevOps** ist die Arbeitsweise, in der Entwicklung (Dev) und Betrieb (Ops) Software gemeinsam und weitgehend automatisiert bauen, testen und ausliefern. MLOps überträgt sie auf Systeme mit Machine-Learning-Modellen (Begriff seit etwa 2018 gebräuchlich); **LLMOps** heißt der Teil für Anwendungen mit Sprachmodellen (Prompt, Modellwahl, Index, Kosten je Token).
- Das Problembewusstsein stammt aus dem Paper „Hidden Technical Debt in Machine Learning Systems" (Sculley et al., NIPS 2015; NIPS heißt heute NeurIPS und ist eine Fachkonferenz für maschinelles Lernen).
- Unterschied zum klassischen maschinellen Lernen: Dort wird ein eigenes Modell trainiert, die Trainingsdaten werden versioniert, und gemessen wird, wie oft das Modell bei zurückgehaltenen Beispielen richtig liegt (Testgenauigkeit); das Ergebnis ist eine Modelldatei. Bei einem LLM-System ist das Ergebnis die Kombination aus Prompt, Modellname, `top_k` und Chunk-Größe.
- `mlflow.db` ist eine **SQLite**-Datenbank. MLflow 3.18 nutzt für reine Dateiablagen (`./mlruns`) einen Wartungsmodus, deshalb speichert der Kurs in SQLite.
- MLflow kann seit Version 3 auch einzelne LLM-Aufrufe aufzeichnen (Tracing) und Prompts versioniert verwalten (Prompt Registry, `mlflow.genai.register_prompt()`); das Lab nutzt nur das klassische Tracking.

<img src="https://thumb.wikimedia.org/wikipedia/commons/thumb/5/56/MLOps_venn_diagram.png/960px-MLOps_venn_diagram.png" alt="Venn-Diagramm: Machine Learning, DevOps und Data Engineering überschneiden sich in MLOps" width="420" />

_Quelle: Wikimedia Commons, Cristiano Breuel, CC BY-SA 4.0 (https://commons.wikimedia.org/wiki/File:MLOps_venn_diagram.png), abgerufen am 10.12.2026. Weitere Quellen: Sculley et al. 2015 (https://papers.nips.cc/paper_files/paper/2015/hash/86df7dcfd896fcaf2674f757a2463eba-Abstract.html); Google Cloud, MLOps (https://docs.cloud.google.com/architecture/mlops-continuous-delivery-and-automation-pipelines-in-machine-learning); MLflow-Doku (https://mlflow.org/docs/latest/ml/tracking/, https://mlflow.org/docs/latest/genai/prompt-registry/); PyPI (https://pypi.org/project/mlflow/); alle abgerufen am 10.12.2026._

## Typische Fehler

| Symptom | Ursache | Lösung |
| --- | --- | --- |
| Lauf in der Oberfläche ohne Metriken (Spalten leer, `NaN`) | Lauf mit dem Starter vor Aufgabe 2 | normal; die nächsten Läufe haben Metriken |
| `mlflow ui` zeigt keine Läufe | Oberfläche ohne `--backend-store-uri sqlite:///mlflow.db` oder in einem anderen Ordner gestartet | im Ordner `playground/` mit vollem Befehl starten |
| Oberfläche zeigt „Send your first trace" statt der Läufe | Ansicht „GenAI" aktiv | oben links auf „Model training" umschalten, dann Experiment `kestrel-gpt` öffnen |
| Browser zeigt `403 Forbidden` (macOS) | Oberfläche ohne `--port 5001` gestartet; auf Port 5000 antwortet der AirPlay-Empfänger | Oberfläche beenden (`Ctrl+C`), mit `--port 5001` neu starten, http://127.0.0.1:5001 öffnen |
| `Address already in use` beim Start der Oberfläche | Port 5001 ist belegt (z. B. eine zweite Oberfläche läuft noch) | andere Oberfläche beenden oder `--port 5002` und http://127.0.0.1:5002 |
| `ValueError: not enough values to unpack` | Überschreibung ohne `=`, z. B. `python track.py top_k 2` | `python track.py top_k=2` |
| `CLOUD_API_KEY fehlt …` und danach ein Lauf mit Status **Failed** in MLflow | kein Key; MLflow hatte den Lauf schon angelegt | ignorieren oder löschen; weiter mit `LLM_MODE=replay python track.py` |

## Fazit

- Ein Lauf hält fest, womit ein Ergebnis entstand (Parameter, Prompt als Artefakt) und wie gut es war (Golden-Set-Kennzahlen).
- Vergleich und Auswahl passieren auf Zahlen, nicht auf Erinnerung; der beste Lauf wird als Kandidat für die Freigabe markiert.

Die Übung startet drei Läufe und vergleicht sie in MLflow.

## Übung: Drei KestrelGPT-Läufe vergleichen

**Dauer:** ca. 12 Minuten
**Ändert die Kestrel-Projektbasis?** Ja — `track.py` und `mlflow.db` kommen dazu; Lab 8.1 vergleicht dort weitere Varianten.

### Vorbereitung

Befehle und Prompts zum Kopieren: [`project/starters/PROMPTS.md`](../project/starters/PROMPTS.md).

Im Terminal aus dem Vor-Lab weiterarbeiten (Ordner `playground/`, venv aktiv). In einem neuen Terminal zuerst:

```bash
cd ~/project              # Projektordner; auf dem eigenen Rechner: Ordner project/ der Kursunterlagen
source .venv/bin/activate
cd playground
```

Das Lab läuft auch direkt nach Lab 4.2 oder 7.2. Dann fehlen nur das Golden Set (feste Testfragen mit erwarteter Antwort, Lab 5.4) als Skript, die Prüfungen und der Systemprompt als Datei:

```bash
cp ../examples/m05-reliability/{eval_golden,checks,simulate}.py .
cp ../examples/m04-rag/prompt.md .
```

Fehlt der Index `chroma/` oder `ask.py`: `cp ../examples/m04-rag/{ingest,ask}.py . && python ingest.py`.

Ohne Cloud-Zugang (kein Key) statt `python ingest.py` den Index im Replay-Modus bauen: `LLM_MODE=replay python ingest.py`. Ein live gebauter Index passt nicht zu den Replay-Fragen (dann `antwort_korrekt 0.38`).

Ollama läuft (`ollama list` zeigt `granite4:micro`): `track.py` wertet das Golden Set aus Lab 5.4 aus, und D6 ist vertraulich und läuft deshalb immer lokal (Router aus Lab 2.3). Ohne Cloud-Zugang (kein Key) wie in Lab 5.4 durchgehend im Replay arbeiten: `LLM_MODE=replay` vor jeden Befehl, der Index ist dann schon im Replay-Modus gebaut. Starter kopieren und starten (ein Lauf dauert mit Cloud-Zugang etwa 1–1,5 Minuten):

```bash
cp ../starters/m06-l01-track.py track.py
python track.py
```

Beispielausgabe (aufgezeichnet; Wortlaut und Werte variieren je Modell und Lauf). Beim allerersten Lauf erscheinen davor INFO-Zeilen von MLflow wie `Creating initial MLflow database tables...` und `Experiment with name 'kestrel-gpt' does not exist. Creating a new experiment.`, das ist normal:

```text
Lauf gespeichert: {'quelle_gefunden': 1.0, 'antwort_korrekt': 0.88, 'parameter_exakt': 1.0, 'schema_gueltig': 1.0}
```

Die Kennzahlen werden ausgegeben, aber noch nicht in MLflow gespeichert.

### Aufgaben

#### Aufgabe 1: Ablage von MLflow

Prüfe, dass im Arbeitsordner die Datei `mlflow.db` und der Ordner `mlruns/` entstanden sind:

```bash
ls mlflow.db mlruns
```

Erwartete Ausgabe:

```text
mlflow.db

mlruns:
1
```

#### Aufgabe 2: Kennzahlen speichern

Ergänze in `track.py` an der Stelle `TODO(Aufgabe 2)` die Zeile `mlflow.log_metrics(metrics)` (1 Zeile, gleiche Einrückung wie die Zeilen davor).

Mit opencode (im Ordner `playground/` gestartet, vorher `/new`):

```text
Schließe in track.py nur die Lücke TODO(Aufgabe 2), wie im Kommentar beschrieben. Ändere sonst nichts.
```

#### Aufgabe 3: Drei Läufe

Starte drei Läufe: Standard, kleineres Cloud-Modell, weniger Quellen je Frage:

```bash
python track.py && python track.py endpoint=cloud_small && python track.py top_k=2
```

Beispielausgabe (aufgezeichnet; Wortlaut und Werte variieren je Modell und Lauf):

```text
Lauf gespeichert: {'quelle_gefunden': 1.0, 'antwort_korrekt': 0.88, 'parameter_exakt': 1.0, 'schema_gueltig': 1.0}
Lauf gespeichert: {'quelle_gefunden': 1.0, 'antwort_korrekt': 0.88, 'parameter_exakt': 0.5, 'schema_gueltig': 0.5}
Lauf gespeichert: {'quelle_gefunden': 1.0, 'antwort_korrekt': 1.0, 'parameter_exakt': 1.0, 'schema_gueltig': 1.0}
```

Live am 11.12.2026 (Mistral Small 4 gegen Ministral 8B, je etwa 20–40 s) war der Abstand noch größer:

```text
Lauf gespeichert: {'quelle_gefunden': 1.0, 'antwort_korrekt': 0.88, 'parameter_exakt': 0.67, 'schema_gueltig': 0.67}
Lauf gespeichert: {'quelle_gefunden': 1.0, 'antwort_korrekt': 1.0, 'parameter_exakt': 0.0, 'schema_gueltig': 0.17}
```

Das kleine Modell beantwortet Doku-Fragen genauso gut, scheitert aber daran, aus einer Anfrage exakte Parameter zu lesen. Für die kurze Fassung reichen diese ersten zwei Läufe.

#### Aufgabe 4: Läufe vergleichen

Öffne ein zweites Terminal und starte dort die MLflow-Oberfläche:

```bash
cd ~/project              # Projektordner; auf dem eigenen Rechner: Ordner project/ der Kursunterlagen
source .venv/bin/activate
cd playground
mlflow ui --backend-store-uri sqlite:///mlflow.db --port 5001
```

Der Start dauert bis zu 30 s; Warnungen und INFO-Zeilen im Terminal sind normal. Öffne danach http://127.0.0.1:5001 im Browser; in einer Browser-IDE über die Port-Weiterleitung der IDE öffnen (Bereich „Ports“, Port 5001). Das Terminal bleibt belegt, solange die Oberfläche läuft; nach Lab 6.1 mit `Ctrl+C` beenden, Lab 8.1 startet sie neu.

Schalte oben links auf **Model training**, öffne **Experiments** → `kestrel-gpt` → **Runs**, setze die Haken bei `standard` (der neuere der beiden), `endpoint=cloud_small` und `top_k=2` und klicke **Compare**.

#### Aufgabe 5: Kandidat markieren

Markiere den besten Lauf als Kandidaten: Klicke im Vergleich auf seine Run ID, dann unter **Tags** auf das Stift-Symbol, trage Schlüssel `kandidat` und Wert `ja` ein und speichere.

### Checkpoint

- Die Runs-Liste zeigt vier Läufe: drei mit Kennzahlen, einer (der erste, aus dem Starter) ohne. Wer `python track.py` ohne Key gestartet hat, sieht einen fünften Lauf `standard` mit Status **Failed** (rotes Symbol): MLflow legt den Lauf an, bevor der Key-Fehler das Programm abbricht. Er stört den Vergleich nicht; ignorieren oder in der Liste anhaken und über **Delete** löschen.
- Im Vergleich unterscheiden sich `endpoint`, `model` und `top_k`; `parameter_exakt` ist beim Lauf `endpoint=cloud_small` deutlich niedriger (im aufgezeichneten Beispiel und im Replay 0.50 statt 1.00; live entscheidet das Modell).
- Der markierte Lauf zeigt unter **Tags** `kandidat: ja`.

### Abschlusskriterien

- `track.py` speichert Parameter, Kennzahlen und `prompt.md` als Artefakt.
- Drei Läufe mit Kennzahlen sind in `mlflow.db`; der beste ist als Kandidat markiert.

### Erweiterung

Vergleiche eine andere Chunk-Größe (Lab 4.1). Der Index muss dafür neu gebaut werden; danach wieder auf 400 Tokens zurückbauen, im selben Modus wie bisher. Mit 200 Tokens bliebe der Index gleich (59 Chunks wie mit 400, weil kein Abschnitt länger ist), deshalb 100:

```bash
python ingest.py 100 && python track.py chunk_tokens=100
python ingest.py
```

Ohne Cloud-Zugang (Replay) beide Zeilen mit `LLM_MODE=replay` davor: `LLM_MODE=replay python ingest.py 100 && LLM_MODE=replay python track.py chunk_tokens=100`, danach `LLM_MODE=replay python ingest.py`.

`ingest.py` meldet dabei `10 Dokumente, 68 Chunks (max. 100 Tokens) in chroma/ gespeichert` und danach wieder `59 Chunks (max. 400 Tokens)`.

### Fallback

Ohne Cloud-Zugang oder ohne Ollama: `LLM_MODE=replay python track.py` usw.; Replay ersetzt alle Modelle und die Embeddings (Index vorher einmal mit `LLM_MODE=replay python ingest.py` bauen), die Läufe entstehen genauso, die Werte sind dieselben wie in Aufgabe 3. Ein vorher ohne Key gestarteter Lauf bleibt als `standard` mit Status FAILED in der Liste (siehe Checkpoint). Ohne Browser lassen sich die Läufe auch im Terminal abfragen (`MLFLOW_DISABLE_AGENT_HINT=1` blendet eine INFO-Zeile von MLflow aus):

```bash
MLFLOW_DISABLE_AGENT_HINT=1 python -c "import mlflow; mlflow.set_tracking_uri('sqlite:///mlflow.db'); print(mlflow.search_runs(experiment_names=['kestrel-gpt'])[['tags.mlflow.runName','params.endpoint','params.top_k','metrics.antwort_korrekt','metrics.parameter_exakt']].to_string(index=False))"
```

Bei einem nicht lauffähigen Stand: `cp ../examples/m06-llmops/track.py .`

## Lösung

### Aufgabe 1: Ablage von MLflow

<details>
<summary>Lösung Aufgabe 1</summary>

```text
mlflow.db

mlruns:
1
```

`mlflow.db` enthält Läufe, Parameter und Kennzahlen; `mlruns/1/` ist der Artefakt-Ordner des Experiments mit der Nummer 1 (`kestrel-gpt`), darin liegt je Lauf eine Kopie von `prompt.md`.

</details>

### Aufgabe 2: Kennzahlen speichern

<details>
<summary>Lösung Aufgabe 2</summary>

```python
    metrics = evaluate(config)
    mlflow.log_metrics(metrics)
    mlflow.log_artifact(config.get("prompt_file", "prompt.md"))  # der Prompt selbst als Datei am Lauf
```

`log_metrics` nimmt das Dict aus `evaluate()` direkt; jeder Schlüssel wird eine Metrik mit demselben Namen.

</details>

### Aufgabe 3: Drei Läufe

<details>
<summary>Lösung Aufgabe 3</summary>

Ausgabe wie unter Aufgabe 3 gezeigt. Abfrage derselben Läufe im Terminal (Beispielausgabe; die unterste Zeile ist der Starter-Lauf ohne Metriken):

```text
 tags.mlflow.runName params.endpoint params.top_k  metrics.antwort_korrekt  metrics.parameter_exakt
             top_k=2           cloud            2                     1.00                      1.0
endpoint=cloud_small     cloud_small            4                     0.88                      0.5
            standard           cloud            4                     0.88                      1.0
            standard           cloud            4                      NaN                      NaN
```

</details>

### Aufgabe 4: Läufe vergleichen

<details>
<summary>Lösung Aufgabe 4</summary>

Der Vergleich zeigt Parameter und Metriken je Lauf nebeneinander (Bild im Abschnitt „Experiment-Tracking mit MLflow"). Mit den Beispielwerten: `cloud_small` verliert bei den Extraktionsfällen (`parameter_exakt 0.5`, `schema_gueltig 0.5`) und fiele damit durch die Schwellen aus Lab 5.4; `top_k=2` beantwortet eine Doku-Frage mehr richtig als `standard` (1,00 statt 0,88: D8, die Frage nach der Versicherungsprämie, bekommt mit nur zwei Quellen „Steht nicht in der Doku").

</details>

### Aufgabe 5: Kandidat markieren

<details>
<summary>Lösung Aufgabe 5</summary>

Mit den Beispielwerten liegen `standard` und `top_k=2` eine Doku-Frage auseinander (D8); `top_k=2` erreicht alle vier Kennzahlen 1,0 und braucht weniger Tokens je Frage, ist also der Kandidat. Eine Frage Unterschied bei 8 Fällen ist ein Hinweis, kein Beweis (Leitfrage aus Lab 5.4); bei Gleichstand gewinnt der Lauf mit weniger Tokens. In Lab 6.2 wird ein Kandidat zur Release-Datei (`releases/vN.yaml`), dann prüft das Release-Gate, ob er live geht.

</details>

### Erweiterung: Chunk-Größe 100

<details>
<summary>Lösung Erweiterung</summary>

`python ingest.py 100` baut den Index mit kleineren Abschnitten neu (68 statt 59 Chunks); `track.py chunk_tokens=100` speichert den Wert als Parameter, damit der Lauf im Vergleich erkennbar ist. Ausgabe (aufgezeichnete Antworten, nachgelaufen mit `LLM_MODE=replay`):

```text
10 Dokumente, 68 Chunks (max. 100 Tokens) in chroma/ gespeichert
...
Lauf gespeichert: {'quelle_gefunden': 1.0, 'antwort_korrekt': 0.88, 'parameter_exakt': 1.0, 'schema_gueltig': 1.0}
```

Abfrage im Terminal (Befehl aus dem Fallback, Spalten `params.chunk_tokens`, `metrics.quelle_gefunden`, `metrics.antwort_korrekt`; ohne den Starter-Lauf):

```text
 tags.mlflow.runName params.chunk_tokens  metrics.quelle_gefunden  metrics.antwort_korrekt
    chunk_tokens=100                 100                      1.0                     0.88
             top_k=2                 400                      1.0                     1.00
endpoint=cloud_small                 400                      1.0                     0.88
            standard                 400                      1.0                     0.88
```

Im Beispiel findet jede Doku-Frage ihre Quelle auch in den kleineren Abschnitten; die Kennzahlen gleichen `standard`, bei diesen acht Fragen ist die Chunk-Größe also unkritisch. Live können sich `antwort_korrekt` und die Tokens je Frage ändern, weil das Modell kürzere Abschnitte sieht. `python ingest.py` stellt danach den Standard (400 Tokens aus `config.yaml`) wieder her, damit Lab 6.2 mit dem gewohnten Index arbeitet.

</details>
