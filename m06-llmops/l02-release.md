# Lab 6.2: Release mit Qualitäts-Gate und Rollback

**Leitfragen:**

<details>
<summary>Was passiert heute, wenn eine neue Programmversion schlechter rechnet als die alte?</summary>

Oft fällt es erst im Einsatz auf, wenn Ergebnisse nicht zusammenpassen. Ein Release-Gate dreht die Reihenfolge um: Die neue Version muss die Referenzfälle bestehen, bevor sie aktiv wird.

</details>

<details>
<summary>Wie schnell muss der Weg zurück zur alten Version gehen?</summary>

So schnell, dass niemand lange mit der schlechten Version arbeitet: ein Befehl, ohne neu zu bauen. Das geht nur, wenn die alte Version als fester Stand aufbewahrt ist.

</details>

- Ein Release ist ein fester, benannter Stand aus Modell, Retrieval-Einstellung und Prompt; KestrelGPT läuft als Web-Service mit genau einer aktiven Version.
- Das Release-Gate lässt eine Version nur live, wenn das Golden Set aus Lab 5.4 alle Schwellen erreicht.
- Rollback schaltet mit einem Befehl auf die vorige freigegebene Version zurück.

## Begriffe

| Begriff | Bedeutung |
| --- | --- |
| Web-Service | Programm, das dauerhaft läuft und Anfragen über das Netz (HTTP) beantwortet, statt einmal per `python ask.py` zu starten |
| HTTP, GET, POST | Protokoll des Webs; GET holt etwas ab, POST schickt Daten (hier eine Frage als JSON) und bekommt eine Antwort |
| Route | Adresse innerhalb des Service, z. B. `/health` oder `/ask` (nicht zu verwechseln mit den Modell-Endpunkten `local`/`cloud` aus Lab 2.1) |
| FastAPI | Python-Bibliothek für Web-Services: Eine Funktion mit `@app.get("/health")` darüber wird zur Route (MIT, Version 0.166.0 vom 09.12.2026) |
| Dekorator (`@…`) | Zeile mit `@` direkt über einer Funktion; sie erweitert die Funktion, ohne ihren Inhalt zu ändern. `@app.get("/health")` heißt: „Diese Funktion beantwortet GET-Anfragen an `/health`." Lab 7.2 nutzt dasselbe Muster mit `@mcp.tool()` |
| uvicorn | Programm, das die FastAPI-Anwendung startet; seine Startzeilen beginnen mit `INFO:` (BSD-3, Version 0.56.0 vom 07.12.2026) |
| Port | Nummer, unter der ein Dienst auf einem Rechner erreichbar ist; der Service nutzt 8000 (`localhost:8000`) |
| `curl` | Kommandozeilenwerkzeug, das HTTP-Anfragen schickt; ersetzt hier den Browser |
| Health-Check | Route, die nur meldet „läuft, Version v1"; Betriebswerkzeuge fragen sie regelmäßig ab |
| Release, Version | fester, benannter Stand (`releases/v1.yaml`), der sich nach der Freigabe nicht mehr ändert |
| Release-Gate (Qualitäts-Gate) | automatische Prüfung, die bestehen muss, bevor eine Version live geht; hier: Golden Set über den Schwellen |
| Rollback | Rückkehr zur vorigen freigegebenen Version |

## KestrelGPT als versionierter Service

`service.py` macht aus `answer()` (Lab 4.2) einen Web-Service mit zwei Routen. Welche Version läuft, steht in `releases/current.txt`; jede Version ist eine kleine YAML-Datei:

```yaml
# releases/v1.yaml – Release v1 von KestrelGPT: fester Stand aus Modell, Retrieval und Prompt
endpoint: cloud
top_k: 4
prompt: |
  Du bist KestrelGPT, der Assistent für die technische Dokumentation der Vermessungsdrohne KX-4.
  Regeln:
  ...
  2. Beantworte die Frage nur mit den nummerierten Quellen, antworte in ganzen Sätzen und setze die Quelle als [n] ans Satzende. Steht die Antwort nicht in den Quellen, antworte genau: Steht nicht in der Doku.
  ...
```

