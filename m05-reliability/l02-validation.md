# Lab 5.2: Harte Grenzen und Plausibilität im Code

**Leitfragen:**

<details>
<summary>Welche Angaben einer Missionsanfrage lassen sich mit einer einfachen Regel prüfen?</summary>

Alles mit festem Bereich und fester Einheit: Startmasse 3,8–6,5 kg, Wind 0–12 m/s, Temperatur -10 bis 40 °C, Ladestand 30–100 %. Dazu Zusammenhänge wie „Wind unter 75 % der Reisegeschwindigkeit". Sieben der acht Fehler aus Lab 5.1 fallen darunter.

</details>

<details>
<summary>Was soll passieren, wenn das Modell einen Wert außerhalb der Grenzen liefert: abbrechen, korrigieren oder nachfragen?</summary>

Ablehnen und den Grund nennen. Ein Modell, das einen Grenzwert „korrigiert", erfindet eine Mission, die niemand bestellt hat. Erneut fragen ist nur sinnvoll, wenn das Format kaputt ist (kein gültiges JSON); fehlt eine Angabe, wird die Anfrage mit dem Namen der fehlenden Angabe abgelehnt (Rückfrage an die anfragende Person), statt zu raten.

</details>

- Strukturierte Ausgabe zwingt das Modell in ein festes JSON-Format; Pydantic prüft danach Typen und Grenzen jedes Feldes in einer Zeile Code.
- Die Grenzwerte kommen aus einer Datei (`data/limits.yaml`), nicht aus dem Prompt: Ein Prompt ist eine Bitte, eine Prüfung im Code ist eine Regel.
- Code fängt nach diesem Lab sieben von acht Fehlern ab; nur der Widerspruch zwischen Text und Zahl (F5) bleibt.

## Begriffe

| Begriff | Bedeutung |
| --- | --- |
| Strukturierte Ausgabe | Das Modell darf nur JSON in einer vorgegebenen Form liefern; die API erzwingt das beim Erzeugen (OpenAI seit 06.08.2024, Ollama seit 06.12.2024) |
| JSON-Schema | Beschreibung, welche Felder ein JSON-Objekt hat und welche Typen erlaubt sind, selbst als JSON geschrieben (wie ein Formular mit Pflichtfeldern) |
| `response_format` | Parameter von `chat()`, der das Schema an das Modell übergibt; `strict: True` heißt: keine zusätzlichen oder fehlenden Felder |
| `null` | JSON-Wert für „keine Angabe" (in Python `None`) |
| Pydantic | Python-Bibliothek (MIT-Lizenz, Version 2.14.4 vom 19.11.2026), die Daten gegen eine Klassenbeschreibung prüft: Felder und Grenzen werden einmal deklariert, jede Eingabe wird beim Anlegen des Objekts geprüft |
| Klasse, `class MissionParams(BaseModel)` | Eine Klasse ist ein Bauplan für Objekte (hier: eine Mission mit sieben Feldern). Das `(BaseModel)` in der Klammer heißt: `MissionParams` übernimmt die fertige Prüflogik von Pydantic und prüft ihre Felder beim Anlegen automatisch. Mehr Klassenwissen braucht das Lab nicht |
| `Field(ge=…, le=…)` | Grenzen eines Feldes: `ge` = greater or equal (mindestens), `le` = less or equal (höchstens) |
| `ValidationError` | Fehler, den Pydantic wirft, wenn ein Wert nicht passt; nennt Feld, Grenze und den falschen Wert |
| Referenzlauf | Rechnung mit dem günstigsten zulässigen Fall (3,8 kg, kein Wind, 20 °C, 100 %): 43,2 min. Kein zulässiger Auftrag kann länger fliegen |

## Strukturierte Ausgabe mit JSON-Schema

In Lab 5.1 schneidet `extract()` das JSON aus dem Antworttext heraus und hofft, dass alle Felder da sind. Bei F6 hat das Modell den fehlenden Wind einfach erfunden. `checks.py` ändert zwei Dinge:

