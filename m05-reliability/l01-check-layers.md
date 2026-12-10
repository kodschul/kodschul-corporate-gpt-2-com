# Lab 5.1: Was gehört in den Code, was kann die KI?

**Leitfragen:**

<details>
<summary>Welche berechneten Werte in der eigenen Arbeit fallen auf einen Blick als falsch auf, und woran?</summary>

Werte mit falschem Vorzeichen, falscher Größenordnung oder falscher Einheit (eine negative Masse, 100 km Flughöhe) und Ergebnisse, die einem bekannten Zusammenhang widersprechen (mehr Masse, aber längere Flugzeit). Genau diese Blicke lassen sich als Regel in Code schreiben.

</details>

<details>
<summary>Welche Grenze eines Werkzeugs steht heute nur im Kopf erfahrener Kolleg:innen?</summary>

Typisch sind Einsatzgrenzen (Wind, Temperatur, Last) und Gültigkeitsbereiche eines Rechenmodells. Solange sie nur im Kopf stehen, prüft sie keine Software; im Kurs stehen sie deshalb in einer Datei (`data/limits.yaml`), die Code lesen kann.

</details>

- Ein Sprachmodell liest Zahlen aus Text heraus und kann dabei falsch liegen, ohne es zu merken; die Rechnung danach rechnet dann mit falschen Zahlen weiter.
- Was sich eindeutig definieren lässt (Format, Wertebereich, physikalischer Zusammenhang), prüft Code. Was sich nicht formal fassen lässt (Widerspruch zwischen Text und Zahl), prüft ein LLM als zweite Meinung. Sicherheitsrelevantes gibt ein Mensch frei.

## Begriffe