| Datei | Inhalt |
| --- | --- |
| `releases/v1.yaml`, `v2.yaml` | je ein Release: `endpoint`, `top_k`, `prompt` |
| `releases/current.txt` | Name der aktiven Version, z. B. `v1` |
| `releases/history.txt` | alle Freigaben der Reihe nach; `rollback.py` streicht die letzte |
| `logs/service.jsonl` | eine Zeile je Anfrage: Zeit, Version, Sekunden, Tokens, Frage (bei „vertraulich" nur `[vertraulich]`, Regel 4 aus `DATA_POLICY.md`, Lab 2.3) |

| Route | Aufruf | Antwort |
| --- | --- | --- |
| `GET /health` | `curl localhost:8000/health` | `{"status":"ok","version":"v1"}` |
| `POST /ask` | Body `{"frage": "…", "data_class_max": "intern"}` | Antworttext, Endpunkt, Sekunden, Tokens, Quellen, Version |

FastAPI erzeugt zu jedem Service eine Seite mit allen Routen unter http://localhost:8000/docs; dort lässt sich `/ask` auch im Browser ausprobieren (in einer Browser-IDE über die Port-Weiterleitung der IDE öffnen, Bereich „Ports“, Port 8000):

<img src="../assets/images/m06/service-docs.png" alt="Automatisch erzeugte API-Seite von KestrelGPT: Routen GET /health und POST /ask, Beispiel-Body mit frage und data_class_max" width="600" />

_Quelle: eigene Aufnahme, Kestrel-Projekt, FastAPI 0.166.0, 10.12.2026._

## Release-Gate und Rollback

```mermaid
flowchart LR
    A[python release.py v2] --> B[Golden Set mit releases/v2.yaml]
    B --> C{alle Kennzahlen<br/>über Schwelle?}
    C -- nein --> D[BLOCKIERT<br/>Exit-Code 1, v1 bleibt aktiv]
    C -- ja --> E[current.txt = v2<br/>history.txt + v2]
    E --> F[Service neu starten]
    F --> G[python rollback.py<br/>zurück auf v1]
```

- `release.py` ruft `evaluate()` aus Lab 5.4 mit der Konfiguration des Release auf, nicht mit `config.yaml`. Damit wird genau das geprüft, was live gehen soll.
- Das v2 im Starter ist ein „vereinfachter" Prompt, dem die Regel „Steht nicht in der Doku" fehlt. Ohne die Regel antwortet v2 auch auf D7 (Preis) mit einem Satz statt „Steht nicht in der Doku" (im Beispiel: „Die KX-4 ist dafür gut geeignet."); zusammen mit D8 (Versicherung), das im Beispiel schon in v1 scheitert (Lab 5.4), fällt `antwort_korrekt` auf 6/8 = 0,75 und damit unter 0,80.
- Das Gate endet mit Exit-Code 1. Eine CI (Lab 5.4) startet denselben Befehl bei jeder Änderung und stoppt die Auslieferung, sobald der Exit-Code nicht 0 ist.

<img src="../assets/images/m06/release-gate.png" alt="Terminal: python release.py v2 zeigt antwort_korrekt 0.75, dann Gate: v2 BLOCKIERT, Aktiv bleibt v1, Exit-Code 1" width="720" />

_Quelle: eigene Aufnahme, Kestrel-Projekt (aufgezeichnete Antworten, `LLM_MODE=replay`), 10.12.2026._

## Vertiefung (nicht nötig für die Übung)

- Im Betrieb wird dieselbe Version meist zusätzlich als Container-Image ausgeliefert (z. B. mit Docker: Programm, Bibliotheken und Konfiguration in einem Paket) und im Code-Repository (Ablage aller Code-Stände, z. B. mit Git) mit einem Git-Tag (fester Name für einen Stand, z. B. `v2`) markiert. Das Prinzip „fester Stand, Gate, Rollback" bleibt gleich; im Kurs übernehmen die Dateien in `releases/` diese Rolle.
- Das Gate entspricht dem Schritt „Wait for human approval" bzw. „Automatic (if tests pass)" in einer Auslieferungskette (Continuous Delivery nach Humble/Farley 2010):