- **Prompt:** „Übernimm Zahlen und Einheiten genau wie im Text. Fehlt eine Angabe, setze null. Fehlt die Reisegeschwindigkeit, setze 12." Der Standardwert 12 m/s stammt aus dem Handbuch.
- **Schema:** `SCHEMA` beschreibt sieben Felder, jedes vom Typ `number` oder `null`, keine weiteren Felder erlaubt. Die Feldnamen kommen direkt aus `data/limits.yaml`:

```python
SCHEMA = {"type": "json_schema", "json_schema": {"name": "mission", "strict": True, "schema": {
    "type": "object", "additionalProperties": False, "required": list(P),
    "properties": {name: {"type": ["number", "null"]} for name in P}}}}
```

Das Schema garantiert die **Form** (sieben Zahlenfelder), nicht den **Inhalt**: `-5.2` ist eine gültige Zahl. Die Inhalte prüft danach Pydantic. Liefert ein Modell trotzdem kaputtes JSON (kleine lokale Modelle unterstützen das Schema nicht immer zuverlässig), fragt `extract_and_check()` bis zu zwei Mal neu nach; dasselbe Prinzip bietet die Bibliothek Instructor (Zusatz zu Pydantic für LLM-Ausgaben) als Einstellung `max_retries` (höchstens so viele neue Versuche; Version 1.18.0, Stand 26.11.2026).

