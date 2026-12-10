# Lab 6.3: Monitoring, Kosten und Drift

**Leitfragen:**

<details>
<summary>Woran würde auffallen, dass ein Assistent seit Wochen schlechter antwortet, obwohl niemand etwas geändert hat?</summary>

Nur an Zahlen über die Zeit: Anteil der Antworten „Steht nicht in der Doku", Urteile eines Prüfers, Rückmeldungen der Nutzenden. Ändern sich Fragen, Doku oder das Modell beim Anbieter, verschieben sich diese Werte, lange bevor sich jemand beschwert.

</details>

<details>
<summary>Was darf in einem Log stehen, wenn die Fragen vertraulich sind?</summary>

Kennzahlen ja (Zeit, Version, Sekunden, Tokens), Inhalte nein. Die Datenregel aus Lab 2.3 sagt: Bei „vertraulich" enthalten Logs keine Fragetexte; `service.py` schreibt dann `[vertraulich]` statt der Frage.

</details>

<details>
<summary>Ab welcher Nutzung wird ein eigener Modellserver günstiger als die Cloud?</summary>

Wenn die festen Monatskosten des Servers (Hardware, Strom, Betrieb) kleiner sind als Anfragen × Cloud-Preis je Anfrage. Mit rund 0,00017 $ je Anfrage (Cloud-Modell `cloud` laut OpenRouter-Preisliste vom 10.12.2026, rund 660 Tokens je RAG-Anfrage) und angenommenen 1 000 $ Monatskosten liegt die Grenze bei etwa 6 Millionen Anfragen im Monat. Für vertrauliche Daten entscheidet ohnehin die Datenregel, nicht der Preis.

</details>

- Monitoring misst den laufenden Service Anfrage für Anfrage: Latenz, Kosten, Ablehnungsquote, Prüfer-Urteile.
- Drift heißt: Die Welt ändert sich (neue Doku, neue Fragen, neues Modell beim Anbieter), der Service nicht. Drift zeigt sich als Verschiebung der Kennzahlen und wird mit einer Alarmschwelle sichtbar.
- Behoben ist Drift erst, wenn die Kennzahl zurückgeht und das Release-Gate erneut besteht.

## Begriffe

| Begriff | Bedeutung |
| --- | --- |
| Monitoring | Laufende Messung eines Systems im Betrieb, wie die Instrumente im Cockpit eines Fahrzeugs |
| Log | Protokollzeile je Ereignis, hier je Anfrage eine JSON-Zeile in `logs/` (Format JSONL: eine JSON-Zeile pro Zeile) |
| Latenz | Wartezeit von der Frage bis zur Antwort in Sekunden |
| Ablehnungsquote | Anteil der Antworten „Steht nicht in der Doku"; steigt, wenn Fragen gestellt werden, die der Index nicht abdeckt |
| Prüfer-Wert | Anteil einer Stichprobe von Antworten, die der LLM-Prüfer aus Lab 5.3 als quellentreu beurteilt |
| Drift | Schleichende Veränderung der Eingaben oder des Modells, durch die ein unverändertes System schlechter wird |
| Alarmschwelle | Grenzwert einer Kennzahl, ab dem eine Meldung erfolgt, hier mehr als 20 % Ablehnungen |
| Stichprobe | Auswahl weniger Fälle statt aller, hier 3 Antworten je Woche für den Prüfer (spart Kosten) |

## Kennzahlen eines LLM-Service

`traffic.py` spielt einen aufgezeichneten Anfrageverlauf (20 Fragen je Woche aus `data/traffic_week1.jsonl` bzw. `traffic_week6.jsonl`) gegen den laufenden Service aus Lab 6.2 und schreibt jede Antwort nach `logs/traffic_<woche>.jsonl`. `report.py` fasst die Protokolle zusammen:

| Spalte in `report.py` | berechnet aus | warnt vor |
| --- | --- | --- |
| Latenz Ø, Latenz max | `seconds` je Anfrage | langsamem Modell, überlastetem Server |
| Kosten | `tokens` × Preis des Endpunkts | Kostensprüngen (längere Prompts, mehr Quellen, teureres Modell) |
| Ablehnung | Anteil „Steht nicht in der Doku" | Fragen, die der Index nicht abdeckt |
| Prüfer | `judge()` mit `JUDGE_ANSWER` aus Lab 5.3 an 3 beantworteten Fragen | erfundenen Aussagen trotz Quelle |

