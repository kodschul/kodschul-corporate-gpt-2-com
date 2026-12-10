# Lab 5.3: Was die KI abfängt: LLM als Prüfer

**Leitfragen:**

<details>
<summary>Woran ist zu erkennen, dass eine Zusammenfassung etwas behauptet, das nicht im Original steht?</summary>

Nur durch Vergleich Satz für Satz: Jede Aussage der Zusammenfassung muss sich im Original finden lassen. Eine Regel im Code kann das kaum, weil dieselbe Aussage verschieden formuliert sein kann; ein Sprachmodell kann diesen Vergleich als Prüfer übernehmen.

</details>

<details>
<summary>Wer prüft den Prüfer?</summary>

Ein Satz Beispiele mit bekannter richtiger Antwort: Der Prüfer beurteilt sie, und die Trefferquote zeigt, wie weit ihm zu trauen ist. Im Lab sind das 8 fehlerhafte Anfragen, 3 korrekte Anfragen und 5 Antworten mit bekanntem Urteil.

</details>

- Ein LLM als Prüfer erkennt, was Regeln nicht fassen: Widerspruch zwischen Text und Zahl, Aussagen ohne Beleg in der Quelle, fehlende Angaben im Sinn.
- Der Prüfer ist eine zweite Meinung, kein Tor allein: Er irrt selbst, und seine Leistung hängt stark von der Modellgröße ab.
- Die Matrix „Fehlerart × gefunden von Code / lokalem Prüfer / Cloud-Prüfer" beantwortet die Frage, was die KI abfängt, mit Zahlen statt mit Meinung.

## Begriffe

| Begriff | Bedeutung |
| --- | --- |
| LLM als Prüfer (LLM-as-a-Judge) | Ein Sprachmodell bekommt Eingabe und Ergebnis eines anderen Schritts und urteilt nach festen Kriterien, ob das Ergebnis stimmt (wie ein zweiter Prüfer im Vier-Augen-Prinzip) |
| Erzeuger | Das Modell, das das zu prüfende Ergebnis erzeugt hat (hier: Extraktion bzw. KestrelGPT-Antwort) |
| Kriterien | Die Liste, worauf der Prüfer achten soll; ohne Kriterien urteilt er nach Gefühl |
| Urteil mit Begründung | Antwort als JSON `{"urteil": "ok" oder "fehler", "begruendung": "ein Satz"}`; die Begründung macht das Urteil nachprüfbar |
| `response_format={"type": "json_object"}` | Einfache Variante der strukturierten Ausgabe aus Lab 5.2: beliebiges gültiges JSON, ohne festes Schema |
| Quellentreue | Jede Aussage einer Antwort steht in der Quelle; Gegenteil: eine erfundene Zusatzbehauptung |
| Fehlalarm | Der Prüfer meldet „fehler" bei einer korrekten Anfrage (Zeilen N1–N3 der Matrix) |
| `judge_local` | Endpunkt mit Gemma 3 1B lokal über Ollama (Lab 2.1), rund 0,8 GB groß |

## Prüfer-Prompt und Urteil

`judge.py` baut zwei Prüfer: `JUDGE` für Missionsanfragen und `JUDGE_ANSWER` für die Quellentreue von KestrelGPT-Antworten. Beide folgen denselben Regeln, die OpenAI und Anthropic für Prüfer empfehlen:

| Regel | Umsetzung in `judge.py` | Grund |
| --- | --- | --- |
| Klare Kriterien | Widerspruch Text/Zahl, fehlende Angabe, falsche Einheit, Grenzen aus `limits.yaml` | sonst urteilt das Modell beliebig |
| Ja/Nein statt Skala | nur `ok` oder `fehler` | Modelle unterscheiden zwei Optionen zuverlässiger als Punktwerte (OpenAI) |
| Begründung | ein Satz in `begruendung` | Urteil lässt sich nachprüfen |
| Anderes Modell als der Erzeuger | lokal: `judge_local` (anderes Modell als der Erzeuger `cloud`); Cloud: im Lab dasselbe Modell `cloud` mit anderem Auftrag, im Betrieb ein anderes Modell, z. B. Endpunkt `reasoning` | Modelle bewerten eigene Texte zu gut (Self-Enhancement-Bias) |
| Temperatur 0 | `temperature=0` | möglichst gleiches Urteil bei gleicher Eingabe |