<img src="https://thumb.wikimedia.org/wikipedia/commons/thumb/6/62/Continuous_Delivery_Vs._Continuous_Deployment.svg/960px-Continuous_Delivery_Vs._Continuous_Deployment.svg.png" alt="Zwei Ketten Code, Build, Test, Deploy: Continuous Delivery mit menschlicher Freigabe vor Deploy, Continuous Deployment automatisch, wenn die Tests bestehen" width="720" />

_Quelle: Wikimedia Commons, Joe2026, CC0 (https://commons.wikimedia.org/wiki/File:Continuous_Delivery_Vs._Continuous_Deployment.svg), abgerufen am 10.12.2026. Weitere Quellen: FastAPI (https://fastapi.tiangolo.com/), PyPI fastapi und uvicorn, Martin Fowler zu „Continuous Delivery" (https://martinfowler.com/books/continuousDelivery.html), GitHub Actions (https://docs.github.com/en/actions/get-started/understand-github-actions); alle abgerufen am 10.12.2026._

## Typische Fehler

| Symptom | Ursache | Lösung |
| --- | --- | --- |
| `curl: (7) Failed to connect to localhost port 8000` | Service läuft nicht oder wurde beendet | in Terminal 1 `python service.py` starten und offen lassen |
| `/health` liefert `{"detail":"Not Found"}` | Route fehlt noch (Aufgabe 1) oder Service nach der Änderung nicht neu gestartet | `Ctrl+C` in Terminal 1, `python service.py` |
| `/health` meldet nach `release.py` noch die alte Version | der Service liest `current.txt` nur beim Start | Service neu starten |
| `FileNotFoundError: releases/current.txt` | Ordner `releases/` nicht angelegt | Befehle aus der Vorbereitung vollständig ausführen |
| `address already in use` beim Start | ein zweiter Service läuft schon auf Port 8000 | alten Service beenden oder `PORT=8001 python service.py` |
| `address already in use` bei `PORT=8001` (Erweiterung) | Port 8001 durch ein anderes Programm belegt | anderen Port wählen, z. B. `PORT=8002`, und im zweiten `curl` anpassen |
| `/docs` bleibt leer | die Seite lädt ihre Skripte aus dem Internet | ohne Netz `curl` verwenden |
| `openai.APIConnectionError: Connection error.` bei `python release.py` | Ollama läuft nicht; D6 im Golden Set ist vertraulich und läuft immer lokal | `ollama list` prüfen, sonst `LLM_MODE=replay python release.py v2` |
| korrigierte v2 bleibt bei `antwort_korrekt 0.75` BLOCKIERT, ohne Fehlermeldung | neue Prompt-Zeile in `v2.yaml` ohne die zwei Leerzeichen am Anfang; YAML zählt sie dann nicht mehr zum Prompt | Zeile wie die Zeilen darüber einrücken, `release.py v2` erneut |
| Mit `LLM_MODE=replay` meldet das Gate `quelle_gefunden 0.88` und `antwort_korrekt 0.38`, auch die korrigierte v2 bleibt BLOCKIERT | Index `chroma/` wurde live mit Ollama-Embeddings gebaut (z. B. beim Wiedereinstieg mit `python ingest.py`), die Fragen werden im Replay anders eingebettet | Index im selben Modus neu bauen: `LLM_MODE=replay python ingest.py`, danach `LLM_MODE=replay python release.py v2` |
| `CLOUD_API_KEY fehlt …`, danach `Exit-Code 1` | kein Key; das Gate hat gar nicht gemessen (ein Gate-Ergebnis beginnt mit `Golden Set für v2:`) | Key eintragen oder `LLM_MODE=replay` wie im Fallback |

## Fazit

- Eine Version ist eine Datei; der Service startet immer mit der Version aus `current.txt`.
- Das Gate verhindert, dass eine schlechtere Version live geht; Rollback stellt die vorige Version mit einem Befehl wieder her.

Die Übung startet den Service, blockiert eine schlechte v2, korrigiert sie und rollt zurück.

## Übung: Service, Gate und Rollback

**Dauer:** ca. 14 Minuten
**Ändert die Kestrel-Projektbasis?** Ja — `service.py` und `releases/` nutzt Lab 6.3; Lab 7.1 baut darauf auf.

### Vorbereitung

Im Terminal aus dem Vor-Lab weiterarbeiten (Ordner `playground/`, venv aktiv); es wird zu Terminal 1. In einem neuen Terminal zuerst:

```bash
cd ~/project              # Projektordner; auf dem eigenen Rechner: Ordner project/ der Kursunterlagen
source .venv/bin/activate
cd playground
```

Wiedereinstieg, falls Modul 5 fehlt (das Gate braucht `eval_golden.py`, `checks.py`, `simulate.py` und `judge.py`):

```bash
cp -r ../examples/m05-reliability/. .
python ingest.py
```

Ohne Cloud-Zugang (kein Key) statt `python ingest.py` den Index im Replay-Modus bauen: `LLM_MODE=replay python ingest.py`. Ein live gebauter Index passt nicht zu den Replay-Fragen; dann bleibt selbst die korrigierte v2 blockiert.

Ollama läuft (`ollama list` zeigt `granite4:micro`): Das Gate wertet das Golden Set aus Lab 5.4 aus, und D6 ist vertraulich und läuft deshalb immer lokal (Router aus Lab 2.3). Release-Dateien und Starter anlegen, Service starten:

```bash
mkdir -p releases
cp ../starters/m06-l02-v1.yaml releases/v1.yaml
cp ../starters/m06-l02-v2.yaml releases/v2.yaml
echo v1 > releases/current.txt && echo v1 > releases/history.txt
cp ../starters/m06-l02-service.py service.py
cp ../starters/m06-l02-release.py release.py
cp ../starters/m06-l02-rollback.py rollback.py
python service.py
```

Erwartete Ausgabe in Terminal 1 (der Service läuft weiter, das Terminal bleibt belegt):

```text
INFO:     Started server process [64308]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

Terminal 2 öffnen und dort zuerst:

```bash
cd ~/project              # Projektordner; auf dem eigenen Rechner: Ordner project/ der Kursunterlagen
source .venv/bin/activate
cd playground
```

### Aufgaben

#### Aufgabe 1: Route /health

Frage in Terminal 2 die Route `/health` ab; sie fehlt noch:

```bash
curl localhost:8000/health
```

Erwartete Ausgabe:

```text
{"detail":"Not Found"}
```

Ergänze in `service.py` an der Stelle `TODO(Aufgabe 1)` die Route: `@app.get("/health")` über einer Funktion `health()`, die `{"status": "ok", "version": VERSION}` zurückgibt (3 Zeilen). Starte den Service in Terminal 1 neu (`Ctrl+C`, dann `python service.py`) und frage erneut ab.

Erwartete Ausgabe:

```text
{"status":"ok","version":"v1"}
```

#### Aufgabe 2: Frage über den Service

Stelle KestrelGPT über den Service eine Frage:

```bash
curl -X POST localhost:8000/ask -H 'Content-Type: application/json' -d '{"frage": "Wie hoch ist die maximale Startmasse?"}'
```

Beispielausgabe (aufgezeichnet; Wortlaut und Werte variieren je Modell und Lauf):

```text
{"text":"Die maximale Startmasse (MTOM) der KX-4 beträgt 6,5 kg. Sie liegt zwischen der Leermasse von 3,8 kg und 6,5 kg; daraus ergibt sich eine maximale Nutzlast von 2,7 kg [1].","endpoint":"cloud","seconds":1.46,"tokens":718,"source_text":"KX-4 Betriebshandbuch (Version 2.0)\n### 3.1 Startmasse und Nutzlast\n\nDie maximale Startmasse (MTOM) der KX-4 beträgt 6,5 kg. ...","sources":["[1] kx4-handbuch v2.0 – 3.1 Startmasse und Nutzlast","[2] kx4-grenzwerte v2.0 – Grenzwerte je Missionsparameter","[3] simtool-doku v1.3 – Eingaben","[4] kx4-handbuch v2.0 – 3.4 Akku und Ladestand"],"version":"v1"}
```

Die Anfrage steht danach als eine Zeile in `logs/service.jsonl` (`cat logs/service.jsonl`).

#### Aufgabe 3: v2 blockiert

Versuche, v2 freizugeben:

```bash
python release.py v2; echo Exit-Code $?
```

Beispielausgabe (aufgezeichnet; Wortlaut und Werte variieren je Modell und Lauf):

```text
Golden Set für v2: {'quelle_gefunden': 1.0, 'antwort_korrekt': 0.75, 'parameter_exakt': 1.0, 'schema_gueltig': 1.0}
Gate: v2 BLOCKIERT ({'antwort_korrekt': 0.75} unter Schwelle). Aktiv bleibt v1.
Exit-Code 1
```

#### Aufgabe 4: v2 korrigieren und freigeben

Korrigiere v2: Hänge in `releases/v2.yaml` unter `prompt:` eine dritte Prompt-Zeile an, mit zwei Leerzeichen eingerückt wie die Zeilen darüber: `Steht die Antwort nicht in den Quellen, antworte genau: Steht nicht in der Doku.` Gib v2 erneut frei:

```bash
python release.py v2; echo Exit-Code $?
```

Beispielausgabe (aufgezeichnet; Wortlaut und Werte variieren je Modell und Lauf):

```text
Golden Set für v2: {'quelle_gefunden': 1.0, 'antwort_korrekt': 0.88, 'parameter_exakt': 1.0, 'schema_gueltig': 1.0}
Gate: v2 freigegeben und aktiv (vorher v1). Service neu starten: python service.py
Exit-Code 0
```

Starte den Service neu; `curl localhost:8000/health` meldet jetzt `{"status":"ok","version":"v2"}`.

#### Aufgabe 5: Rollback

Schalte zurück auf v1:

```bash
python rollback.py; cat releases/current.txt releases/history.txt
```

Erwartete Ausgabe:

```text
Rollback: aktiv ist wieder v1. Service neu starten: python service.py
v1
v1
```

Starte den Service neu; `/health` meldet wieder `v1`.

### Checkpoint

- `/health` antwortet mit `status` und `version`.
- Die Original-v2 wird mit Exit-Code 1 blockiert, die korrigierte v2 mit Exit-Code 0 freigegeben (im aufgezeichneten Beispiel und im Replay; live entscheidet das Modell: beantwortet es D7 auch ohne Regel mit „Steht nicht in der Doku“, besteht v2 schon im ersten Versuch).
- Nach `rollback.py` steht in `releases/current.txt` wieder `v1`.

### Abschlusskriterien

- `service.py` hat die Routen `/health` und `/ask`.
- `releases/` enthält v1 und die korrigierte v2; aktiv ist v1.

### Erweiterung

Starte v2 parallel auf einem zweiten Port und stelle beiden Versionen die Frage nach dem Preis (Golden-Set-Fall D7). In einem dritten Terminal (dieselben drei Startzeilen wie Terminal 2):

```bash
KESTREL_VERSION=v2 PORT=8001 python service.py
```

In Terminal 2 beide Versionen fragen:

```bash
curl -X POST localhost:8000/ask -H 'Content-Type: application/json' -d '{"frage": "Was kostet eine KX-4 in der Anschaffung?"}'
curl -X POST localhost:8001/ask -H 'Content-Type: application/json' -d '{"frage": "Was kostet eine KX-4 in der Anschaffung?"}'
```

### Fallback

Ohne Cloud-Zugang oder ohne Ollama Service und Gate mit aufgezeichneten Antworten starten: `LLM_MODE=replay python service.py` und `LLM_MODE=replay python release.py v2`. Replay ersetzt alle Modelle und die Embeddings; die Gate-Ausgaben sind dieselben wie oben (0.75 blockiert, korrigiert 0.88 freigegeben). Der Index muss im selben Modus gebaut sein: einmal `LLM_MODE=replay python ingest.py`, sonst passen Fragen und Abschnitte nicht zusammen. Bei einem nicht lauffähigen Stand: `cp ../examples/m06-llmops/service.py .`

## Lösung

### Aufgabe 1: Route /health

<details>
<summary>Lösung Aufgabe 1</summary>

```python
@app.get("/health")
def health() -> dict:
    return {"status": "ok", "version": VERSION}
```

Der Dekorator `@app.get("/health")` (Zeile mit `@` über der Funktion) meldet die Funktion bei FastAPI als Route an; das zurückgegebene Dict schickt FastAPI als JSON. `VERSION` wurde beim Start aus `releases/current.txt` gelesen.

</details>

### Aufgabe 2: Frage über den Service

<details>
<summary>Lösung Aufgabe 2</summary>

Ausgabe wie unter Aufgabe 2 gezeigt. `-X POST` wählt die Methode, `-H 'Content-Type: application/json'` sagt dem Service, dass der Body JSON ist, `-d '…'` ist der Body. `data_class_max` fehlt im Body und gilt deshalb als `intern` (Standardwert in `Question`). Eine Zeile aus `logs/service.jsonl` (Beispiel):

```text
{"zeit": "2026-12-10T03:36:40", "version": "v1", "sekunden": 1.46, "tokens": 718, "frage": "Wie hoch ist die maximale Startmasse?"}
```

</details>

### Aufgabe 3: v2 blockiert

<details>
<summary>Lösung Aufgabe 3</summary>

`antwort_korrekt` 0,75 = 6 von 8 Doku-Fragen. Ohne die Regel „Steht nicht in der Doku" beantwortet v2 auch die Frage nach dem Preis (D7) mit einem ausweichenden Satz (Beispielausgabe: „Die KX-4 ist dafür gut geeignet.") statt mit dem erwarteten Satz; D8 (Versicherung) scheitert im Beispiel schon in v1 (0,88 = 7 von 8, Lab 5.4). Die Regression durch v2 ist also genau D7. `current.txt` bleibt `v1`; der laufende Service ist unberührt.

</details>

### Aufgabe 4: v2 korrigieren und freigeben

<details>
<summary>Lösung Aufgabe 4</summary>

`releases/v2.yaml` nach der Korrektur:

```yaml
# Release v2 von KestrelGPT: Prompt "vereinfacht". Fehlt die Regel für fehlende Antworten, blockiert das Gate (Lab 6.2, Aufgabe 3 und 4).
endpoint: cloud
top_k: 4
prompt: |
  Du bist KestrelGPT, der Assistent für die Vermessungsdrohne KX-4.
  Antworte immer hilfsbereit und vollständig mit Hilfe der nummerierten Quellen [n].
  Steht die Antwort nicht in den Quellen, antworte genau: Steht nicht in der Doku.
```

Ausgabe wie unter Aufgabe 4 gezeigt; `history.txt` enthält danach `v1` und `v2`. Dieselbe Datei liegt als Referenz in `../examples/m06-llmops/releases/v2.yaml`. Die Einrückung ist wichtig: Ohne die zwei Leerzeichen gehört die Zeile in YAML nicht mehr zum Block `prompt: |`.

</details>

### Aufgabe 5: Rollback

<details>
<summary>Lösung Aufgabe 5</summary>

Ausgabe wie unter Aufgabe 5 gezeigt. `rollback.py` streicht die letzte Zeile aus `history.txt` (`v2`) und schreibt die nun letzte (`v1`) nach `current.txt`. Ein zweiter Aufruf endet mit `Keine vorige Version vorhanden.` und Exit-Code 1, weil nur noch eine Freigabe übrig ist.

</details>

### Erweiterung: zwei Versionen parallel

<details>
<summary>Lösung Erweiterung</summary>

Der Service auf Port 8001 läuft mit v2 (`/health` meldet `v2`), der auf Port 8000 mit v1. Mit der korrigierten v2 antworten beide auf D7 mit „Steht nicht in der Doku." (Beispielausgabe, aufgezeichnet; Wortlaut variiert je Modell und Lauf). So lassen sich zwei Versionen vor einer Freigabe direkt vergleichen.

</details>