Kosten: `report.py` rechnet mit einem Mischpreis je 1 Mio. Tokens (`cloud`: 0,25 $; Liste OpenRouter 10.12.2026: 0,15 $ Eingabe, 0,60 $ Ausgabe, RAG-Anfragen bestehen überwiegend aus Eingabe-Tokens). Mit den aufgezeichneten Beispielwerten (rund 660 Tokens je Anfrage) kosten 20 Anfragen 0,0033 $, also rund 0,00017 $ je Anfrage oder 0,17 $ je 1 000 Anfragen. Lokal steht `0` in der Tabelle; dort kosten Hardware, Strom und Betrieb pro Monat, unabhängig von der Zahl der Anfragen.

## Drift erkennen und beheben

Drift hat bei LLM-Systemen drei typische Quellen:

| Quelle | Beispiel | Zeichen im Monitoring |
| --- | --- | --- |
| neue Doku | Servicemitteilung zu Firmware 4.2 und Akku KX-B420 (`data/doku-update/`) ist noch nicht im Index | Ablehnungsquote steigt |
| neue Fragetypen | Nutzende fragen nach Funktionen, die es vorher nicht gab | Ablehnungsquote steigt, Prüfer-Wert sinkt |
| stilles Modell-Update beim Anbieter | GPT-4 erkannte Primzahlen im März 2023 zu 84 %, im Juni 2023 zu 51 % (Chen et al., 18.07.2023); Anbieter schalten Modelle ab, z. B. GPT-4o am 14.01.2027 (angekündigt 14.10.2026) | Prüfer-Wert und Golden Set verschieben sich ohne eigene Änderung |

In Woche 6 betreffen 8 von 20 Fragen die Servicemitteilung. Der Index kennt sie nicht, KestrelGPT antwortet korrekt mit „Steht nicht in der Doku", und die Ablehnungsquote springt im aufgezeichneten Beispiel von 10 % auf 45 %. Latenz, Kosten und Prüfer-Wert bleiben unauffällig; nur die Ablehnungsquote zeigt die Drift. Abhilfe: Dokument in den Index aufnehmen, Service neu starten, Gate erneut laufen lassen.

<img src="../assets/images/m06/drift-ablehnungsquote.png" alt="Balkendiagramm Ablehnungsquote: Woche 1 10 Prozent, Woche 6 vor Index-Update 45 Prozent über der Alarmschwelle 20 Prozent, Woche 6 nach Index-Update 5 Prozent" width="720" />

_Quelle: eigene Aufnahme, Kestrel-Projekt (aufgezeichnete Antworten, `LLM_MODE=replay`), 10.12.2026. Weitere Quellen: Chen, Zaharia, Zou, „How is ChatGPT's behavior changing over time?" (https://arxiv.org/abs/2307.09009); OpenAI Deprecations (https://developers.openai.com/api/docs/deprecations); beide abgerufen am 10.12.2026._

## Vertiefung (nicht nötig für die Übung)

- **p95** (95. Perzentil): 95 % der Anfragen sind schneller als dieser Wert; zeigt langsame Ausreißer besser als der Durchschnitt und ergänzt in der Praxis „Latenz Ø" und „Latenz max".
- **Trace**: Aufzeichnung aller Schritte einer einzelnen Anfrage (Retrieval, Modellaufruf, Prüfer) mit Dauer je Schritt; zeigt, welcher Schritt langsam oder teuer ist.
- Werkzeuge für den Betrieb machen dasselbe wie `report.py` mit Oberfläche und Alarmen (Stand 10.12.2026):

| Werkzeug | Was es tut | Stand |
| --- | --- | --- |
| MLflow Tracing (Lab 6.1) | Trace je LLM-Aufruf, z. B. per `mlflow.openai.autolog()` | MLflow 3.18.1, kompatibel mit OpenTelemetry (offener Standard für Logs, Metriken und Traces) |
| Langfuse | Traces, Kosten, Prüfer-Werte, Alarme; selbst betreibbar | MIT-Kern, seit 16.01.2026 Teil von ClickHouse (Firma hinter der gleichnamigen Analyse-Datenbank) |
| OpenTelemetry GenAI | herstellerneutrale Feldnamen für LLM-Traces (`gen_ai.request.model`, `gen_ai.usage.input_tokens`) | Status „Development" |

