# Lab 5.4: Golden Set und Regressionstests

**Leitfragen:**

<details>
<summary>Wie fiele heute auf, dass ein Modell-Update die Antworten schlechter gemacht hat?</summary>

Meist erst durch Beschwerden. Messbar wird es nur mit einem festen Satz Fragen, deren richtige Antwort bekannt ist, der nach jeder Änderung erneut läuft und Zahlen liefert.

</details>

<details>
<summary>Wie viele Beispiele braucht es, um einer Änderung zu trauen?</summary>

Mehr, als man denkt: Bei 8 Doku-Fragen verschiebt eine einzige Antwort die Quote um 12,5 Prozentpunkte. Ein kleiner Satz (hier 14 Fälle) reicht als Frühwarnung; für Entscheidungen zwischen ähnlich guten Varianten braucht es deutlich mehr Fälle.

</details>

- LLM-Systeme werden still schlechter: Ein neues Modell, ein geänderter Prompt, ein neuer Index oder neue Doku ändern Antworten, ohne dass ein Fehler gemeldet wird.
- Ein Golden Set ist eine feste Liste von Eingaben mit erwartetem Ergebnis; Kennzahlen mit Schwellenwerten machen daraus einen automatischen Test.
- Die Testpyramide ordnet alle Tests: viele schnelle, exakte Tests für Code unten, wenige langsame, statistische Tests für das LLM-Verhalten oben.

## Begriffe

| Begriff | Bedeutung |
| --- | --- |
| Regression | Rückschritt: Etwas, das funktioniert hat, funktioniert nach einer Änderung nicht mehr |
| Regressionstest | Test, der nach jeder Änderung erneut läuft und Rückschritte meldet; die Sammlung heißt Regressions-Suite |
| Golden Set | Feste Liste von Eingaben mit erwartetem Ergebnis und Quelle, von Fachleuten festgelegt (wie ein Satz Prüfteile mit bekannten Maßen) |
| Kennzahl (Metrik) | Ein Messwert zwischen 0 und 1, z. B. Anteil der Fragen mit richtiger Antwort |
| Schwellenwert | Mindestwert einer Kennzahl, z. B. 0,80; darunter gilt der Test als nicht bestanden |
| Exit-Code | Zahl, die ein Programm beim Beenden zurückgibt: 0 = Erfolg, alles andere = Fehler; `echo $?` zeigt den Exit-Code des letzten Befehls |
| deterministisch / statistisch | Code liefert bei gleicher Eingabe immer dasselbe (deterministisch); ein LLM kann leicht abweichen, deshalb wird eine Quote gemessen (statistisch) |
| Unit-Test | Test einer einzelnen Funktion ohne äußere Dienste, läuft in Millisekunden (aus Lab 3.2) |
| Integrationstest | Test mehrerer Bausteine zusammen, z. B. Prüfschicht mit Simulation |
| End-to-End-Test (E2E) | Test des ganzen Systems von der Eingabe bis zur Antwort, mit echtem Modell und Index |
| CI (Continuous Integration) | Server, der bei jeder Änderung am Code automatisch die Tests startet (z. B. GitHub Actions, GitLab CI) |

## Golden Set von KestrelGPT

[`tests/golden_set.yaml`](../project/tests/golden_set.yaml) enthält 14 Fälle in zwei Arten:

| Art | Fälle | Eingabe | erwartet | Kennzahl |
| --- | --- | --- | --- | --- |
| Doku-Frage | D1–D8 | Frage an KestrelGPT, z. B. „Wie hoch ist die maximale Startmasse der KX-4?" | Stichwort in der Antwort („6,5 kg") und eine der erwarteten Quellen (`kx4-handbuch` …) | `quelle_gefunden`, `antwort_korrekt` |
| Extraktion | E1–E6 | Missionsanfrage in Alltagssprache (E1–E3) oder Kestrel-Kürzeln wie `SM 5,4 \| RL 8` (E4–E6) | alle 7 Parameter exakt | `parameter_exakt`, `schema_gueltig` |