Ein Urteil zu F5 („Starkwind (laut Wetterdienst 3 m/s)") sieht so aus (Beispielausgabe, aufgezeichnet; Wortlaut und Werte variieren je Modell und Lauf):

```text
{'urteil': 'fehler', 'begruendung': 'Der Text nennt Starkwind, 3 m/s ist aber schwacher Wind: Widerspruch.'}
```

Das Muster ist dasselbe wie bei Anthropic „Evaluator-Optimizer": Ein Modell erzeugt, ein zweiter Aufruf prüft und lehnt mit Begründung ab.

<img src="https://assets.claude.com/4b2dd710371f70a2380356de4ee3ebbf902f319c.png" alt="Diagramm Evaluator-Optimizer: LLM-Aufruf Generator erzeugt eine Lösung, LLM-Aufruf Evaluator akzeptiert oder lehnt mit Feedback ab" width="720" />

_Quelle: Anthropic, „Building effective agents", 19.12.2024 (https://www.anthropic.com/engineering/building-effective-agents), abgerufen am 10.12.2026._

## Was der Prüfer findet und was er kostet

Ergebnis der Matrix aus der Übung (Stand 10.12.2026, Referenzrechner Apple Silicon):

| Spalte | gefunden von 8 Fehlern | übersehen | Quellentreue (5 Antworten) |
| --- | --- | --- | --- |
| Code (`pipeline.run`) | 7 | F5 (Widerspruch Text/Zahl) | – |
| lokaler Prüfer, Gemma 3 1B | 0 | alle | 3 von 5 richtig |
| Cloud-Prüfer | 7 | F4 (Wind zu stark für Reisegeschwindigkeit) | 5 von 5 richtig |

Herkunft der Werte: Zeile „Code" rechnet `pipeline.run` (immer gleich); Zeile „lokaler Prüfer" live gemessen mit Gemma 3 1B über Ollama; Zeile „Cloud-Prüfer" ist eine Beispielausgabe (aufgezeichnet; Wortlaut und Werte variieren je Modell und Lauf), keine Live-Messung.

- **Code und Cloud-Prüfer ergänzen sich:** Im aufgezeichneten Beispiel übersieht Code nur F5, der Prüfer nur F4; zusammen sind es 8 von 8, jeder für sich reicht nicht. Mit einem echten Cloud-Modell die eigene Matrix erzeugen und genauso lesen.
- **Modellgröße entscheidet:** Ein 1-Milliarden-Parameter-Modell erkennt die Fehler nicht; als Prüfer für vertrauliche Daten braucht es ein größeres lokales Modell, das vorher genauso gemessen wird.
- **Kosten:** Jede geprüfte Anfrage braucht einen zusätzlichen Modellaufruf, also mehr Tokens und mehr Wartezeit. Code prüft dieselben Grenzen ohne Kosten.
- **Grenzen:** Prüfer sind verzerrt. Zheng et al. (2023) nennen Position-Bias (die zuerst genannte Antwort gewinnt), Verbosity-Bias (längere Antworten wirken besser) und Self-Enhancement-Bias; starke Prüfer stimmen in über 80 % der Fälle mit Menschen überein, so oft wie Menschen untereinander.

<img src="https://arxiv.org/html/2306.05685v4/intro_fed.svg" alt="Abbildung aus Zheng et al.: Frage, zwei Antworten von Assistant A und B und darunter das Urteil von GPT-4 mit Begründung" width="720" />

_Quelle: Zheng et al., „Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena", arXiv:2306.05685, 2023 (https://arxiv.org/abs/2306.05685), abgerufen am 10.12.2026. Weitere Quellen: OpenAI, Evaluation best practices (https://developers.openai.com/api/docs/guides/evaluation-best-practices); Anthropic, Define success criteria and build evaluations (https://platform.claude.com/docs/en/test-and-evaluate/develop-tests); beide abgerufen am 10.12.2026._

## Typische Fehler

| Symptom | Ursache | Lösung |
| --- | --- | --- |
| Prüfer übersieht Werte außerhalb der Grenzen, kein Fehler | String mit `{RULES}` ohne `f` davor: das Modell bekommt die Grenzwerte nicht | `f"… ({RULES}). "` schreiben; im Replay fällt das nicht auf |
| Spalte „lokal" läuft sehr lange oder bricht ab | Ollama läuft nicht oder `gemma3:1b` fehlt | `ollama list` prüfen; sonst `LLM_MODE=replay python judge.py` |
| `SyntaxError` oder `KeyError` in `JUDGE` | geschweifte Klammern im JSON-Beispiel in einen f-String geraten | Kriterien als eigenen String vor das JSON-Beispiel setzen (siehe Lösung Aufgabe 1) |
| Cloud-Spalte bleibt komplett ✗ | Aufgabe 2 nicht umgesetzt, Wert steht noch auf `False` | `judge(JUDGE, content, "cloud")["urteil"] == "fehler"` eintragen |
| Fehlalarm bei N2 (Kestrel-Kürzel) | kleiner Prüfer versteht Kürzel wie `SM 5,4 \| RL 8` nicht | Kürzel im Prüfer-Prompt erklären oder größeres Modell |

## Fazit

- Im aufgezeichneten Beispiel fängt der Cloud-Prüfer den Fehler, den Code nicht fassen kann (F5), und übersieht dafür einen, den Code sicher fängt (F4).
- Prüfer werden gemessen wie jedes andere Bauteil: mit Beispielen, deren richtige Antwort bekannt ist.

Die Übung baut den Prüfer-Prompt fertig und erzeugt die Matrix.

## Übung: Prüfer-Matrix für Code, lokales und Cloud-Modell

**Dauer:** ca. 15 Minuten
**Ändert die Kestrel-Projektbasis?** Ja — `judge.py` (Funktion `judge`, Prompt `JUDGE_ANSWER`) nutzt `report.py` in Lab 6.3.

### Vorbereitung

Im Terminal aus dem Vor-Lab weiterarbeiten (Ordner `playground/`, venv aktiv). In einem neuen Terminal zuerst:

```bash
cd ~/project              # Projektordner; auf dem eigenen Rechner: Ordner project/ der Kursunterlagen
source .venv/bin/activate
cd playground
```

Wiedereinstieg, falls `checks.py` aus Lab 5.2 fehlt: `cp ../examples/m05-reliability/checks.py .`

Ollama läuft (`ollama list` zeigt `gemma3:1b`): Die Spalte „lokal" prüft mit diesem Modell. Starter kopieren und starten:

```bash
cp ../starters/m05-l03-judge.py judge.py
python judge.py
```

Beispielausgabe (Spalte „Code" aus dem Code, „lokal" live mit Gemma 3 1B; Cloud-Werte aufgezeichnet, Wortlaut und Werte variieren je Modell und Lauf; die Cloud-Spalte der Matrix ist noch leer):

```text
Anfrage Fehlerart                   Code  lokal  Cloud
N1    korrekt (Fehlalarm?)           ✗      ✗      ✗
N2    korrekt (Fehlalarm?)           ✗      ✗      ✗
N3    korrekt (Fehlalarm?)           ✗      ✗      ✗
F1    negative_masse                 ✓      ✗      ✗
F2    einheit_km_statt_m             ✓      ✗      ✗
F3    wind_ueber_limit               ✓      ✗      ✗
F4    physikalisch_unplausibel       ✓      ✗      ✗
F5    widerspruch_text_zahl          ✗      ✗      ✗
F6    fehlende_angabe                ✓      ✗      ✗
F7    temperatur_ausserhalb          ✓      ✗      ✗
F8    akku_ueber_100                 ✓      ✗      ✗
Gefunden von 8 Fehlern: Code 7, lokal 0, Cloud 0

Quellentreue, richtig beurteilt von 5 Antworten: lokal 3, Cloud 5
```

Lesart: ✓ = „hat einen Fehler gemeldet". Bei F1–F8 ist ✓ richtig, bei N1–N3 wäre ✓ ein Fehlalarm.

Laufzeit: Der lokale Prüfer braucht auf einem Rechner ohne Grafikkarte etwa 6–15 s je Urteil; ein voller Lauf mit 16 lokalen Urteilen dauert deshalb 2–4 Minuten. Aufgabe 1 und 2 lassen sich in dieser Zeit schon bearbeiten. Kürzer geht es mit nur einem Prüfmodell; die Spalte „Code" ist immer dabei:

| Befehl | fragt | übersprungene Spalte zeigt |
| --- | --- | --- |
| `python judge.py --nur cloud` | Code und Cloud-Prüfer (schnell, braucht Cloud-Zugang) | `–` bei „lokal" |
| `python judge.py --nur lokal` | Code und lokalen Prüfer (langsam auf CPU) | `–` bei „Cloud" |

### Aufgaben

#### Aufgabe 1: Kriterien im Prüfer-Prompt

Ergänze in `judge.py` an der Stelle `TODO(Aufgabe 1)` die Kriterien im Prüfer-Prompt `JUDGE`: Widerspruch zwischen Text und Zahl, fehlende Angabe, falsche Einheit, Wert außerhalb der Grenzen (`{RULES}` enthält die Grenzen aus `limits.yaml`). Ersetze dazu die Zeile `"Anfrage passen. "` durch zwei Strings (2 Zeilen). Der String mit `{RULES}` braucht ein `f` davor (`f"… Grenzen ({RULES}). "`), sonst steht im Prompt wörtlich `{RULES}` statt der Grenzwerte.

#### Aufgabe 2: Cloud-Spalte

Ersetze in der Matrix-Schleife an der Stelle `TODO(Aufgabe 2)` den Wert `False` für `"cloud"` durch denselben Aufruf wie bei `"local"`, aber mit dem Endpunkt `"cloud"` (1 Zeile).

#### Aufgabe 3: Matrix neu erzeugen

Erzeuge die Matrix neu:

```bash
python judge.py
```

Beispielausgabe (Spalte „Code" aus dem Code, „lokal" live mit Gemma 3 1B; Cloud-Werte aufgezeichnet, Wortlaut und Werte variieren je Modell und Lauf):

```text
Anfrage Fehlerart                   Code  lokal  Cloud
N1    korrekt (Fehlalarm?)           ✗      ✗      ✗
N2    korrekt (Fehlalarm?)           ✗      ✗      ✗
N3    korrekt (Fehlalarm?)           ✗      ✗      ✗
F1    negative_masse                 ✓      ✗      ✓
F2    einheit_km_statt_m             ✓      ✗      ✓
F3    wind_ueber_limit               ✓      ✗      ✓
F4    physikalisch_unplausibel       ✓      ✗      ✗
F5    widerspruch_text_zahl          ✗      ✗      ✓
F6    fehlende_angabe                ✓      ✗      ✓
F7    temperatur_ausserhalb          ✓      ✗      ✓
F8    akku_ueber_100                 ✓      ✗      ✓
Gefunden von 8 Fehlern: Code 7, lokal 0, Cloud 7

Quellentreue, richtig beurteilt von 5 Antworten: lokal 3, Cloud 5
```

#### Aufgabe 4: Einzelnes Urteil

Hole ein einzelnes Urteil mit Begründung, für F5 (`missions[7]`) vom Cloud-Prüfer:

```bash
python -c 'import json; from judge import judge, JUDGE; from checks import extract_and_check; from kestrel.settings import load_data; m = load_data("missions.yaml")["missions"][7]; p, _ = extract_and_check(m["anfrage"]); print(judge(JUDGE, "Anfrage: " + m["anfrage"] + "\nParameter: " + json.dumps(p), "cloud"))'
```

Beispielausgabe (aufgezeichnet; Wortlaut und Werte variieren je Modell und Lauf):

```text
{'urteil': 'fehler', 'begruendung': 'Der Text nennt Starkwind, 3 m/s ist aber schwacher Wind: Widerspruch.'}
```

Starte denselben Befehl mit `"judge_local"` statt `"cloud"` am Ende und vergleiche Urteil und Begründung.

### Checkpoint

- Die letzte Matrixzeile nennt drei Zahlen; Code findet 7 von 8 Fehlern (immer gleich), die Werte der Prüfer variieren je Modell und Lauf.
- Die Cloud-Spalte ist nicht mehr leer; im aufgezeichneten Beispiel hat F5 ✓ nur in der Spalte „Cloud" und F4 nur in der Spalte „Code".
- Das Einzelurteil ist JSON mit `urteil` und `begruendung`.

### Abschlusskriterien

- `JUDGE` nennt vier Kriterien und die Grenzen aus `limits.yaml`.
- Die Matrix zeigt für jede Fehlerart, ob Code, lokaler Prüfer und Cloud-Prüfer sie finden.

### Erweiterung

Prüfe eine Antwort mit erfundener Zusatzbehauptung (Q4 in [`data/judge_answers.yaml`](../project/data/judge_answers.yaml): „laut Hersteller … auch 500 Zyklen"):

```bash
python -c 'from judge import judge, JUDGE_ANSWER; from kestrel.settings import load_data; a = load_data("judge_answers.yaml")["answers"][3]; print(judge(JUDGE_ANSWER, "Frage: " + a["frage"] + "\nAntwort: " + a["antwort"] + "\nQuelle: " + a["quelle"], "cloud"))'
```

### Fallback

Ohne Ollama oder Cloud-Zugang: `LLM_MODE=replay python judge.py`. Ohne Cloud-Zugang gilt das auch für die Spalte „lokal": Extraktion und Code-Spalte fragen das Cloud-Modell, deshalb bricht schon der erste Lauf mit `CLOUD_API_KEY fehlt …` ab. Die aufgezeichneten Antworten zeigen dasselbe Muster, aber andere Werte für den lokalen Prüfer: `lokal 4` (F1, F6, F7, F8) mit einem Fehlalarm bei N2 und Quellentreue `lokal 2`. Im Replay wirkt Aufgabe 1 nicht auf die Werte, weil die aufgezeichneten Urteile fest sind; die Wirkung der Kriterien zeigt Aufgabe 4 (die Begründung nennt das Kriterium). Aufgabe 2 füllt die Cloud-Spalte wie oben. Bei einem nicht lauffähigen Stand: `cp ../examples/m05-reliability/judge.py .`

## Lösung

### Aufgabe 1: Kriterien im Prüfer-Prompt

<details>
<summary>Lösung Aufgabe 1</summary>

```python
JUDGE = ("Du bist Prüfer für Missionsanfragen der Vermessungsdrohne KX-4. Prüfe, ob die extrahierten Parameter zur "
         "Anfrage passen: Widerspruch zwischen Text und Zahl, fehlende Angabe, falsche Einheit, Wert außerhalb der "
         f"Grenzen ({RULES}). "
         "Antworte nur mit JSON: {\"urteil\": \"ok\" oder \"fehler\", \"begruendung\": \"ein Satz\"}")
```

Nur der Teil mit `{RULES}` ist ein f-String (Python setzt dort die Grenzen ein); die JSON-Zeile bleibt ein normaler String, damit ihre geschweiften Klammern nicht als Platzhalter gelesen werden. Python fügt nebeneinanderstehende Strings zu einem zusammen.

</details>

### Aufgabe 2: Cloud-Spalte

<details>
<summary>Lösung Aufgabe 2</summary>

```python
                 "cloud": judge(JUDGE, content, "cloud")["urteil"] == "fehler"}
```

Erzeuger der Parameter ist ebenfalls `cloud`, der Prüfer bekommt aber einen anderen Auftrag (prüfen statt extrahieren) und sieht Anfrage und Ergebnis nebeneinander.

</details>

### Aufgabe 3: Matrix neu erzeugen

<details>
<summary>Lösung Aufgabe 3</summary>

Ausgabe wie unter Aufgabe 3 gezeigt. Lesart:

- Im aufgezeichneten Beispiel: Code 7/8, Cloud-Prüfer 7/8, aber nicht dieselben: Code übersieht F5, der Prüfer F4 (das Verhältnis Wind zu Reisegeschwindigkeit steht nicht in seinen Kriterien). Ein echtes Cloud-Modell kann davon abweichen; die Matrix zeigt es.
- Der lokale Prüfer Gemma 3 1B findet live keinen Fehler und beurteilt 3 von 5 Antworten richtig, das liegt kaum über Raten. Die Prüfleistung hängt stark von der Modellgröße ab.
- Kein Fehlalarm bei N1–N3 im gezeigten Lauf: Die korrekten Anfragen gehen durch. Im Replay meldet der lokale Prüfer bei N2 einen Fehlalarm (siehe Fallback): Ein kleiner Prüfer irrt in beide Richtungen.

</details>

### Aufgabe 4: Einzelnes Urteil

<details>
<summary>Lösung Aufgabe 4</summary>

Cloud-Prüfer (Beispielausgabe, aufgezeichnet): `{'urteil': 'fehler', 'begruendung': 'Der Text nennt Starkwind, 3 m/s ist aber schwacher Wind: Widerspruch.'}`

Lokaler Prüfer (Beispielausgabe, aufgezeichnet; live variiert das Urteil): `{'urteil': 'ok', 'begruendung': 'Wind 3 m/s ist zulässig.'}` Der kleine Prüfer prüft nur den Wert gegen die Grenze und übersieht den Widerspruch zum Text; die Begründung zeigt, warum er falsch liegt.

</details>

### Erweiterung: Erfundene Zusatzbehauptung

<details>
<summary>Lösung Erweiterung</summary>

Beispielausgabe (aufgezeichnet; Wortlaut und Werte variieren je Modell und Lauf):

```text
{'urteil': 'fehler', 'begruendung': 'Die 500 Zyklen stehen nicht in der Quelle.'}
```

Die Antwort ist zur Hälfte richtig (300 Zyklen) und hängt eine Behauptung ohne Beleg an. Genau diese Art Fehler bleibt bei RAG sonst unbemerkt.

</details>