<img src="https://langfuse.com/images/docs/monitors-list.png" alt="Langfuse Alerts: Liste von Alarmen, unter anderem Time to First Token p99, Total Cost und High User Disagreement" width="720" />

_Quelle: Langfuse-Doku (https://langfuse.com/docs), abgerufen am 10.12.2026. Weitere Quellen: https://mlflow.org/docs/latest/genai/tracing/ ; https://langfuse.com/blog/joining-clickhouse ; https://github.com/open-telemetry/semantic-conventions-genai ; alle abgerufen am 10.12.2026._

## Typische Fehler

| Symptom | Ursache | Lösung |
| --- | --- | --- |
| `Service unter http://127.0.0.1:8000 nicht erreichbar.` | Service aus Lab 6.2 läuft nicht | in Terminal 1 `python service.py` |
| Ablehnungsquote bleibt nach dem Index-Update bei 45 % | Service nicht neu gestartet oder `traffic.py week6` nicht erneut abgespielt | Service neu starten, dann `python traffic.py week6`, `python report.py` |
| `ingest.py` meldet weiter `10 Dokumente` | Zeile `folders:` in `config.yaml` nicht geändert, fehlt ganz oder hat einen Tippfehler im Pfad | `folders: [docs, data/doku-update]` (Zeile ergänzen, falls sie fehlt) |
| `report.py` zeigt eine zusätzliche Woche | weitere Dateien `traffic_*.jsonl` in `logs/` | alte Protokolle löschen oder umbenennen |

## Fazit

- Kennzahlen je Woche machen sichtbar, was einzelne Antworten nicht zeigen; eine Alarmschwelle macht daraus eine Meldung.
- Drift durch neue Doku wird im Index behoben; danach prüfen Monitoring und Release-Gate, ob der Service wieder hält, was er soll.

Die Übung spielt zwei Wochen ab, löst den Alarm aus und behebt die Drift.

## Übung: Drift in Woche 6 finden und beheben

**Dauer:** ca. 14 Minuten
**Ändert die Kestrel-Projektbasis?** Ja — `config.yaml` nimmt `data/doku-update` in den Index auf; Lab 7.1 startet mit diesem Stand.

### Vorbereitung

Im Terminal aus dem Vor-Lab weiterarbeiten (Ordner `playground/`, venv aktiv); es ist Terminal 1. In einem neuen Terminal zuerst:

```bash
cd ~/project              # Projektordner; auf dem eigenen Rechner: Ordner project/ der Kursunterlagen
source .venv/bin/activate
cd playground
```

Wiedereinstieg, falls Lab 6.2 fehlt (Aufgabe 5 braucht `release.py`, `report.py` braucht `judge.py` aus Lab 5.3):

```bash
cp ../examples/m06-llmops/service.py ../examples/m06-llmops/release.py ../examples/m05-reliability/judge.py .
cp -r ../examples/m06-llmops/releases .
```

Ollama läuft (`ollama list` zeigt `granite4:micro`): Das Gate in Aufgabe 5 wertet das Golden Set aus, und D6 ist vertraulich und läuft deshalb immer lokal (Router aus Lab 2.3). Service aus Lab 6.2 in Terminal 1 starten:

```bash
python service.py
```

Erwartete Ausgabe in Terminal 1 (der Service läuft weiter, das Terminal bleibt belegt):

```text
INFO:     Started server process [64308]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

Terminal 2 öffnen, dort zuerst dieselben drei Startzeilen (`cd ~/project`, `source .venv/bin/activate`, `cd playground`), dann die Starter kopieren:

```bash
cp ../starters/m06-l03-traffic.py traffic.py
cp ../starters/m06-l03-report.py report.py
```

### Aufgaben

#### Aufgabe 1: Woche 1 abspielen

Spiele die Fragen aus Woche 1 gegen den Service ab:

```bash
python traffic.py week1
```

Beispielausgabe (aufgezeichnet; Wortlaut und Werte variieren je Modell und Lauf; gekürzt):

```text
  1.5 s  Wie hoch ist die maximale Startmasse der KX-4?               -> Die maximale Startmasse (MTOM) der KX-4 beträgt 6,
  1.2 s  Bis zu welcher Windgeschwindigkeit darf die KX-4 fliegen?    -> Die KX-4 darf bis zu einer Windgeschwindigkeit von
  ...
  1.0 s  Wann werden die Propeller getauscht?                         -> Steht nicht in der Doku.
  ...
  1.0 s  Wie oft müssen die Motorlager geprüft werden?                -> Steht nicht in der Doku.
  ...
  1.4 s  Mit welcher Formel berechnet das Simulationstool den Leistun -> Das Simulationstool berechnet für eine geplante Mi
Protokoll: logs/traffic_week1.jsonl
```

#### Aufgabe 2: Woche 6 und Bericht

Spiele Woche 6 ab und erstelle den Bericht:

```bash
python traffic.py week6
python report.py
```

Beispielausgabe von `report.py` (aufgezeichnet; Wortlaut und Werte variieren je Modell und Lauf):

```text
Woche   Anfragen  Latenz Ø Latenz max    Kosten Ablehnung  Prüfer
week1         20      1.2s       1.5s   0.0033$       10%     3/3
week6         20      1.1s       1.4s   0.0032$       45%     3/3
```

#### Aufgabe 3: Alarmzeile

Ergänze in `report.py` an der Stelle `TODO(Aufgabe 3)` die Alarmzeile: `alarm` wird `"  <- ALARM: Drift?"`, wenn `refused` größer als `ALARM_REFUSALS` ist, sonst `""` (1 Zeile). Starte `python report.py` erneut.

Beispielausgabe (aufgezeichnet; Wortlaut und Werte variieren je Modell und Lauf):

```text
Woche   Anfragen  Latenz Ø Latenz max    Kosten Ablehnung  Prüfer
week1         20      1.2s       1.5s   0.0033$       10%     3/3
week6         20      1.1s       1.4s   0.0032$       45%     3/3  <- ALARM: Drift?
```

#### Aufgabe 4: Drift beheben

Behebe die Drift: Ändere in `config.yaml` die Zeile `folders: [docs]` in `folders: [docs, data/doku-update]` und baue den Index neu. Fehlt die Zeile (ältere `config.yaml` aus Lab 1.1), ergänze sie am Ende der Datei; ohne die Zeile liest `ingest.py` nur `docs`.

```bash
python ingest.py
```

Ohne Key wie im Fallback: `LLM_MODE=replay python ingest.py`.

Erwartete Ausgabe (erste Zeilen, danach folgen Vorschauen der Abschnitte):

```text
übersprungen (geheim): kx5-konzeptstudie
11 Dokumente, 62 Chunks (max. 400 Tokens) in chroma/ gespeichert
```

Starte den Service in Terminal 1 neu (`Ctrl+C`, `python service.py`), dann in Terminal 2:

```bash
python traffic.py week6
python report.py
```

Beispielausgabe von `report.py` (aufgezeichnet; Wortlaut und Werte variieren je Modell und Lauf):

```text
Woche   Anfragen  Latenz Ø Latenz max    Kosten Ablehnung  Prüfer
week1         20      1.2s       1.5s   0.0033$       10%     3/3
week6         20      1.2s       1.4s   0.0033$        5%     3/3
```

`traffic.py week6` überschreibt das Protokoll von Woche 6; die 45-%-Zeile verschwindet deshalb aus dem Bericht. Den Vorher-Wert zeigt die Ausgabe von Aufgabe 3 weiter oben im Terminal: 45 % vor, 5 % nach dem Index-Update.

#### Aufgabe 5: Gate erneut

Prüfe die aktive Version mit dem neuen Index erneut am Gate:

```bash
python release.py v1; echo Exit-Code $?
```

Beispielausgabe (aufgezeichnet; Wortlaut und Werte variieren je Modell und Lauf):

```text
Golden Set für v1: {'quelle_gefunden': 1.0, 'antwort_korrekt': 0.88, 'parameter_exakt': 1.0, 'schema_gueltig': 1.0}
Gate: v1 freigegeben und aktiv (vorher v1). Service neu starten: python service.py
Exit-Code 0
```

### Checkpoint

- `report.py` markiert Woche 6 vor dem Index-Update mit `<- ALARM: Drift?`.
- Nach dem Index-Update sinkt die Ablehnungsquote in Woche 6 unter die Schwelle von 20 % (im aufgezeichneten Beispiel und im Replay 5 %; live hängt die Quote davon ab, wie oft das Modell „Steht nicht in der Doku“ antwortet).
- Das Gate besteht mit dem neuen Index (Exit-Code 0; im aufgezeichneten Beispiel und im Replay, live entscheidet das Modell).

### Abschlusskriterien

- `report.py` zeigt Latenz, Kosten, Ablehnungsquote, Prüfer-Wert und den Alarm.
- `config.yaml` nimmt `data/doku-update` in den Index auf; der Service läuft mit dem neuen Index.

### Erweiterung

Frage den Service nach der neuen Rückkehrschwelle und vergleiche mit der Servicemitteilung ([`data/doku-update/servicemitteilung-sm-2026-11.md`](../project/data/doku-update/servicemitteilung-sm-2026-11.md), dort steht 25 %):

```bash
curl -X POST localhost:8000/ask -H 'Content-Type: application/json' -d '{"frage": "Ab welchem Ladestand kehrt die Drohne mit Firmware 4.2 zum Startpunkt zurück?"}'
```

### Fallback

Ohne Cloud-Zugang oder ohne Ollama Service, Verlauf und Bericht mit aufgezeichneten Antworten starten: `LLM_MODE=replay python service.py` (Terminal 1), `LLM_MODE=replay python traffic.py week1` usw. (Terminal 2). Replay ersetzt alle Modelle und die Embeddings; den Index dafür einmal im selben Modus bauen (`LLM_MODE=replay python ingest.py`), dann den Service neu starten. Die Ablehnungsquoten sind dieselben (10 %, 45 %, 5 %), Kosten und Antworttexte weichen leicht ab. Bei einem nicht lauffähigen Stand: `cp ../examples/m06-llmops/report.py .`

## Lösung

### Aufgabe 1: Woche 1 abspielen

<details>
<summary>Lösung Aufgabe 1</summary>

20 Zeilen mit Sekunden, Frage und Antwortanfang. 2 von 20 Antworten lauten „Steht nicht in der Doku." (Propeller, Motorlager), das ergibt die Grundlinie von 10 %. Beide Themen stehen allerdings im Handbuch, Kapitel 7 Wartung (Propeller alle 50 Flugstunden, Motorlager alle 200 Flugstunden): Im Beispiel sind das falsche Ablehnungen (aufgezeichnete Antworten; live kann es anders ausfallen). Die Ablehnungsquote zählt richtige und falsche Ablehnungen zusammen; deshalb zählt die Veränderung gegenüber der Grundlinie, nicht der absolute Wert.

</details>

### Aufgabe 2: Woche 6 und Bericht

<details>
<summary>Lösung Aufgabe 2</summary>

9 von 20 Antworten sind Ablehnungen: die 8 neuen Fragen zu Firmware 4.2 und Akku KX-B420 und wie in Woche 1 die Propeller-Frage. Latenz, Kosten und Prüfer-Wert bleiben gleich; ohne die Spalte „Ablehnung" fiele die Drift nicht auf.

</details>

### Aufgabe 3: Alarmzeile

<details>
<summary>Lösung Aufgabe 3</summary>

```python
    alarm = "  <- ALARM: Drift?" if refused > ALARM_REFUSALS else ""
```

Die Schwelle 20 % liegt mit Abstand über der Grundlinie von Woche 1 (10 %), damit nicht jede einzelne unbeantwortbare Frage einen Alarm auslöst.

</details>

### Aufgabe 4: Drift beheben

<details>
<summary>Lösung Aufgabe 4</summary>

`config.yaml`:

```yaml
folders: [docs, data/doku-update]   # Doku-Ordner relativ zum Projektordner
```

`ingest.py` findet jetzt 11 statt 10 Dokumente (die Servicemitteilung, Klasse „intern"). Nach dem Neustart beantwortet KestrelGPT die neuen Fragen aus der Servicemitteilung; übrig bleibt die Propeller-Frage, 1/20 = 5 %. Der Service muss neu starten, weil er den Index beim Start öffnet.

</details>

### Aufgabe 5: Gate erneut

<details>
<summary>Lösung Aufgabe 5</summary>

Ein neuer Index ist eine Änderung wie ein neuer Prompt; das Golden Set muss danach weiter bestehen. Im Beispiel bleibt `antwort_korrekt` bei 0,88 wie vor dem Update (D8 wie in Lab 5.4), alle Schwellen halten. `release.py v1` schreibt `v1` erneut in `current.txt`; `history.txt` bleibt unverändert, weil v1 schon aktiv war (kein doppelter Eintrag, damit `rollback.py` nicht von v1 auf v1 „zurückrollt").

</details>

### Erweiterung: Neue Rückkehrschwelle

<details>
<summary>Lösung Erweiterung</summary>

Richtig ist laut Servicemitteilung 25 % (Firmware 4.2, vorher 20 %). Mit aufgezeichneten Antworten antwortet KestrelGPT „Niedriger Ladestand: Bei 20 % Ladestand kehrt die Drohne …", also mit dem alten Wert aus dem Handbuch. Die Ablehnungsquote ist gesunken, die Antwort ist trotzdem veraltet: Eine niedrige Ablehnungsquote heißt nicht „richtig". Gegenmittel sind der Prüfer (Lab 5.3) und Golden-Set-Fälle zu jeder neuen Doku (Lab 5.4).

</details>

## Spickzettel Modul 6

### Experiment-Tracking (MLflow)

| Befehl | Wirkung |
| --- | --- |
| `python track.py` | Golden Set mit `config.yaml` auswerten und als Lauf in `mlflow.db` speichern |
| `python track.py endpoint=cloud_small top_k=2` | Werte nur für diesen Lauf überschreiben |
| `mlflow ui --backend-store-uri sqlite:///mlflow.db --port 5001` | Oberfläche unter http://127.0.0.1:5001 (Port 5000 belegt auf macOS der AirPlay-Empfänger; Ansicht „Model training" → Experiments → `kestrel-gpt` → Runs) |
| `mlflow.log_params({...})`, `mlflow.log_metrics({...})`, `mlflow.log_artifact("prompt.md")` | Parameter, Kennzahlen, Datei an den Lauf hängen |

### Versionierter Service, Gate und Rollback

| Befehl | Wirkung |
| --- | --- |
| `python service.py` | KestrelGPT mit der Version aus `releases/current.txt` auf Port 8000 starten |
| `KESTREL_VERSION=v2 PORT=8001 python service.py` | bestimmte Version auf anderem Port starten |
| `curl localhost:8000/health` | läuft der Service, welche Version? |
| `curl -X POST localhost:8000/ask -H 'Content-Type: application/json' -d '{"frage": "…"}'` | Frage an den Service |
| `python release.py v2; echo Exit-Code $?` | Release-Gate: Golden Set mit `releases/v2.yaml`; Exit-Code 0 = freigegeben |
| `python rollback.py` | zurück auf die vorige Version aus `releases/history.txt` |

| Datei | Inhalt |
| --- | --- |
| `releases/<version>.yaml` | `endpoint`, `top_k`, `prompt` einer Version |
| `releases/current.txt`, `history.txt` | aktive Version, Liste aller Freigaben |
| `logs/service.jsonl` | Zeit, Version, Sekunden, Tokens, Frage (vertraulich: `[vertraulich]`) |

### Monitoring

| Befehl | Wirkung |
| --- | --- |
| `python traffic.py week1` | aufgezeichnete Fragen einer Woche an den laufenden Service, Protokoll in `logs/traffic_week1.jsonl` |
| `python report.py` | Latenz Ø/max, Kosten, Ablehnungsquote, Prüfer-Wert je Woche, Alarm ab 20 % Ablehnung |
| `python ingest.py` | Index neu aufbauen (nach Änderung von `folders:` in `config.yaml`) |

| Kennzahl | typische Ursache bei Anstieg |
| --- | --- |
| Latenz | größeres oder überlastetes Modell, mehr Quellen je Frage |
| Kosten | längere Prompts, mehr Tokens, teureres Modell |
| Ablehnungsquote | neue Fragen oder Doku, die nicht im Index sind (Drift) |
| Prüfer-Wert sinkt | erfundene Aussagen, Modellwechsel beim Anbieter |