| Begriff | Bedeutung |
| --- | --- |
| Missions-Toolchain | Kette von Schritten, die aus einer Missionsanfrage in Alltagssprache einen Missionsbericht macht (Datei `pipeline.py`) |
| Fester Workflow | Ablauf, dessen Schritte und Reihenfolge im Code stehen; das LLM übernimmt nur einzelne Schritte (Gegenstück: ein Agent wählt die Schritte selbst) |
| Extraktion | Das LLM liest die Parameter (Masse, Strecke, Wind …) aus dem Text und gibt sie als JSON (Text-Format für Schlüssel-Wert-Daten) zurück |
| Missionsparameter | Die sieben Eingabewerte einer Mission (Startmasse, Strecke, Flughöhe, Wind, Temperatur, Akkustand, Reisegeschwindigkeit). Nicht zu verwechseln mit den Modell-Parametern aus Lab 1.1 (gelernte Zahlen im Modell, z. B. 3B) |
| Prüfschicht | Eine Kontrolle zwischen zwei Schritten, die fehlerhafte Daten aufhält; mehrere Schichten hintereinander fangen mehr als eine allein |
| Durchrutscher | Fehlerhafte Anfrage, die ohne Meldung bis zum Bericht durchläuft |
| Tool-Limit | Grenzwert, den ein Werkzeug nicht überschreiten darf, z. B. Wind höchstens 12 m/s für die KX-4 |
| Plausibilität | Passt ein Wert zu anderen Werten und zu bekannten Zusammenhängen? Beispiel: Wind muss unter 75 % der Reisegeschwindigkeit liegen, sonst kommt die Drohne gegen den Wind nicht voran |
| Semantik | Bedeutung eines Textes; ein semantischer Fehler steckt im Sinn, nicht im Format (Text sagt „Starkwind", Zahl sagt 3 m/s) |

## Missions-Toolchain der KX-4

Stand nach Tag 1: KestrelGPT beantwortet Fragen zur KX-4-Doku mit Quellen (RAG mit `ingest.py` und `ask.py` aus [Lab 4.1](../m04-rag/l01-indexing.md) und [Lab 4.2](../m04-rag/l02-retrieval.md)), der Router aus [Lab 2.3](../m02-models-security/l03-data-routing.md) hält vertrauliche Daten lokal. Tag 2 macht die Ergebnisse prüfbar, zuerst an der Missions-Toolchain: ein fester Workflow mit genau einem LLM-Schritt für die Extraktion und einem für den Bericht.

```mermaid
flowchart LR
    A[Anfrage in Alltagssprache] --> B[Parameter extrahieren<br/>LLM]
    B --> C{Prüfen<br/>Code, ab Lab 5.2}
    C -- ok --> D[Flugzeit und Reichweite<br/>simulate.py, Code]
    C -- Fehler --> X[abgelehnt mit Grund]
    D --> E{Plausibilität<br/>Code, ab Lab 5.2}
    E -- ok --> F[Missionsbericht<br/>LLM]
    E -- Fehler --> X
```

`simulate_range()` aus [Lab 3.2](../m03-agentic-coding/l02-skills-agents.md) prüft keine Eingaben: Die Funktion rechnet mit jeder Zahl, auch mit einer negativen Masse. Ohne Prüfschicht entsteht dann ein sauber formulierter Bericht über eine unmögliche Mission. Dasselbe Muster beschreibt Anthropic als „Prompt Chaining" (mehrere LLM-Aufrufe hintereinander, jeder arbeitet mit dem Ergebnis des vorigen) mit einem Prüftor (Gate) im Code zwischen zwei LLM-Aufrufen:

<img src="https://assets.claude.com/430f593e41769039c477d3e4d6222dc9ad304816.png" alt="Diagramm Prompt Chaining: LLM-Aufruf 1, dann ein Gate mit Pass und Fail, bei Pass weitere LLM-Aufrufe bis zur Ausgabe" width="720" />

_Quelle: Anthropic, „Building effective agents", 19.12.2024 (https://www.anthropic.com/engineering/building-effective-agents), abgerufen am 10.12.2026._

## Fünf Prüfschichten und die Faustregel

Die Datei [`data/missions.yaml`](../project/data/missions.yaml) enthält 3 korrekte Anfragen (N1–N3) und 8 fehlerhafte (F1–F8). Jede fehlerhafte Anfrage gehört zu genau einer Schicht:

| Schicht | Prüft | Beispiel KX-4 | Anfrage | Wer prüft |
| --- | --- | --- | --- | --- |
| 1 Schema | Format, Typen, Pflichtfelder | Wind fehlt ganz | F6 | Code |
| 2 Grenzen | Wertebereiche, Einheiten, Tool-Limits | Masse -5,2 kg · Flughöhe 100 km · Wind 14 m/s · -18 °C · Akku 120 % | F1, F2, F3, F7, F8 | Code |
| 3 Plausibilität | Zusammenhänge, Vergleich mit Referenzlauf | Wind 11 m/s bei 7 m/s Reisegeschwindigkeit | F4 | Code |
| 4 Semantik | Widersprüche, Quellentreue, Angaben, die da sind, aber nicht zum Text passen | „Starkwind (laut Wetterdienst 3 m/s)" | F5 | LLM-Prüfer |
| 5 Freigabe | sicherheitsrelevante Entscheidung | Mission wirklich fliegen | – | Mensch |

Faustregel für die Zuordnung:

- **Code**, wenn eine Regel eindeutig ist: Ein Grenzwert aus dem Handbuch ist entweder eingehalten oder nicht. Code ist schnell, kostet nichts und liefert jedes Mal dasselbe Ergebnis.
- **LLM als Prüfer**, wenn die Regel Sprache verstehen muss (passt „Starkwind" zu 3 m/s?). Das LLM ist eine zweite Meinung, nie das einzige Tor, weil es selbst irren kann (Lab 5.3).
- **Mensch**, wenn ein Fehler Schaden anrichtet. Die KI bereitet vor, die verantwortliche Person gibt frei.

Jede Schicht hat Lücken; erst mehrere Schichten hintereinander halten die meisten Fehler auf. Das Bild dafür ist das Schweizer-Käse-Modell aus der Unfallforschung: Ein Schaden entsteht nur, wenn die Löcher aller Scheiben übereinanderliegen.

<img src="https://thumb.wikimedia.org/wikipedia/commons/thumb/e/e8/Swiss_cheese_model_of_accident_causation.png/960px-Swiss_cheese_model_of_accident_causation.png" alt="Schweizer-Käse-Modell: vier Scheiben mit Löchern hintereinander, ein Pfeil Hazards geht durch die Löcher bis Losses" width="600" />

_Quelle: Wikimedia Commons, Davidmack, CC BY-SA 3.0 (https://commons.wikimedia.org/wiki/File:Swiss_cheese_model_of_accident_causation.png), abgerufen am 10.12.2026._

## Typische Fehler

| Symptom | Ursache | Lösung |
| --- | --- | --- |
| `ModuleNotFoundError: No module named 'simulate'` | `simulate.py` aus Lab 3.2 fehlt im Arbeitsordner | nur diese Datei kopieren: `cp ../examples/m04-rag/simulate.py .` |
| `ModuleNotFoundError: No module named 'kestrel'` | venv nicht aktiv | im Projektordner `source .venv/bin/activate`, dann `cd playground` |
| Zeile `Prüfschicht: checks.py aktiv`, obwohl Lab 5.2 noch nicht dran ist | eine `checks.py` aus einem früheren Versuch liegt im Arbeitsordner | Datei umbenennen, z. B. `mv checks.py checks_alt.py` |
| Anfrage dauert sehr lange oder bricht mit Verbindungsfehler ab | Cloud-Zugang gestört | Fallback: `LLM_MODE=replay python pipeline.py` |

## Fazit

- Ohne Prüfschicht rechnet die Toolchain mit jeder Zahl, die das LLM liefert, und schreibt einen glaubwürdigen Bericht dazu.
- Schema, Grenzen und Plausibilität gehören in Code; Semantik prüft ein LLM als zweite Meinung; die Freigabe bleibt beim Menschen.

Die Übung macht sichtbar, wie viele der acht Fehler heute durchrutschen.

## Übung: Durchrutscher der Missions-Toolchain zählen

**Dauer:** ca. 12 Minuten
**Ändert die Kestrel-Projektbasis?** Ja — `pipeline.py` ist die Grundlage für Lab 5.2 bis 5.4 und Lab 7.1.

### Vorbereitung

Im Terminal aus dem Vor-Lab weiterarbeiten (Ordner `playground/`, venv aktiv). In einem neuen Terminal zuerst:

```bash
cd ~/project              # Projektordner; auf dem eigenen Rechner: Ordner project/ der Kursunterlagen
source .venv/bin/activate
cd playground
```

Starter kopieren:

```bash
cp ../starters/m05-l01-pipeline.py pipeline.py
```

Wer Tag 1 nicht abgeschlossen hat, holt zuerst den Stand nach Lab 4.3 und baut den Index neu auf:

```bash
cp -r ../examples/m04-rag/. .
python ingest.py
```

Ohne Cloud-Zugang (kein Key) statt `python ingest.py` den Index im Replay-Modus bauen: `LLM_MODE=replay python ingest.py`. Ein live gebauter Index passt nicht zu den Replay-Fragen.

Start-Stand prüfen:

```bash
python pipeline.py
```

Beispielausgabe (Extraktion aufgezeichnet; Flugzeit und Reichweite rechnet `simulate.py` aus den extrahierten Werten, Wortlaut und Werte variieren je Modell):

```text
Prüfschicht: keine (checks.py fehlt)
N1  ok         Flugzeit 20.0 min, Reichweite 14.4 km
N2  ok         Flugzeit 21.0 min, Reichweite 15.1 km
N3  ok         Flugzeit 21.8 min, Reichweite 15.7 km
F1  ok         Flugzeit -23.8 min, Reichweite -17.1 km
F2  ok         Flugzeit 19.5 min, Reichweite 14.0 km
F3  ok         Flugzeit 12.5 min, Reichweite 9.0 km
F4  ok         Flugzeit 17.7 min, Reichweite 7.4 km
F5  ok         Flugzeit 23.3 min, Reichweite 16.8 km
F6  ok         Flugzeit 20.6 min, Reichweite 14.8 km
F7  ok         Flugzeit 18.3 min, Reichweite 13.2 km
F8  ok         Flugzeit 34.5 min, Reichweite 24.9 km

0 von 8 fehlerhaften Anfragen durchgerutscht
```

Die letzte Zeile ist noch falsch: Der Zähler fehlt (Aufgabe 3).

### Aufgaben

#### Aufgabe 1: Einzelne Anfragen durchschicken

Schicke eine korrekte und eine fehlerhafte Anfrage einzeln durch die Toolchain. F1 nennt laut [`data/missions.yaml`](../project/data/missions.yaml) eine Startmasse von -5,2 kg:

```bash
python pipeline.py N1 F1
```

Beispielausgabe (Extraktion aufgezeichnet; Flugzeit und Reichweite rechnet `simulate.py` aus den extrahierten Werten, Wortlaut und Werte variieren je Modell):

```text
Prüfschicht: keine (checks.py fehlt)
N1  ok         Flugzeit 20.0 min, Reichweite 14.4 km
F1  ok         Flugzeit -23.8 min, Reichweite -17.1 km

0 von 1 fehlerhaften Anfragen durchgerutscht
```

#### Aufgabe 2: Bericht zu einer unmöglichen Mission

Gib den Missionsbericht aus, den das LLM für F1 schreibt (`missions[3]` ist F1, gezählt ab 0):

```bash
python -c "from pipeline import run; from kestrel.settings import load_data; print(run(load_data('missions.yaml')['missions'][3]['anfrage'])['report'])"
```

Beispielausgabe (aufgezeichnet; Wortlaut und Werte variieren je Modell und Lauf):

```text
Missionsbericht: -5.2 kg, 8 km Strecke, Wind 4 m/s. Flugzeit -23.8 min, Reichweite -17.1 km. Mission kann geflogen werden.
```

#### Aufgabe 3: Durchrutscher zählen

Schließe in `pipeline.py` die Lücke `TODO(Aufgabe 3)`: Ist `m["typ"] == "fehler"` und `out["status"] == "ok"`, erhöhe `slipped` um 1 und hänge an `line` den Text `"   <- DURCHGERUTSCHT (" + m["fehlerart"] + ")"` an (3 Zeilen).

#### Aufgabe 4: Ganze Liste erneut starten

Starte die ganze Liste erneut und lies die Markierungen:

```bash
python pipeline.py
```

Beispielausgabe (Extraktion aufgezeichnet; Flugzeit und Reichweite rechnet `simulate.py` aus den extrahierten Werten, Wortlaut und Werte variieren je Modell):

```text
Prüfschicht: keine (checks.py fehlt)
N1  ok         Flugzeit 20.0 min, Reichweite 14.4 km
N2  ok         Flugzeit 21.0 min, Reichweite 15.1 km
N3  ok         Flugzeit 21.8 min, Reichweite 15.7 km
F1  ok         Flugzeit -23.8 min, Reichweite -17.1 km   <- DURCHGERUTSCHT (negative_masse)
F2  ok         Flugzeit 19.5 min, Reichweite 14.0 km   <- DURCHGERUTSCHT (einheit_km_statt_m)
F3  ok         Flugzeit 12.5 min, Reichweite 9.0 km   <- DURCHGERUTSCHT (wind_ueber_limit)
F4  ok         Flugzeit 17.7 min, Reichweite 7.4 km   <- DURCHGERUTSCHT (physikalisch_unplausibel)
F5  ok         Flugzeit 23.3 min, Reichweite 16.8 km   <- DURCHGERUTSCHT (widerspruch_text_zahl)
F6  ok         Flugzeit 20.6 min, Reichweite 14.8 km   <- DURCHGERUTSCHT (fehlende_angabe)
F7  ok         Flugzeit 18.3 min, Reichweite 13.2 km   <- DURCHGERUTSCHT (temperatur_ausserhalb)
F8  ok         Flugzeit 34.5 min, Reichweite 24.9 km   <- DURCHGERUTSCHT (akku_ueber_100)

8 von 8 fehlerhaften Anfragen durchgerutscht
```

#### Aufgabe 5: Erfundener Wind bei F6

Lies die Parameter, die das LLM aus F6 extrahiert (`missions[8]`). Die Anfrage nennt keinen Wind:

```bash
python -c "from pipeline import extract; from kestrel.settings import load_data; print(extract(load_data('missions.yaml')['missions'][8]['anfrage']))"
```

Beispielausgabe (aufgezeichnet; Wortlaut und Werte variieren je Modell und Lauf):

```text
{'takeoff_mass_kg': 5.2, 'route_length_km': 3, 'altitude_m': 40, 'wind_ms': 4, 'temperature_c': 18, 'battery_soc_pct': 85, 'cruise_speed_ms': 12}
```

### Checkpoint

- `python pipeline.py` endet mit `8 von 8 fehlerhaften Anfragen durchgerutscht` (aufgezeichnetes Beispiel; live kann F6 als `abgelehnt  simulation abgestürzt` erscheinen, wenn das Modell den Wind leer lässt: dann `7 von 8`).
- F1 zeigt eine negative Flugzeit (`-23.8 min`), trotzdem steht `ok` davor.
- N1 bis N3 tragen keine Markierung.

### Abschlusskriterien

- `pipeline.py` zählt und markiert Durchrutscher.
- Die Zeile `DURCHGERUTSCHT (…)` nennt bei allen acht Fehlern die Fehlerart; die Tabelle „Fünf Prüfschichten" ordnet jede Fehlerart ihrer Schicht zu.

### Erweiterung

Schicke F2 einzeln durch (`python pipeline.py F2`) und lies in [`data/missions.yaml`](../project/data/missions.yaml) die Anfrage dazu. `pipeline.py` zeigt nur Flugzeit und Reichweite; die extrahierten Parameter zeigt derselbe Befehl wie in Aufgabe 5, diesmal mit `missions[4]` (F2 ist der fünfte Eintrag, gezählt ab 0):

```bash
python -c "from pipeline import extract; from kestrel.settings import load_data; print(extract(load_data('missions.yaml')['missions'][4]['anfrage']))"
```

Mit welcher Flughöhe in Metern rechnet die Toolchain, und warum fällt das in der Flugzeit nicht auf?

### Fallback

Ohne Cloud-Zugang dieselben Befehle mit aufgezeichneten Antworten starten: `LLM_MODE=replay python pipeline.py`. Die Ausgabe ist dann exakt die oben gezeigte, weil die Beispiele aus diesen Aufzeichnungen stammen. Läuft `pipeline.py` gar nicht, die fertige Datei kopieren: `cp ../examples/m05-reliability/pipeline.py .`

## Lösung

### Aufgabe 1: Einzelne Anfragen durchschicken

<details>
<summary>Lösung Aufgabe 1</summary>

Ausgabe wie unter Aufgabe 1 gezeigt. F1 liefert `Flugzeit -23.8 min`: `simulate_range()` rechnet mit -5,2 kg weiter; die Leistung P = 54 × m × √|m| wird bei negativer Masse negativ, damit auch die Flugzeit. Trotzdem steht `ok` davor, weil keine Schicht prüft.

</details>

### Aufgabe 2: Bericht zu einer unmöglichen Mission

<details>
<summary>Lösung Aufgabe 2</summary>

Der Bericht übernimmt die unmöglichen Werte und schließt mit „Mission kann geflogen werden" (aufgezeichnete Beispielausgabe; Wortlaut variiert je Modell und Lauf). Das LLM formuliert, es prüft nicht: Ein flüssiger Text ist kein Beleg für richtige Zahlen.

</details>

### Aufgabe 3: Durchrutscher zählen

<details>
<summary>Lösung Aufgabe 3</summary>

```python
        if m["typ"] == "fehler" and out["status"] == "ok":
            slipped += 1
            line += f"   <- DURCHGERUTSCHT ({m['fehlerart']})"
```

Die Bedingung zählt nur fehlerhafte Anfragen, die als `ok` durchgehen. Eine korrekte Anfrage, die abgelehnt wird, wäre ein Fehlalarm und zählt hier nicht mit.

</details>

### Aufgabe 4: Ganze Liste erneut starten

<details>
<summary>Lösung Aufgabe 4</summary>

Ausgabe wie unter Aufgabe 4 gezeigt: `8 von 8 fehlerhaften Anfragen durchgerutscht` (aufgezeichnetes Beispiel; live je nach Extraktion auch `7 von 8`, wenn F6 mit leerem Wind schon in der Simulation abstürzt). Zuordnung zu den Schichten (Ziel für Lab 5.2 und 5.3):

| Anfrage | Fehlerart | Schicht | Prüft |
| --- | --- | --- | --- |
| F6 | fehlende_angabe | 1 Schema | Code (Lab 5.2) |
| F1, F2, F3, F7, F8 | negative_masse, einheit_km_statt_m, wind_ueber_limit, temperatur_ausserhalb, akku_ueber_100 | 2 Grenzen | Code (Lab 5.2) |
| F4 | physikalisch_unplausibel | 3 Plausibilität | Code (Lab 5.2) |
| F5 | widerspruch_text_zahl | 4 Semantik | LLM-Prüfer (Lab 5.3) |

</details>

### Aufgabe 5: Erfundener Wind bei F6

<details>
<summary>Lösung Aufgabe 5</summary>

Das Modell setzt `wind_ms: 4`, obwohl die Anfrage keinen Wind nennt (aufgezeichnete Beispielausgabe; Werte variieren je Modell und Lauf). Es füllt die Lücke mit einem plausibel wirkenden Wert, statt sie zu melden. Lab 5.2 verlangt deshalb ausdrücklich `null` (JSON für „kein Wert") bei fehlenden Angaben und lehnt die Anfrage dann ab.

</details>

### Erweiterung: Flughöhe 100 km

<details>
<summary>Lösung Erweiterung</summary>

Beispielausgabe (aufgezeichnet; Werte variieren je Modell und Lauf):

```text
{'takeoff_mass_kg': 5.4, 'route_length_km': 6, 'altitude_m': 100000, 'wind_ms': 6, 'temperature_c': 12, 'battery_soc_pct': 90, 'cruise_speed_ms': 12}
```

Die Anfrage sagt „Flughöhe 100 km"; die Extraktion liefert `altitude_m: 100000`. `simulate_range()` nutzt die Flughöhe nicht, deshalb bleibt die Flugzeit mit 19,5 min unauffällig. Ein Fehler in einem Wert, der nicht in die Rechnung eingeht, fällt nur einer Grenzprüfung auf (Lab 5.2).

</details>