D7 und D8 fragen nach Dingen, die nicht in der Doku stehen (Preis, Versicherung); erwartet ist „Steht nicht in der Doku" (Regel aus Lab 4.3). D6 ist vertraulich und läuft deshalb über das lokale Modell (Router aus Lab 2.3).

`eval_golden.py` berechnet die vier Kennzahlen und vergleicht sie mit `THRESHOLDS`:

| Kennzahl | Schwelle | bedeutet bei diesem Golden Set |
| --- | --- | --- |
| `quelle_gefunden` | 0,90 | bei 8 Fragen darf keine Quelle fehlen (7/8 = 0,88) |
| `antwort_korrekt` | 0,80 | eine falsche Antwort erlaubt (7/8 = 0,88), zwei nicht (6/8 = 0,75) |
| `parameter_exakt` | 0,80 | ein falscher Extraktionsfall erlaubt (5/6 = 0,83), zwei nicht (4/6 = 0,67) |
| `schema_gueltig` | 0,90 | jede Extraktion muss gültiges JSON mit allen Pflichtangaben liefern |

Schwellen statt 100 %: Ein LLM-System muss nicht jeden Fall treffen, aber es darf nicht schlechter werden als vereinbart (Hamel Husain, „Your AI Product Needs Evals", 29.03.2024). Wird eine Schwelle verfehlt, endet `eval_golden.py` mit Exit-Code 1; damit kann jedes Werkzeug (pytest, CI, das Release-Gate in Lab 6.2) das Ergebnis automatisch auswerten. OpenAI empfiehlt, solche Evaluationen bei jeder Änderung laufen zu lassen.

<img src="https://www.promptfoo.dev/assets/images/self-grading-results-cf6ef78db5925c96692072765d008f19.jpg" alt="promptfoo-Ergebnisansicht: zwei Prompt-Varianten am selben Modell, 40 Prozent gegen 80 Prozent bestandene Fälle, Zeilen mit PASS und FAIL" width="720" />

Werkzeuge wie promptfoo (MIT, seit 03/2026 laut Ankündigung Teil von OpenAI) und DeepEval (Apache-2.0) machen dasselbe wie `eval_golden.py`: Fälle laufen lassen, Kennzahlen vergleichen, vorher gegen nachher.

_Quelle: promptfoo-Doku (https://www.promptfoo.dev/docs/intro/), abgerufen am 10.12.2026. Weitere Quellen: https://hamel.dev/blog/posts/evals/ ; https://developers.openai.com/api/docs/guides/evaluation-best-practices ; https://www.promptfoo.dev/blog/promptfoo-joining-openai ; https://deepeval.com/docs/getting-started; alle abgerufen am 10.12.2026._

## Testpyramide für LLM-Systeme

Die Testpyramide (Mike Cohn 2009, beschrieben von Martin Fowler 01.05.2012) sagt: viele schnelle Tests unten, wenige langsame oben. Für KestrelGPT sieht sie im Arbeitsordner so aus:

| Ebene | Datei | Tests | prüft | Art | Laufzeit |
| --- | --- | --- | --- | --- | --- |
| oben: Golden Set (E2E) | `test_golden.py` | 1 Test über 14 Fälle | LLM-Verhalten mit echtem Index und Modell | statistisch, Quote ≥ Schwelle | Sekunden bis Minuten, kostet Tokens |
| Mitte: Prüfschichten (Integration) | `test_checks.py` | 4 | Grenzen und Plausibilität aus Lab 5.2 zusammen mit `simulate.py` | deterministisch | Millisekunden |
| unten: Berechnungscode (Unit) | `test_simulate.py`, `test_units.py`, `test_router.py` | 18 | Formeln, Einheiten, Router (Lab 2.3, 3.2) | deterministisch, exakt | Millisekunden |

Unten wird exakt geprüft (`143,8 Wh` ist richtig oder falsch), oben gegen eine Quote. Ein Fehler in der Formel fällt unten in Millisekunden auf; ein schlechteres Modell fällt nur oben auf. `pytest -q` im Arbeitsordner startet alle Ebenen zusammen.

<img src="https://thumb.wikimedia.org/wikipedia/commons/thumb/a/a4/Testing_Pyramid.png/330px-Testing_Pyramid.png" alt="Testpyramide: unten breit Unit, in der Mitte Integration, oben schmal E2E" width="300" />

_Quelle: Wikimedia Commons, Mike Wacker, gemeinfrei (https://commons.wikimedia.org/wiki/File:Testing_Pyramid.png), abgerufen am 10.12.2026; Martin Fowler, „TestPyramid", 01.05.2012 (https://martinfowler.com/bliki/TestPyramid.html), abgerufen am 10.12.2026._

## Typische Fehler

| Symptom | Ursache | Lösung |
| --- | --- | --- |
| `ModuleNotFoundError: No module named 'ask'` | `ask.py` aus Lab 4.2 fehlt im Arbeitsordner | `cp ../examples/m04-rag/ask.py .` |
| `chromadb.errors.NotFoundError: Collection [kestrel] does not exist` | Index `chroma/` fehlt im Arbeitsordner | `python ingest.py` |
| `openai.APIConnectionError: Connection error.` bei `python eval_golden.py` | Ollama läuft nicht; D6 ist vertraulich und läuft immer lokal (Router aus Lab 2.3), die Embeddings kommen ebenfalls aus Ollama | `ollama list` prüfen (zeigt `granite4:micro`), sonst `LLM_MODE=replay python eval_golden.py` |
| Mit `LLM_MODE=replay` meldet `eval_golden.py` `quelle_gefunden 0.88`, `antwort_korrekt 0.38` und `NICHT bestanden`, oder `test_golden.py` fällt durch | Index `chroma/` wurde live mit Ollama-Embeddings gebaut, die Fragen werden im Replay anders eingebettet | Index im selben Modus neu bauen: `LLM_MODE=replay python ingest.py` (zurück zu live: `python ingest.py`) |
| `CLOUD_API_KEY fehlt …`, danach `Exit-Code 1` | kein Key in `../.env`; das Programm bricht vor der Messung ab (kein Gate-Ergebnis) | Key eintragen oder Replay wie in der Vorbereitung |
| `pytest` sammelt `test_golden.py`, läuft aber minutenlang | Golden Set ruft für jeden Fall echte Modelle auf; mit `endpoint: local` auf CPU mehrere Minuten | für schnelle Läufe nur `pytest -q test_checks.py`, Golden Set gezielt starten |
| Nach dem Modelltausch laufen auch spätere Labs mit dem lokalen Modell | `config.yaml` steht noch auf `endpoint: local` | zurück auf `endpoint: cloud` |

## Fazit

- Das Golden Set misst das LLM-Verhalten mit vier Kennzahlen; Schwellenwerte und Exit-Code machen daraus einen Test, der bei jeder Änderung läuft.
- Die Testpyramide trennt exakte Tests für Code (unten, schnell) von Quoten für das LLM (oben, langsam); beide sind nötig.

Die Übung macht aus Golden Set und Prüfschichten eine Regressions-Suite und misst einen Modelltausch.

## Übung: Regressions-Suite mit Vorher-nachher-Wert

**Dauer:** ca. 18 Minuten
**Ändert die Kestrel-Projektbasis?** Ja — `eval_golden.py` ist das Release-Gate in Lab 6.2 und liefert die Kennzahlen für Lab 6.1.

### Vorbereitung

Im Terminal aus dem Vor-Lab weiterarbeiten (Ordner `playground/`, venv aktiv). In einem neuen Terminal zuerst:

```bash
cd ~/project              # Projektordner; auf dem eigenen Rechner: Ordner project/ der Kursunterlagen
source .venv/bin/activate
cd playground
```

Wiedereinstieg, falls `judge.py` oder `checks.py` fehlen: `cp ../examples/m05-reliability/judge.py ../examples/m05-reliability/checks.py .`

Ollama läuft (`ollama list` zeigt `granite4:micro`): D6 im Golden Set ist vertraulich und läuft deshalb immer lokal (Router aus Lab 2.3), auch bei `endpoint: cloud`.

**Ohne Cloud-Zugang (kein Key) durchgehend im Replay arbeiten**, und zwar ab hier für das ganze Lab. Zuerst nur den Index im Replay-Modus neu bauen:

```bash
LLM_MODE=replay python ingest.py
```

Danach jeden Befehl dieses Labs mit `LLM_MODE=replay` davor starten, z. B. `LLM_MODE=replay python eval_golden.py; echo Exit-Code $?` in Aufgabe 1 (`eval_golden.py` kommt erst mit dem Starter unten in den Arbeitsordner).

Grund: Replay ersetzt auch die Embeddings. Ein Index, der live mit Ollama gebaut wurde, passt nicht zu Fragen, die im Replay eingebettet werden; dann sinken `quelle_gefunden` still auf 0.88 und `antwort_korrekt` auf 0.38, als wäre das Modell schlecht.

Starter kopieren und die Prüfschicht-Tests starten:

```bash
cp ../starters/m05-l04-eval_golden.py eval_golden.py
cp ../starters/m05-l04-test_golden.py test_golden.py
cp ../starters/m05-l04-test_checks.py test_checks.py
pytest -q test_checks.py
```

Erwartete Ausgabe (Laufzeit variiert):

```text
..                                                                       [100%]
2 passed in 0.52s
```

Jeder Punkt ist ein bestandener Test. `test_golden.py` ist fertig: Er ruft `evaluate()` auf und prüft jede Kennzahl mit `assert` (aus Lab 3.2) gegen ihre Schwelle.

### Aufgaben

#### Aufgabe 1: Vorher-Wert messen

Miss den Vorher-Wert des Golden Sets mit dem aktuellen Modell (`endpoint: cloud` in `config.yaml`) und lies den Exit-Code:

```bash
python eval_golden.py; echo Exit-Code $?
```

Ein Lauf dauert mit Cloud-Zugang etwa 45–90 s (D6 und die Embeddings rechnet Ollama lokal), im Replay wenige Sekunden.

Beispielausgabe (aufgezeichnet; Wortlaut und Werte variieren je Modell und Lauf). Die Cloud-Antworten stammen aus aufgezeichneten Antworten, Suche und D6 liefen live:

```text
Golden Set mit Endpunkt 'cloud':
  quelle_gefunden   1.00  (Schwelle 0.90)  OK
  antwort_korrekt   0.88  (Schwelle 0.80)  OK
  parameter_exakt   1.00  (Schwelle 0.80)  OK
  schema_gueltig    1.00  (Schwelle 0.90)  OK
Ergebnis: bestanden
Exit-Code 0
```

Ohne Key erscheint stattdessen nur `CLOUD_API_KEY fehlt in .env (OpenRouter). …` und danach `Exit-Code 1`. Das ist kein durchgefallenes Gate: Das Programm hat vor der ersten Messung abgebrochen, und jeder Abbruch endet mit Exit-Code 1. Ein Gate-Ergebnis erkennt man an den vier Kennzahlzeilen und der Zeile `Ergebnis:`. Weiter mit den Replay-Befehlen aus der Vorbereitung.

#### Aufgabe 2: Test für Wind über dem Limit

Ergänze in `test_checks.py` an der Stelle `TODO(Aufgabe 2)` einen Test `test_wind_ueber_limit`, der prüft, dass `limit_errors({**OK, "wind_ms": 14})` einen Fehler liefert (2 Zeilen). `{**OK, "wind_ms": 14}` kopiert die gültige Mission `OK` und ersetzt nur den Wind.

#### Aufgabe 3: Test für zu starken Gegenwind

Ergänze an der Stelle `TODO(Aufgabe 3)` einen Test `test_gegenwind_zu_stark_fuer_reisegeschwindigkeit` für Wind 11 m/s bei Reisegeschwindigkeit 7 m/s: Parameter bauen, `simulate_range(**params)` rechnen, `plausibility(params, …)` muss einen Fehler liefern (3 Zeilen).

#### Aufgabe 4: Regressions-Suite

Starte Prüfschichten und Golden Set zusammen als Regressions-Suite:

```bash
pytest -q test_checks.py test_golden.py
```

Erwartete Ausgabe (Beispiel; Laufzeit variiert):

```text
.....                                                                    [100%]
5 passed in 5.75s
```

#### Aufgabe 5: Modelltausch

Tausche das Modell gegen das kleinere Cloud-Modell: Setze in `config.yaml` die Zeile `endpoint: cloud` auf `endpoint: cloud_small` (Ministral 8B über OpenRouter) und miss erneut (Laufzeit wie Aufgabe 1):

```bash
python eval_golden.py; echo Exit-Code $?
```

Beispielausgabe (aufgezeichnet; Wortlaut und Werte variieren je Modell und Lauf):

```text
Golden Set mit Endpunkt 'cloud_small':
  quelle_gefunden   1.00  (Schwelle 0.90)  OK
  antwort_korrekt   0.88  (Schwelle 0.80)  OK
  parameter_exakt   0.50  (Schwelle 0.80)  UNTER SCHWELLE
  schema_gueltig    0.50  (Schwelle 0.90)  UNTER SCHWELLE
Ergebnis: NICHT bestanden
Exit-Code 1
```

Vergleiche die vier Werte mit dem Vorher-Wert aus Aufgabe 1: Welche Kennzahl reagiert, und welche Fälle (E1–E6 oder D1–D8) gehören zu ihr? Setze `config.yaml` danach zurück auf `endpoint: cloud`.

### Checkpoint

- `pytest -q test_checks.py` meldet `4 passed`.
- `pytest -q test_checks.py test_golden.py` meldet `5 passed` mit `endpoint: cloud` (im aufgezeichneten Beispiel bzw. im Replay; live entscheidet das Modell: fällt eine Kennzahl unter die Schwelle, meldet `test_golden.py` `1 failed`, und die Werte aus Aufgabe 1 zeigen, welche).
- Für `cloud` und `cloud_small` liegen vier Kennzahlen vor; der Exit-Code zeigt, ob die Schwellen gehalten haben.
- `pytest -q` ohne Dateinamen startet die ganze Pyramide (23 Tests im Arbeitsordner).

### Abschlusskriterien

- `test_checks.py` enthält vier Tests für die Prüfschichten aus Lab 5.2.
- Vorher-nachher-Werte für `cloud` und `cloud_small` liegen vor; `config.yaml` steht wieder auf `cloud`.

### Erweiterung

Miss das lokale Modell: `endpoint: local` in `config.yaml` (Granite 4 Micro über Ollama), dann `python eval_golden.py; echo Exit-Code $?`. **Laufzeit:** Jetzt rechnet Ollama alle 14 Fälle auf dem eigenen Rechner. Ohne Grafikkarte dauert das mehrere Minuten (Referenzrechner Apple Silicon, parallel ausgelastet: 8 min 20 s; in einer VM mit 4 CPU-Kernen eher länger). Den Lauf starten und in der Wartezeit die Lösungen lesen; der Kurs wartet nicht darauf. Zwei echte Läufe zum Vergleich:

Beispiel A (Granite 4 Micro live gemessen, Referenzrechner Apple Silicon, 10.12.2026):

```text
Golden Set mit Endpunkt 'local':
  quelle_gefunden   1.00  (Schwelle 0.90)  OK
  antwort_korrekt   1.00  (Schwelle 0.80)  OK
  parameter_exakt   0.83  (Schwelle 0.80)  OK
  schema_gueltig    1.00  (Schwelle 0.90)  OK
Ergebnis: bestanden
Exit-Code 0
```

Beispiel B (aufgezeichnete Antworten, `LLM_MODE=replay python eval_golden.py`, wenige Sekunden):

```text
Golden Set mit Endpunkt 'local':
  quelle_gefunden   1.00  (Schwelle 0.90)  OK
  antwort_korrekt   0.88  (Schwelle 0.80)  OK
  parameter_exakt   0.50  (Schwelle 0.80)  UNTER SCHWELLE
  schema_gueltig    0.50  (Schwelle 0.90)  UNTER SCHWELLE
Ergebnis: NICHT bestanden
Exit-Code 1
```

Danach `config.yaml` zurück auf `endpoint: cloud`.

### Fallback

Ohne Cloud-Zugang oder ohne Ollama (D6 und die Embeddings brauchen live das lokale Ollama): zuerst `LLM_MODE=replay python ingest.py`, danach `LLM_MODE=replay python eval_golden.py` und `LLM_MODE=replay pytest -q` (Reihenfolge wie in der Vorbereitung). Replay ersetzt dann alle Modelle und die Embeddings. Für `cloud` erscheinen dieselben Werte wie in Aufgabe 1, für `cloud_small` die Werte aus Aufgabe 5, für `local` die Werte aus Beispiel B. Zurück zu live: `python ingest.py` ohne `LLM_MODE=replay`. Bei einem nicht lauffähigen Stand: `cp ../examples/m05-reliability/test_checks.py ../examples/m05-reliability/eval_golden.py .`

## Lösung

### Aufgabe 1: Vorher-Wert messen

<details>
<summary>Lösung Aufgabe 1</summary>

Ausgabe wie unter Aufgabe 1 gezeigt. `antwort_korrekt 0.88` heißt: 7 von 8 Doku-Antworten enthielten das erwartete Stichwort. Im Beispiel fehlt es bei D8 (Versicherungsprämie): Die Antwort zitiert einen Satz aus den Quellen statt „Steht nicht in der Doku". Die Schwelle 0,80 erlaubt genau eine Abweichung. Mit `LLM_MODE=replay` ergeben sich dieselben vier Werte.

</details>

### Aufgabe 2: Test für Wind über dem Limit

<details>
<summary>Lösung Aufgabe 2</summary>

```python
def test_wind_ueber_limit():
    assert limit_errors({**OK, "wind_ms": 14})
```

Eine nicht leere Liste gilt in Python als wahr; `assert` schlägt also nur fehl, wenn `limit_errors()` keinen Fehler meldet.

</details>

### Aufgabe 3: Test für zu starken Gegenwind

<details>
<summary>Lösung Aufgabe 3</summary>

```python
def test_gegenwind_zu_stark_fuer_reisegeschwindigkeit():
    params = {**OK, "wind_ms": 11, "cruise_speed_ms": 7}
    assert plausibility(params, simulate_range(**params))
```

Beide Werte liegen einzeln in den Grenzen (Wind ≤ 12, Reisegeschwindigkeit ≥ 6); der Test sichert, dass die Plausibilitätsregel aus Lab 5.2 den Zusammenhang prüft. Wer die Regel später versehentlich entfernt, bekommt hier sofort einen roten Test.

</details>

### Aufgabe 4: Regressions-Suite

<details>
<summary>Lösung Aufgabe 4</summary>

`5 passed`: vier Tests aus `test_checks.py` (Millisekunden) und der Golden-Set-Test (die Sekunden der Laufzeit stammen fast nur von ihm). `pytest -q` ohne Dateinamen startet zusätzlich die Unit-Tests aus Lab 2.3 und 3.2 (Beispielausgabe mit `LLM_MODE=replay`):

```text
.......................                                                  [100%]
23 passed in 11.40s
```

</details>

### Aufgabe 5: Modelltausch

<details>
<summary>Lösung Aufgabe 5</summary>

Die Doku-Fragen (`quelle_gefunden`, `antwort_korrekt`) bleiben über der Schwelle, weil Retrieval und Prompt gleich sind. Reagiert haben `parameter_exakt` und `schema_gueltig`, also die Extraktionsfälle E1–E6: Im aufgezeichneten Beispiel scheitern E4–E6 mit Kestrel-Kürzeln, die das Modell ohne Erklärung verstehen muss (`SM`, `RL` usw.). Exit-Code 1 heißt hier wirklich „Gate nicht bestanden": Die vier Kennzahlzeilen stehen da, zwei liegen unter der Schwelle. Ein echtes kleineres Modell kann anders abschneiden; entscheidend ist, dass ein Modelltausch ohne Messung nicht beurteilbar ist. Die Suite misst ihn mit demselben Befehl wie den Vorher-Wert.

</details>

### Erweiterung: Lokales Modell

<details>
<summary>Lösung Erweiterung</summary>

Live (Beispiel A) besteht Granite 4 Micro knapp: Es trifft 5 von 6 Extraktionen (0,83, gerade über der Schwelle) und beantwortet auch D8 richtig. Im Replay (Beispiel B) kennt das aufgezeichnete Profil die Kürzel nicht und fällt auf 0,50. Derselbe Tausch, zwei Ergebnisse: Genau deshalb wird gemessen statt geschätzt. Der Preis der lokalen Messung ist die Laufzeit auf CPU; im Betrieb läuft eine solche Suite deshalb auf einem Rechner mit Grafikkarte oder nachts. Danach `config.yaml` zurück auf `endpoint: cloud`.

</details>

## Spickzettel Modul 5

### Prüfschichten

| Schicht | prüft | Code im Projekt | Fehlertext beginnt mit |
| --- | --- | --- | --- |
| 1 Schema | Format, Pflichtfelder | `SCHEMA`, `extract_and_check()` in `checks.py` | `schema:` |
| 2 Grenzen | Wertebereiche, Einheiten, Tool-Limits | `MissionParams`, `limit_errors()` | `grenzen:` |
| 3 Plausibilität | Zusammenhänge, Referenzlauf | `plausibility()` | `plausibilitaet:` |
| 4 Semantik | Widerspruch Text/Zahl, Quellentreue | `judge()` mit `JUDGE`, `JUDGE_ANSWER` in `judge.py` | Urteil `{"urteil": "fehler", …}` |
| 5 Freigabe | sicherheitsrelevante Entscheidung | – | Mensch |

### Pydantic

| Syntax | Wirkung |
| --- | --- |
| `class MissionParams(BaseModel):` | Klasse, die ihre Felder beim Anlegen prüft |
| `wind_ms: float = Field(ge=0, le=12)` | Feld vom Typ Zahl, mindestens 0, höchstens 12 |
| `MissionParams(**params)` | Objekt aus einem Dict anlegen; wirft `ValidationError`, wenn ein Wert nicht passt |
| `except ValidationError as error: error.errors()` | Liste der Fehler mit Feld (`loc`), Wert (`input`) und Grund |
| `response_format=SCHEMA` (`json_schema`, `strict: True`) | Modell liefert genau die Felder des Schemas |
| `response_format={"type": "json_object"}` | Modell liefert gültiges JSON ohne festes Schema |

### Befehle

| Befehl | Wirkung |
| --- | --- |
| `python pipeline.py` | alle 11 Missionsanfragen durch die Toolchain, zählt Durchrutscher |
| `python pipeline.py N1 F1` | nur die genannten Anfragen |
| `python checks.py` | Prüfschichten an N1 und F1 |
| `python judge.py` | Matrix Code / lokaler Prüfer / Cloud-Prüfer und Quellentreue |
| `python judge.py --nur cloud` | dieselbe Matrix nur mit einem Prüfmodell (`--nur lokal` entsprechend) |
| `python eval_golden.py; echo Exit-Code $?` | Golden Set mit `config.yaml`, Exit-Code 0 = alle Schwellen erreicht |
| `pytest -q` | alle Tests im Arbeitsordner (ganze Pyramide) |
| `pytest -q test_checks.py` | nur die Prüfschichten (schnell, ohne LLM) |
| `LLM_MODE=replay <befehl>` | derselbe Befehl mit aufgezeichneten Antworten, ohne Netz und Key |

### Testpyramide

| Ebene | Datei | Art | wann starten |
| --- | --- | --- | --- |
| Golden Set (E2E) | `test_golden.py` | statistisch, Quote ≥ Schwelle | vor jeder Freigabe, nach Modell-, Prompt- oder Indexwechsel |
| Prüfschichten (Integration) | `test_checks.py` | deterministisch | bei jeder Änderung an `checks.py` oder `limits.yaml` |
| Berechnungscode (Unit) | `test_simulate.py`, `test_units.py`, `test_router.py` | deterministisch, exakt | bei jeder Änderung am Code |