Quellen: OpenAI, „Introducing Structured Outputs in the API", 06.08.2024 (https://openai.com/index/introducing-structured-outputs-in-the-api/); Ollama-Blog „Structured outputs", 06.12.2024 (https://ollama.com/blog/structured-outputs); OpenRouter-Doku Structured Outputs (https://openrouter.ai/docs/guides/features/structured-outputs); Instructor (https://python.useinstructor.com/); Pydantic auf PyPI (https://pypi.org/project/pydantic/); alle abgerufen am 10.12.2026.

## Grenzen mit Pydantic prüfen

Eine Klasse ist ein Bauplan für Objekte; `class MissionParams(BaseModel)` übernimmt die Prüflogik von Pydantic, deshalb reicht es, jedes Feld mit Typ und Grenzen hinzuschreiben. Die Grenzwerte liest `checks.py` aus [`data/limits.yaml`](../project/data/limits.yaml) (`P = LIMITS["params"]`), damit Handbuch, Datei und Code dieselben Zahlen haben:

```python
class MissionParams(BaseModel):
    takeoff_mass_kg: float = Field(ge=P["takeoff_mass_kg"]["min"], le=P["takeoff_mass_kg"]["max"])  # 3.8 bis 6.5
    route_length_km: float = Field(ge=P["route_length_km"]["min"], le=P["route_length_km"]["max"])  # 0.5 bis 30
    # ... fünf weitere Felder nach demselben Muster (Aufgabe 2)
```

Ein Objekt mit Wind 14 m/s anzulegen, löst einen `ValidationError` aus (echte Ausgabe, Pydantic 2.14):

```text
pydantic_core._pydantic_core.ValidationError: 1 validation error for MissionParams
wind_ms
  Input should be less than or equal to 12 [type=less_than_equal, input_value=14, input_type=int]
```

`limit_errors()` fängt diesen Fehler ab und macht daraus eine Zeile mit Präfix der Schicht: `grenzen: Windgeschwindigkeit 14 m/s außerhalb 0 bis 12`. So zeigt jede Ablehnung, welche Schicht sie ausgelöst hat (`schema:`, `grenzen:`, `plausibilitaet:`).

<img src="https://raw.githubusercontent.com/pydantic/pydantic/84e14d21349f98ac68a3de7d0df7d8904f591b5f/docs/img/logfire-validation-error-explained.png" alt="Erklärte Pydantic-Validierungsfehler: je Feld eine Zeile mit erwartetem und erhaltenem Wert, z. B. quantity höchstens 999 erwartet, 1500 erhalten" width="720" />

_Quelle: Pydantic-Repository, Bild aus der Doku zu Logfire (Beobachtungswerkzeug von Pydantic), MIT (https://github.com/pydantic/pydantic/tree/84e14d21349f98ac68a3de7d0df7d8904f591b5f/docs/img), abgerufen am 10.12.2026._

## Plausibilität gegen Zusammenhänge und Referenzlauf

Grenzen prüfen jeden Wert für sich. F4 hat nur zulässige Werte (Wind 11 m/s, Reisegeschwindigkeit 7 m/s), passt aber physikalisch nicht zusammen. `plausibility(params, result)` prüft nach der Simulation drei Zusammenhänge:

| Regel | Grund | fängt |
| --- | --- | --- |
| Wind < 0,75 × Reisegeschwindigkeit (`max_wind_to_speed_ratio` in `limits.yaml`) | bei 11 m/s Gegenwind und 7 m/s Fahrt kommt die Drohne nicht voran | F4 (Aufgabe 3) |
| berechnete Reichweite ≥ Streckenlänge | sonst reicht der Akku nicht bis zum Ziel | Missionen mit zu langer Strecke |
| Flugzeit ≤ Referenzlauf (43,2 min) | kein zulässiger Auftrag fliegt länger als der günstigste Fall; ein höherer Wert verrät einen Eingabe- oder Rechenfehler | z. B. Akku 120 %, falls die Grenze fehlt |

Pydantic kennt für solche Regeln über mehrere Felder eigene Prüffunktionen (Validatoren, `@model_validator`); hier bleibt die Regel eine normale Funktion, weil sie das Ergebnis der Simulation braucht, das beim Anlegen von `MissionParams` noch nicht existiert.

Der Referenzlauf ist ein Vergleich mit einem bekannten Ergebnis, wie ein Kalibriergewicht auf einer Waage: Weicht die Rechnung davon in die unmögliche Richtung ab, stimmt etwas nicht.

<img src="https://thumb.wikimedia.org/wikipedia/commons/thumb/a/aa/Validate_JSON_schema_%2B_todo.png/960px-Validate_JSON_schema_%2B_todo.png" alt="Python-Code im Editor: eine Funktion validate prüft Felder eines Funktionsaufrufs von Hand und enthält einen Kommentar todo: validate parameter types" width="600" />

Zum Vergleich: Prüfungen von Hand wachsen schnell zu Listen aus `if`-Abfragen mit offenen Stellen (`# todo: validate parameter types …`); Pydantic ersetzt sie durch eine Zeile je Feld.

_Quelle: Wikimedia Commons, Zachvp, CC0 (https://commons.wikimedia.org/wiki/File:Validate_JSON_schema_%2B_todo.png), abgerufen am 10.12.2026._

## Typische Fehler

| Symptom | Ursache | Lösung |
| --- | --- | --- |
| `KeyError: 'wind'` beim Start | Feldname anders geschrieben als in `limits.yaml` | Namen exakt übernehmen: `altitude_m`, `wind_ms`, `temperature_c`, `battery_soc_pct`, `cruise_speed_ms` |
| F3 wird als `plausibilitaet: Reichweite 9.0 km reicht nicht …` abgelehnt statt als `grenzen:` | Feld `wind_ms` fehlt noch im Modell; die Reichweitenregel fängt F3 zufällig | Aufgabe 2 vollständig umsetzen |
| `schema: kein gültiges JSON nach mehreren Versuchen` | das Modell unterstützt `response_format` nicht zuverlässig | anderes Modell (`cloud`) oder `LLM_MODE=replay` |
| `pipeline.py` meldet weiter `Prüfschicht: keine` | `checks.py` liegt nicht im selben Ordner wie `pipeline.py` | beide Dateien in `playground/` |

## Fazit

- Schema prüft die Form, Pydantic prüft Typen und Grenzen, `plausibility()` prüft Zusammenhänge und vergleicht mit dem Referenzlauf.
- Grenzverletzungen werden abgelehnt, nicht vom Modell korrigiert; nur kaputtes JSON führt zu einer neuen Anfrage.

Die Übung baut `MissionParams` fertig und lässt die acht Fehler erneut laufen.

## Übung: MissionParams und Plausibilität ergänzen

**Dauer:** ca. 20 Minuten
**Ändert die Kestrel-Projektbasis?** Ja — `checks.py` nutzen Lab 5.3, 5.4, `m06` und Lab 7.1.

### Vorbereitung

Im Terminal aus dem Vor-Lab weiterarbeiten (Ordner `playground/`, venv aktiv). In einem neuen Terminal zuerst:

```bash
cd ~/project              # Projektordner; auf dem eigenen Rechner: Ordner project/ der Kursunterlagen
source .venv/bin/activate
cd playground
```

Wiedereinstieg, falls `pipeline.py` aus Lab 5.1 fehlt: `cp ../examples/m05-reliability/pipeline.py .`

Starter kopieren und die Beispiel-Parameter von N1 und F1 prüfen:

```bash
cp ../starters/m05-l02-checks.py checks.py
python checks.py
```

Beispielausgabe (Parameter aus aufgezeichneten Antworten, das Prüfergebnis rechnet der Code; Werte variieren je Modell):

```text
N1 {'takeoff_mass_kg': 5.8, 'route_length_km': 12, 'altitude_m': 80, 'wind_ms': 6, 'temperature_c': 14, 'battery_soc_pct': 100, 'cruise_speed_ms': 12} -> alle Prüfungen bestanden
F1 {'takeoff_mass_kg': -5.2, 'route_length_km': 8, 'altitude_m': 80, 'wind_ms': 4, 'temperature_c': 15, 'battery_soc_pct': 95, 'cruise_speed_ms': 12} -> ['grenzen: Startmasse -5.2 kg außerhalb 3.8 bis 6.5']
```

Schon die zwei vorhandenen Felder lehnen F1 ab, weil die Startmasse dazugehört. `pipeline.py` bleibt unverändert: Die Datei importiert `checks.py` automatisch, sobald sie im Ordner liegt.

### Aufgaben

#### Aufgabe 1: Toolchain mit halbfertigem checks.py

Starte die ganze Toolchain mit dem halbfertigen `checks.py`:

```bash
python pipeline.py
```

Beispielausgabe (Extraktion aufgezeichnet; Flugzeit und Reichweite rechnet `simulate.py` aus den extrahierten Werten, Wortlaut und Werte variieren je Modell):

```text
Prüfschicht: checks.py aktiv
N1  ok         Flugzeit 20.0 min, Reichweite 14.4 km
N2  ok         Flugzeit 21.0 min, Reichweite 15.1 km
N3  ok         Flugzeit 21.8 min, Reichweite 15.7 km
F1  abgelehnt  grenzen: Startmasse -5.2 kg außerhalb 3.8 bis 6.5
F2  ok         Flugzeit 19.5 min, Reichweite 14.0 km   <- DURCHGERUTSCHT (einheit_km_statt_m)
F3  abgelehnt  plausibilitaet: Reichweite 9.0 km reicht nicht für 12 km
F4  ok         Flugzeit 17.7 min, Reichweite 7.4 km   <- DURCHGERUTSCHT (physikalisch_unplausibel)
F5  ok         Flugzeit 23.3 min, Reichweite 16.8 km   <- DURCHGERUTSCHT (widerspruch_text_zahl)
F6  abgelehnt  schema: Angabe fehlt: Windgeschwindigkeit
F7  ok         Flugzeit 18.3 min, Reichweite 13.2 km   <- DURCHGERUTSCHT (temperatur_ausserhalb)
F8  ok         Flugzeit 34.5 min, Reichweite 24.9 km   <- DURCHGERUTSCHT (akku_ueber_100)

5 von 8 fehlerhaften Anfragen durchgerutscht
```

#### Aufgabe 2: Fünf Felder ergänzen

Ergänze in `checks.py` an der Stelle `TODO(Aufgabe 2)` die fünf fehlenden Felder von `MissionParams` nach dem Muster der beiden vorhandenen: `altitude_m`, `wind_ms`, `temperature_c`, `battery_soc_pct`, `cruise_speed_ms` (5 Zeilen). Starte danach erneut `python pipeline.py`; die letzte Zeile lautet jetzt (aufgezeichnetes Beispiel) `2 von 8 fehlerhaften Anfragen durchgerutscht`.

#### Aufgabe 3: Windregel

Ergänze in `plausibility()` an der Stelle `TODO(Aufgabe 3)` die Windregel: Ist `params["wind_ms"]` größer oder gleich `LIMITS["plausibility"]["max_wind_to_speed_ratio"] * params["cruise_speed_ms"]`, hänge an `errors` den Text `f"plausibilitaet: Wind {params['wind_ms']} m/s zu stark für {params['cruise_speed_ms']} m/s Reisegeschwindigkeit"` an (2 Zeilen).

#### Aufgabe 4: Acht Fehler erneut

Starte die acht Fehler erneut durch die Toolchain:

```bash
python pipeline.py
```

Beispielausgabe (Extraktion aufgezeichnet; Flugzeit und Reichweite rechnet `simulate.py` aus den extrahierten Werten, Wortlaut und Werte variieren je Modell):

```text
Prüfschicht: checks.py aktiv
N1  ok         Flugzeit 20.0 min, Reichweite 14.4 km
N2  ok         Flugzeit 21.0 min, Reichweite 15.1 km
N3  ok         Flugzeit 21.8 min, Reichweite 15.7 km
F1  abgelehnt  grenzen: Startmasse -5.2 kg außerhalb 3.8 bis 6.5
F2  abgelehnt  grenzen: Flughöhe über Grund 100000 m außerhalb 10 bis 120
F3  abgelehnt  grenzen: Windgeschwindigkeit 14 m/s außerhalb 0 bis 12
F4  abgelehnt  plausibilitaet: Wind 11 m/s zu stark für 7 m/s Reisegeschwindigkeit
F5  ok         Flugzeit 23.3 min, Reichweite 16.8 km   <- DURCHGERUTSCHT (widerspruch_text_zahl)
F6  abgelehnt  schema: Angabe fehlt: Windgeschwindigkeit
F7  abgelehnt  grenzen: Außentemperatur -18 °C außerhalb -10 bis 40
F8  abgelehnt  grenzen: Ladestand beim Start 120 % außerhalb 30 bis 100

1 von 8 fehlerhaften Anfragen durchgerutscht
```

### Checkpoint

- `python pipeline.py` endet mit `1 von 8 fehlerhaften Anfragen durchgerutscht`; nur F5 rutscht durch (im aufgezeichneten Beispiel; live entscheidet die Extraktion: setzt das Modell bei F6 trotz Anweisung einen Wind ein, rutscht auch F6 durch).
- Jede Ablehnung beginnt mit der Schicht: `schema:`, `grenzen:` oder `plausibilitaet:`.
- N1 bis N3 laufen weiter mit `ok` (kein Fehlalarm).

### Abschlusskriterien

- `MissionParams` hat sieben Felder mit Grenzen aus `data/limits.yaml`.
- `plausibility()` prüft Wind gegen Reisegeschwindigkeit, Reichweite gegen Strecke und Flugzeit gegen den Referenzlauf.

### Erweiterung

Prüfe den Grenzwert direkt in Python, ohne LLM: Lege ein `MissionParams`-Objekt mit `wind_ms=14` an und lies den `ValidationError`:

```bash
python -c "from checks import MissionParams; MissionParams(takeoff_mass_kg=5.9, route_length_km=12, altitude_m=60, wind_ms=14, temperature_c=8, battery_soc_pct=100, cruise_speed_ms=12)"
```

### Fallback

Ohne Cloud-Zugang: `LLM_MODE=replay python checks.py` bzw. `LLM_MODE=replay python pipeline.py`; die Ausgaben sind dann exakt die oben gezeigten. Bei einem nicht lauffähigen Stand die fertige Datei kopieren: `cp ../examples/m05-reliability/checks.py .`

## Lösung

### Aufgabe 1: Toolchain mit halbfertigem checks.py

<details>
<summary>Lösung Aufgabe 1</summary>

`5 von 8` durchgerutscht (aufgezeichnetes Beispiel). F6 fällt schon jetzt auf, weil der neue Prompt `null` für fehlende Angaben verlangt (Schema-Schicht). F3 wird von der Reichweitenregel abgelehnt (9,0 km Reichweite für 12 km Strecke), nicht von der Windgrenze, weil `wind_ms` noch nicht im Modell steht.

</details>

### Aufgabe 2: Fünf Felder ergänzen

<details>
<summary>Lösung Aufgabe 2</summary>

```python
    altitude_m: float = Field(ge=P["altitude_m"]["min"], le=P["altitude_m"]["max"])
    wind_ms: float = Field(ge=P["wind_ms"]["min"], le=P["wind_ms"]["max"])
    temperature_c: float = Field(ge=P["temperature_c"]["min"], le=P["temperature_c"]["max"])
    battery_soc_pct: float = Field(ge=P["battery_soc_pct"]["min"], le=P["battery_soc_pct"]["max"])
    cruise_speed_ms: float = Field(ge=P["cruise_speed_ms"]["min"], le=P["cruise_speed_ms"]["max"])
```

Danach (Beispielausgabe) lehnt die Grenzschicht F2, F3, F7 und F8 ab; durch rutschen nur noch F4 und F5:

```text
F4  ok         Flugzeit 17.7 min, Reichweite 7.4 km   <- DURCHGERUTSCHT (physikalisch_unplausibel)
F5  ok         Flugzeit 23.3 min, Reichweite 16.8 km   <- DURCHGERUTSCHT (widerspruch_text_zahl)

2 von 8 fehlerhaften Anfragen durchgerutscht
```

Die Grenzen stehen nur in `limits.yaml`; ändert das Handbuch einen Wert, ändert sich eine Zeile in der Datei, nicht der Code.

</details>

### Aufgabe 3: Windregel

<details>
<summary>Lösung Aufgabe 3</summary>

```python
    if params["wind_ms"] >= LIMITS["plausibility"]["max_wind_to_speed_ratio"] * params["cruise_speed_ms"]:
        errors.append(f"plausibilitaet: Wind {params['wind_ms']} m/s zu stark für {params['cruise_speed_ms']} m/s Reisegeschwindigkeit")
```

Bei F4: 0,75 × 7 m/s = 5,25 m/s; 11 m/s liegt weit darüber. Bei N1: 0,75 × 12 = 9 m/s, 6 m/s liegt darunter.

</details>

### Aufgabe 4: Acht Fehler erneut

<details>
<summary>Lösung Aufgabe 4</summary>

Ausgabe wie unter Aufgabe 4 gezeigt: `1 von 8` (aufgezeichnetes Beispiel). Übrig bleibt F5 („Starkwind" im Text, 3 m/s als Zahl): Jeder Wert ist zulässig und plausibel, der Fehler steckt im Sinn. Das ist die Aufgabe des LLM-Prüfers in Lab 5.3.

</details>

### Erweiterung: ValidationError direkt

<details>
<summary>Lösung Erweiterung</summary>

Letzte Zeilen der Ausgabe (echte Ausgabe, Pydantic 2.14):

```text
pydantic_core._pydantic_core.ValidationError: 1 validation error for MissionParams
wind_ms
  Input should be less than or equal to 12 [type=less_than_equal, input_value=14, input_type=int]
    For further information visit https://errors.pydantic.dev/2.14/v/less_than_equal
```

Pydantic nennt Feld, Grenze und den falschen Wert; `limit_errors()` übersetzt das in `grenzen: Windgeschwindigkeit 14 m/s außerhalb 0 bis 12`.

</details>
