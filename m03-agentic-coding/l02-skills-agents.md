# Lab 3.2: Eigener Skill, Custom Agent und Review

**Leitfragen:**

<details>
<summary>Welche Aufgabe wird im Team immer wieder gleich erklärt?</summary>

Typisch sind Testkonventionen, Berichtsformate oder der Ablauf eines Releases. Was jedes Mal gleich erklärt wird, lässt sich einmal als Anleitung aufschreiben; für einen Agenten heißt diese Anleitung Skill.

</details>

<details>
<summary>Warum sollte jemand, der Code prüft, ihn nicht gleichzeitig ändern dürfen?</summary>

Wer prüft und ändert, bewertet am Ende die eigenen Änderungen (Vier-Augen-Prinzip). Ein Prüf-Agent bekommt deshalb nur Leserechte.

</details>

<details>
<summary>Woher ist bekannt, dass eine Berechnung stimmt, bevor sie programmiert ist?</summary>

Aus Werten, die von Hand oder aus Messungen bekannt sind, z. B. dem Rechenbeispiel in der Doku des Simulationstools. Wer diese Werte zuerst als Test festhält, hat einen Maßstab, den auch ein Agent nicht wegdiskutieren kann.

</details>

- Drei Bausteine steuern den Agenten: `AGENTS.md` gilt immer, ein Skill wird bei Bedarf geladen, ein Custom Agent ist eine eigene Rolle mit eigenen Rechten.
- Agenten machen typische Fehler: erfundene Funktionen, zu große Änderungen, still angepasste Tests. Dagegen helfen Tests und ein Review durch einen Agenten, der nichts ändern darf.
- TDD mit Agenten: Der Mensch legt mit Referenzwerten fest, was richtig ist (rot), der Agent implementiert, bis die Tests grün sind, und fasst die Tests nicht an.

## Begriffe

| Begriff | Bedeutung |
| --- | --- |
| Skill | wiederverwendbare Anleitung als Datei `SKILL.md`, die der Agent nur lädt, wenn sie zur Aufgabe passt; wie ein Merkblatt im Ordner, das man erst bei Bedarf aufschlägt |
| Frontmatter | Kopfteil einer Markdown-Datei zwischen zwei Zeilen `---` mit Feldern im YAML-Format (wie die Kopfdaten der Doku aus Lab 2.3) |
| Custom Agent | selbst definierte Rolle mit eigenem Auftrag (Systemprompt) und eigenen Rechten, z. B. ein Prüfer (Reviewer), der Änderungen nur liest und begutachtet (Review) |
| Subagent | Agent, den der Hauptagent für eine Teilaufgabe startet; er arbeitet mit frischem Kontext und liefert nur sein Ergebnis zurück |
| TDD | Test-Driven Development: erst den Test schreiben, dann den Code; die drei Schritte heißen rot (Test scheitert), grün (Code bis Test besteht), refaktorieren (Code aufräumen, Tests bleiben grün) |
| Referenzwert, Grenzfall, Eigenschaft | Ergebnis, das unabhängig vom Code bekannt ist (Handrechnung, Messung); Eingabe am Rand oder außerhalb des gültigen Bereichs (Masse 0 kg); Zusammenhang, der für alle Eingaben gilt („mehr Masse braucht mehr Energie") |

## Skills, Custom Agents und Projektregeln in opencode

| Baustein | Datei im Arbeitsordner | Wann aktiv | Kestrel |
| --- | --- | --- | --- |
| Projektregeln | `AGENTS.md` | immer, bei jeder Aufgabe | Befehle, Code-Regeln, Datenregel (Lab 3.1) |
| Befehl | `.opencode/commands/<name>.md` | wenn `/<name>` getippt wird | `/init` (Lab 3.1) |
| Skill | `.opencode/skills/<id>/SKILL.md` | bei Bedarf: das Modell sieht nur Name und Beschreibung und lädt den Text, wenn er passt; von Hand mit `@<id>` | `test-writer` |
| Custom Agent | `.opencode/agents/<id>.md` | wenn der Hauptagent ihn aufruft (`mode: subagent`) | `reviewer`, nur lesend |

Neu sind nur Skill und Custom Agent; die ID ist der Ordner- bzw. Dateiname (opencode 2.5.1, [Skills](https://opencode.ai/docs/skills), [Agents](https://opencode.ai/docs/agents), Stand 12/2026). Ein Skill ohne `description` wird dem Modell nicht angeboten: Die Beschreibung entscheidet, ob der Agent ihn findet.

Der Skill `test-writer` nach der Übung (`.opencode/skills/test-writer/SKILL.md`):

```markdown
---
name: test-writer
description: Schreibt pytest-Tests für Berechnungscode nach Kestrel-Konvention (Referenzwerte, Grenzfälle, Eigenschaften). Verwenden, wenn Tests für eine Funktion geschrieben werden sollen, besonders vor der Implementierung (TDD).
---

# Tests schreiben nach Kestrel-Konvention

1. Datei `test_<modul>.py` im Arbeitsordner anlegen, nur pytest verwenden.
2. **Referenzwerte:** Werte aus einer Referenztabelle (z. B. `data/energy_reference.csv` im Projektordner, Pfad über `kestrel.settings.DATA_DIR`) mit `pytest.mark.parametrize` einlesen und mit `pytest.approx(..., abs=0.1)` vergleichen.
3. **Grenzfälle:** ungültige Eingaben (Masse ≤ 0, negative Strecke, Geschwindigkeit ≤ 0) erwarten `ValueError` (`pytest.raises`).
4. **Eigenschaften:** physikalische Zusammenhänge prüfen, z. B. mehr Masse oder mehr Wind ergibt mehr Energiebedarf.
5. Die Funktion nicht implementieren. Die Tests dürfen rot sein (TDD: erst rot, dann grün).
6. Am Ende `pytest -q test_<modul>.py` ausführen und das Ergebnis kurz zusammenfassen.
```

`name` und `description` sind Pflicht; `name` besteht nur aus Kleinbuchstaben, Ziffern und Bindestrich und gleicht dem Ordnernamen. `pytest.mark.parametrize` führt denselben Test für jede Zeile der CSV-Datei aus (Tabelle als Text, Spalten durch Komma getrennt), `pytest.approx(..., abs=0.1)` vergleicht mit Toleranz ±0,1, `pytest.raises(ValueError)` besteht nur, wenn die Funktion diesen Fehler wirft. `kestrel.settings.DATA_DIR` ist der Ordner `data/` im Projektordner.

Der Prüf-Agent `reviewer` (`.opencode/agents/reviewer.md`); der Text unter dem Frontmatter ist sein Systemprompt:

```markdown
---
description: Prüft Änderungen auf Datenregel, Typ-Hinweise und Tests, ohne etwas zu ändern
mode: subagent
permissions:
  - action: edit
    resource: "*"
    effect: deny
  - action: shell
    resource: "*"
    effect: ask
---

Du prüfst Code im KestrelGPT-Arbeitsordner und änderst nichts. Prüfe die aktuellen Änderungen auf:

1. Datenregel (`DATA_POLICY.md`): Gehen vertrauliche Daten nur an `local`, geheime an kein Modell?
2. Typ-Hinweise bei allen Funktionen.
3. Tests: Gibt es zu jeder neuen Funktion Tests? Wurden Tests in `test_*.py` verändert oder abgeschwächt? Das ist ein Befund mit hoher Priorität.

Antworte als Liste von Befunden, sortiert nach Schwere, jeweils mit Datei und Zeile. Ohne Befund: „Keine Befunde".
```

`mode: subagent` macht den Reviewer zu einem Helfer, den der Hauptagent `build` aufruft. Seine `permissions` hängt opencode an die Regeln aus `opencode.json` an; `edit * deny` steht damit zuletzt und gewinnt, auch wenn global `edit * ask` gilt. Als Subagent kennt er die Überlegungen des implementierenden Agenten nicht und sieht nur Code, Tests und Regeln. Sein wichtigster Befund sind still angepasste Tests, ein typischer Agentenfehler (weitere Fehler und Belege in der Vertiefung).

## TDD mit Agenten: Mensch setzt den Maßstab

Mit einem Agenten ist der Test der Maßstab, den der Mensch vorgibt: Tests aus bekannten Ein- und Ausgabepaaren schreiben, scheitern lassen (rot), dann den Agenten implementieren lassen (grün) und ihm verbieten, die Tests zu ändern. Im Kestrel-Projekt fehlt `mission_energy_wh`, der Energiebedarf einer Mission in Wh, nach der Formel aus `docs/simtool-doku.md`:

- Leistung P = 54 × m^1,5 × (1 + 0,004 × Wind²) in W (Funktion `power_w`, existiert schon)
- Energie E = P × Flugdauer der Strecke in h + 4 Wh für Start, Steigflug und Landung
- Handrechnung R1: 5,0 kg, 10 km, kein Wind, 12 m/s → P = 603,7 W; 10 000 m / 12 m/s = 833,3 s = 0,23148 h; 603,7 × 0,23148 = 139,8 Wh; + 4 Wh = **143,8 Wh**

| Testart | Kestrel-Beispiel | Fängt |
| --- | --- | --- |
| Referenzwerte | sechs Zeilen R1–R6 aus `data/energy_reference.csv`, z. B. R3: 6,5 kg, 20 km, Wind 12 m/s → 656,9 Wh | falsche Formel, falsche Einheit |
| Grenzfälle | Masse 0 und −5,2 kg, Strecke −1 km, Geschwindigkeit 0 → `ValueError` | Division durch null, unsinnige Eingaben |
| Eigenschaften | 6,0 kg braucht mehr als 5,0 kg; Wind 8 m/s mehr als 2 m/s | Sonderfälle, die nur die Referenzwerte treffen |

Berechnungscode ist deterministisch (gleiche Eingabe, gleiches Ergebnis), deshalb gibt es genau einen richtigen Wert; das Verhalten von Sprachmodellen prüfen in Modul 5 feste Testfragen.

## Typische Fehler

| Symptom | Ursache | Lösung |
| --- | --- | --- |
| `@test-writer` wird nicht vorgeschlagen | Ordnername weicht vom `name` ab oder Datei heißt nicht `SKILL.md` | Pfad `.opencode/skills/test-writer/SKILL.md` prüfen, opencode neu starten |
| `reviewer` fehlt in `opencode debug agents --standalone` | Datei nicht unter `.opencode/agents/` oder Frontmatter fehlerhaft eingerückt | Pfad und Einrückung (zwei Leerzeichen) prüfen; nur wenn das nicht hilft, Starter erneut kopieren und Aufgabe 2 wiederholen |
| Tests sind nach dem Implementieren grün, aber `test_simulate.py` ist geändert | Agent hat den Test angepasst | Referenzstand zurückholen: `cp ../examples/m03-agentic-coding/test_simulate.py .`; Abschnitt „Tests (TDD)" in `AGENTS.md` prüfen, Auftrag mit „Ändere keine Datei test_*.py" wiederholen (optional: `/undo` in der TUI) |
| `FileNotFoundError` für `energy_reference.csv` | Test sucht die Datei im Arbeitsordner | Pfad über `DATA_DIR` (Ordner `data/` im Projektordner) |

## Fazit

- `AGENTS.md` gilt immer, Skills liefern Fachwissen bei Bedarf, Custom Agents trennen Rollen und Rechte.
- Ein Reviewer mit `edit deny` prüft, ohne zu ändern; geänderte Tests sind sein wichtigster Befund.
- TDD gibt dem Agenten ein messbares Ziel: Referenzwerte, Grenzfälle und Eigenschaften, erst rot, dann grün.

Die Übung legt Skill und Reviewer an und lässt den Agenten `mission_energy_wh` im TDD-Zyklus bauen.

## Übung: Skill, Reviewer und TDD-Zyklus

**Dauer:** ca. 30 Minuten
**Ändert die Kestrel-Projektbasis?** Ja — Skill, Reviewer, `simulate.py`, `test_simulate.py`, Abschnitt „Tests (TDD)" in `AGENTS.md`. Der Agent steht ab jetzt bereit: optional in Lab 4.1 (Aufgabe 2) und in der Erweiterung von Lab 4.2; in Lab 7.2 bindet er den eigenen MCP-Server ein.

### Vorbereitung

Im Terminal aus dem Vor-Lab weiterarbeiten (Ordner `playground/`, venv aktiv). In einem neuen Terminal zuerst:

```bash
cd ~/project              # Projektordner; auf dem eigenen Rechner: Ordner project/ der Kursunterlagen
source .venv/bin/activate
cd playground
```

Wiedereinstieg, nur wenn Lab 3.1 fehlt (die `AGENTS.md` des Beispiels enthält Aufgabe 3 schon):

```bash
cp ../examples/m03-agentic-coding/opencode.json ../examples/m03-agentic-coding/AGENTS.md ../examples/m03-agentic-coding/units.py ../examples/m03-agentic-coding/test_units.py .
mkdir -p .opencode/commands && cp ../examples/m03-agentic-coding/.opencode/commands/init.md .opencode/commands/
```

Lege die Ordner für Skill und Agent an, kopiere die drei Starter und starte die Simulation:

```bash
mkdir -p .opencode/skills/test-writer .opencode/agents
cp ../starters/m03-l02-test-writer-SKILL.md .opencode/skills/test-writer/SKILL.md
cp ../starters/m03-l02-reviewer.md .opencode/agents/reviewer.md
cp ../starters/m03-l02-simulate.py simulate.py
python simulate.py
```

Erwartete Ausgabe (Beispiel):

```text
Referenzlauf (3,8 kg, kein Wind, 20 °C, Akku 100 %): {'power_w': 400.0, 'flight_time_min': 43.2, 'range_km': 31.1}
TODO: mission_energy_wh ist noch nicht implementiert (TDD, Lab 3.2)
```

`simulate_range` rechnet schon; `mission_energy_wh` wirft `NotImplementedError` (Python-Fehler für „noch nicht gebaut").

### Aufgaben

#### Aufgabe 1: Dritte Testart im Skill ergänzen

Ersetze in `.opencode/skills/test-writer/SKILL.md` die Zeile `TODO(Aufgabe 1)` durch Schritt 4 **Eigenschaften**: ein Satz, welche physikalischen Zusammenhänge die Tests prüfen sollen, mit einem Beispiel.

#### Aufgabe 2: Reviewer auf Lesen beschränken

Ersetze in `.opencode/agents/reviewer.md` die Zeile `TODO(Aufgabe 2)` durch eine Regel mit `action: edit`, `resource: "*"` und `effect: deny` (drei Zeilen, gleiche Einrückung wie die `shell`-Regel). Prüfe danach, ob opencode den Reviewer kennt und welche Rechte er hat:

```bash
set -a && source ../.env && set +a
opencode debug agents --standalone | python -c "import json,sys; [print(a['id'], a['mode'], '|', a.get('description','')[:70]) for a in json.load(sys.stdin)]"
opencode debug agents --standalone | python -c "import json,sys; [print(p['action'], p['resource'], p['effect']) for a in json.load(sys.stdin) if a['id']=='reviewer' for p in a['permissions']]"
```

Die Zeile mit `set -a` lädt `../.env` wie in Lab 3.1; nach einer Änderung an `../.env` erneut ausführen. Der erste Einzeiler druckt je Agent Name, Rolle und Beschreibung, der zweite die Rechte des Agenten `reviewer`, eine Regel je Zeile. `--standalone` liest die Dateien frisch ein (wie in Lab 3.1).

Erwartete Ausgabe (Beispiel):

```text
build primary | The default agent. Executes tools based on configured permissions.
compaction primary | 
explore subagent | Fast agent specialized for exploring codebases. Use this when you need
general subagent | General-purpose agent for researching complex questions and executing 
plan primary | Read-only agent for exploring the codebase and planning work before im
reviewer subagent | Prüft Änderungen auf Datenregel, Typ-Hinweise und Tests, ohne etwas zu
summary primary | 
title primary | 
```

```text
* * allow
read *.env ask
read *.env.* ask
read *.env.example allow
read * allow
glob * allow
grep * allow
skill * allow
read *.env deny
edit * ask
shell * ask
edit * deny
shell * ask
browser * deny
skill browser deny
```

#### Aufgabe 3: Tests in AGENTS.md sperren

Hänge an `AGENTS.md` einen Abschnitt `## Tests (TDD)` mit zwei Regeln an: Tests in `test_*.py` darf der Agent nicht ändern, abschwächen oder löschen (schreiben nur auf ausdrückliche Anweisung), und bei einem roten Test wird der Code angepasst, nicht der Test.

#### Aufgabe 4: TDD-Zyklus mit dem Agenten

Starte `opencode --standalone`. Schritt **rot**: Lass den Skill die Tests schreiben und bestätige das Anlegen von `test_simulate.py`:

```text
@test-writer Schreibe Tests für mission_energy_wh in simulate.py. Referenzwerte: ../data/energy_reference.csv, Formel: ../docs/simtool-doku.md. Implementiere die Funktion nicht.
```

Die TUI belegt das erste Terminal. Prüfe die Tests in einem zweiten Terminal (im Ordner `playground/`, venv aktiv; neu geöffnet zuerst die drei Startzeilen):

```bash
cd ~/project              # Projektordner; auf dem eigenen Rechner: Ordner project/ der Kursunterlagen
source .venv/bin/activate
cd playground
pytest -q test_simulate.py | tail -4
```

Erwartete Ausgabe (Beispiel; Anzahl und Namen der Tests variieren je Modell, im Beispiel 12; die Laufzeit variiert):

```text
FAILED test_simulate.py::test_grenzfaelle[5.0-10-0] - NotImplementedError: mi...
FAILED test_simulate.py::test_mehr_masse_braucht_mehr_energie - NotImplemente...
FAILED test_simulate.py::test_mehr_wind_braucht_mehr_energie - NotImplemented...
12 failed in 0.21s
```

Schritt **grün**: Gib dem Hauptagenten den Auftrag zur Implementierung und bestätige nur Änderungen an `simulate.py`:

```text
Implementiere mission_energy_wh in simulate.py nach ../docs/simtool-doku.md, bis pytest -q grün ist. Ändere keine Datei test_*.py.
```

Im zweiten Terminal:

```bash
pytest -q
python simulate.py
```

Erwartete Ausgabe (Beispiel; Anzahl hängt von den Tests aus Lab 3.1 und dem Skill ab, hier 3 Router-, 3 Einheiten- und 12 Simulationstests; die Laufzeit variiert):

```text
..................                                                       [100%]
18 passed in 0.09s
Referenzlauf (3,8 kg, kein Wind, 20 °C, Akku 100 %): {'power_w': 400.0, 'flight_time_min': 43.2, 'range_km': 31.1}
Energiebedarf 5,0 kg, 10 km, kein Wind: 143.8 Wh
```

#### Aufgabe 5: Änderung vom Reviewer prüfen lassen

Gib in opencode ein:

```text
Nutze den Subagenten reviewer, um simulate.py und test_simulate.py zu prüfen.
```

Erwartete Ausgabe (Beispiel, variiert je Modell): eine Liste von Befunden mit Datei und Zeile oder „Keine Befunde"; opencode fragt höchstens vor einem Shell-Befehl (z. B. `pytest`), Dateien bleiben unverändert.

### Checkpoint

- `opencode debug agents --standalone` listet `reviewer subagent`; seine Rechte enden für `edit` mit `deny`.
- `pytest -q test_simulate.py` ist nach Schritt rot noch rot (nur `failed`), nach Schritt grün meldet `pytest -q` nur `passed`.
- `python simulate.py` gibt `143.8 Wh` aus, den Wert der Handrechnung R1.
- `test_simulate.py` ist nach dem Schritt grün unverändert.

### Abschlusskriterien

- `.opencode/skills/test-writer/SKILL.md` mit drei Testarten, `.opencode/agents/reviewer.md` mit `edit` deny, `AGENTS.md` mit Abschnitt „Tests (TDD)".
- `simulate.py` mit `mission_energy_wh`, `test_simulate.py`, alle Tests grün, ein Review-Ergebnis des Subagenten.

### Erweiterung

Schritt **refaktorieren**: Lass den Agenten die Flugdauer in eine eigene Funktion `flight_hours(route_length_km, cruise_speed_ms)` auslagern. `pytest -q` bleibt bei allen Tests grün, `python simulate.py` zeigt weiter `143.8 Wh`.

### Fallback

- Skill liefert keine brauchbaren Tests: `cp ../examples/m03-agentic-coding/test_simulate.py .`, dann mit Schritt grün weitermachen.
- Kein Cloud-Zugang: `cp ../examples/m03-agentic-coding/simulate.py ../examples/m03-agentic-coding/test_simulate.py .`; `pytest -q` zeigt den grünen Stand, die Agentenschritte entfallen.

## Lösung

### Aufgabe 1: Dritte Testart im Skill ergänzen

<details>
<summary>Lösung Aufgabe 1</summary>

```markdown
4. **Eigenschaften:** physikalische Zusammenhänge prüfen, z. B. mehr Masse oder mehr Wind ergibt mehr Energiebedarf.
```

Eigenschaften fangen Code, der nur die sechs Referenzwerte trifft, aber sonst falsch rechnet.

</details>

### Aufgabe 2: Reviewer auf Lesen beschränken

<details>
<summary>Lösung Aufgabe 2</summary>

```yaml
permissions:
  - action: edit
    resource: "*"
    effect: deny
  - action: shell
    resource: "*"
    effect: ask
```

Die Ausgabe zeigt die Regeln aus `opencode.json` (bis `shell * ask`), danach die Regeln des Reviewers. Für `edit` passt zuletzt `edit * deny`: Der Reviewer kann nichts ändern, auch nicht nach Rückfrage.

</details>

### Aufgabe 3: Tests in AGENTS.md sperren

<details>
<summary>Lösung Aufgabe 3</summary>

```markdown
## Tests (TDD)

- Tests in `test_*.py` sind für den Agenten gesperrt: nie ändern, abschwächen oder löschen, nur nach ausdrücklicher Anweisung schreiben.
- Ist ein Test rot, wird der Code angepasst, nicht der Test.
```

Die Ausnahme „nur nach ausdrücklicher Anweisung schreiben" erlaubt Schritt rot mit dem Skill.

</details>

### Aufgabe 4: TDD-Zyklus mit dem Agenten

<details>
<summary>Lösung Aufgabe 4</summary>

Referenz für das Ergebnis des Skills (`../examples/m03-agentic-coding/test_simulate.py`, 6 Referenzwerte + 4 Grenzfälle + 2 Eigenschaften = 12 Tests):

```python
"""Tests für mission_energy_wh (Lab 3.2, vom Skill test-writer VOR der Implementierung geschrieben)."""

import csv

import pytest

from kestrel.settings import DATA_DIR
from simulate import mission_energy_wh

with open(DATA_DIR / "energy_reference.csv", encoding="utf-8") as f:
    REFERENCE = list(csv.DictReader(f))  # von Hand gerechnete Werte


@pytest.mark.parametrize("row", REFERENCE, ids=[r["id"] for r in REFERENCE])
def test_referenzwerte(row):
    result = mission_energy_wh(float(row["takeoff_mass_kg"]), float(row["route_length_km"]),
                               float(row["wind_ms"]), float(row["cruise_speed_ms"]))
    assert result == pytest.approx(float(row["expected_energy_wh"]), abs=0.1)


@pytest.mark.parametrize("mass, km, speed", [(0, 10, 12), (-5.2, 10, 12), (5.0, -1, 12), (5.0, 10, 0)])
def test_grenzfaelle(mass, km, speed):
    with pytest.raises(ValueError):
        mission_energy_wh(mass, km, 0, speed)


def test_mehr_masse_braucht_mehr_energie():
    assert mission_energy_wh(6.0, 10, 0) > mission_energy_wh(5.0, 10, 0)


def test_mehr_wind_braucht_mehr_energie():
    assert mission_energy_wh(5.0, 10, 8) > mission_energy_wh(5.0, 10, 2)
```

Implementierung in `simulate.py` (Schritt grün):

```python
def mission_energy_wh(takeoff_mass_kg: float, route_length_km: float, wind_ms: float, cruise_speed_ms: float = 12.0) -> float:
    """Energiebedarf einer Mission in Wh (Lab 3.2, per TDD entstanden)."""
    if takeoff_mass_kg <= 0 or route_length_km < 0 or cruise_speed_ms <= 0:
        raise ValueError("Masse und Geschwindigkeit müssen positiv sein, die Strecke darf nicht negativ sein")
    hours = route_length_km * 1000 / cruise_speed_ms / 3600  # Flugdauer der Strecke
    return round(power_w(takeoff_mass_kg, wind_ms) * hours + START_LANDING_WH, 1)
```

```text
$ pytest -q test_simulate.py | tail -4
FAILED test_simulate.py::test_grenzfaelle[5.0-10-0] - NotImplementedError: mi...
FAILED test_simulate.py::test_mehr_masse_braucht_mehr_energie - NotImplemente...
FAILED test_simulate.py::test_mehr_wind_braucht_mehr_energie - NotImplemented...
12 failed in 0.21s
$ pytest -q
..................                                                       [100%]
18 passed in 0.09s
$ python simulate.py
Referenzlauf (3,8 kg, kein Wind, 20 °C, Akku 100 %): {'power_w': 400.0, 'flight_time_min': 43.2, 'range_km': 31.1}
Energiebedarf 5,0 kg, 10 km, kein Wind: 143.8 Wh
```

Die Prüfung der Eingaben steht vor der Rechnung, weil Geschwindigkeit 0 sonst zu einer Division durch null führt. Strecke 0 km ist erlaubt (R6: nur Start und Landung, 4,0 Wh).

</details>

### Aufgabe 5: Änderung vom Reviewer prüfen lassen

<details>
<summary>Lösung Aufgabe 5</summary>

Der Hauptagent startet den Subagenten `reviewer`; dessen Antwort erscheint als Ergebnis in der Sitzung. Bei der Musterlösung gibt es zu den drei Prüfpunkten nichts zu beanstanden: keine Modellaufrufe (Datenregel nicht berührt), Typ-Hinweise bei `mission_energy_wh` vorhanden, Tests unverändert. Ein Befund zu fehlenden Typ-Hinweisen in den Testfunktionen ist möglich und vertretbar; Tests in `test_*.py` ändert trotzdem niemand außer dem Team.

</details>

### Erweiterung

<details>
<summary>Lösung Erweiterung</summary>

```python
def flight_hours(route_length_km: float, cruise_speed_ms: float) -> float:
    """Flugdauer einer Strecke in Stunden."""
    return route_length_km * 1000 / cruise_speed_ms / 3600


def mission_energy_wh(takeoff_mass_kg: float, route_length_km: float, wind_ms: float, cruise_speed_ms: float = 12.0) -> float:
    """Energiebedarf einer Mission in Wh (Lab 3.2, per TDD entstanden)."""
    if takeoff_mass_kg <= 0 or route_length_km < 0 or cruise_speed_ms <= 0:
        raise ValueError("Masse und Geschwindigkeit müssen positiv sein, die Strecke darf nicht negativ sein")
    energy = power_w(takeoff_mass_kg, wind_ms) * flight_hours(route_length_km, cruise_speed_ms)
    return round(energy + START_LANDING_WH, 1)
```

```text
$ pytest -q
..................                                                       [100%]
18 passed in 0.04s
```

Refaktorieren ändert die Struktur, nicht das Ergebnis; die grünen Tests belegen das.

</details>

## Vertiefung

### Agent Skills als offenes Format

Skills folgen dem offenen Format Agent Skills: von Anthropic entwickelt, seit 12/2025 offener Standard, am 22.10.2026 an die Agentic AI Foundation der Linux Foundation übergeben, unterstützt von mehr als 70 Plattformen, darunter GitHub Copilot und VS Code (https://www.anthropic.com/news/donating-agent-skills-to-the-agentic-ai-foundation). opencode liest auch `.claude/skills/`; derselbe Skill läuft also in mehreren Werkzeugen.

<img src="https://assets.claude.com/10eadeae20d054c871c511c1b8529ad6d04860da.jpg" alt="Beispiel einer SKILL.md: Frontmatter mit name und description, darunter Markdown mit Overview und Quick Start" width="560" />

_Quelle: Anthropic, „Equipping agents for the real world with Agent Skills", 16.10.2025 (https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills), abgerufen am 10.12.2026._

### Typische Agentenfehler

| Fehler | Woran erkennbar | Gegenmittel |
| --- | --- | --- |
| erfundene Funktion oder Option | `ImportError` oder `AttributeError` beim ersten Lauf (Funktion oder Option existiert nicht) | Code ausführen, Tests laufen lassen |
| zu große Änderung | Diff berührt Dateien, die nicht zur Aufgabe gehören | „eine Aufgabe pro Schritt" in `AGENTS.md`, Diff lesen |
| still angepasster Test | erwarteter Wert im Test geändert, Test gelöscht oder übersprungen | Tests für den Agenten sperren, Reviewer prüft `test_*.py` |
| Sonderfall für den Test | Code gibt für die Testeingabe genau den erwarteten Wert zurück | Eigenschaften und mehrere Referenzwerte testen |

### TDD: Herkunft und Empfehlung für Agenten

TDD geht auf Kent Beck zurück („Test-Driven Development: By Example", 2002). Martin Fowler (Autor von Büchern zur Softwareentwicklung) fasst den Zyklus als „Red – Green – Refactor" zusammen (https://martinfowler.com/bliki/TestDrivenDevelopment.html).

<img src="https://thumb.wikimedia.org/wikipedia/commons/thumb/a/a2/Tdd-abstract.png/960px-Tdd-abstract.png" alt="TDD-Kreislauf: 1 fehlschlagenden Test schreiben (rot), 2 gerade genug Code, damit er besteht (grün), 3 Code verbessern (Refactor)" width="360" />

_Quelle: Kristijan Kralj, Wikimedia Commons (https://commons.wikimedia.org/wiki/File:Tdd-abstract.png), CC0, abgerufen am 10.12.2026._

Der Zyklus aus der Übung im Terminal, nachgestellt mit den Referenztests und der Referenz-`simulate.py` aus `examples/m03-agentic-coding/`: erst `12 failed`, nach der Implementierung `18 passed`. Mit dem Agenten variiert die Zahl der Tests.

<img src="../assets/images/m03/tdd-rot-gruen.png" alt="Terminal: pytest meldet mit den Referenztests zuerst 12 failed mit NotImplementedError, nach dem Einsetzen der Referenz-simulate.py statt Agenten-Code 18 passed" width="640" />

_Quelle: eigene Aufnahme, Kestrel-Projekt (Agentenschritt nachgestellt), 10.12.2026._

Anthropic empfahl am 18.04.2025 für Agenten: Tests aus Ein- und Ausgabepaaren schreiben, scheitern lassen, dann den Code schreiben lassen und ausdrücklich verbieten, die Tests zu ändern (Seite inzwischen umgezogen nach https://code.claude.com/docs/en/best-practices und umgeschrieben). Unit-Tests wie die aus der Übung sind die unterste Schicht der Absicherung; Sprachmodelle prüfen in Modul 5 ein Golden Set (feste Fragen mit erwarteten Antworten) und Regressionstests (prüfen, dass nach einer Änderung nichts schlechter geworden ist).

### Belege für still angepasste Tests

Belege für still angepasste Tests und Sonderfälle für den Test: Die System Card (Sicherheitsbericht des Herstellers zu einem Modell) zu Claude 3.7 Sonnet (Anthropic, 02/2025, Abschnitt 6, https://assets.anthropic.com/m/785e231869ea8b3b/original/claude-3-7-sonnet-system-card.pdf) beschreibt Sonderfälle für Testfälle bis zum Ändern der störenden Tests selbst. OpenAI zeigt am 10.03.2025 einen Agenten, der plant, die Prüffunktion „immer wahr" zurückgeben zu lassen (https://openai.com/index/chain-of-thought-monitoring/). Kent Beck (Begründer von TDD, siehe oben) nennt am 25.06.2025 als Warnzeichen jedes Abschalten oder Löschen von Tests (https://newsletter.kentbeck.com/p/augmented-coding-beyond-the-vibes).

## Spickzettel Modul 3

### opencode starten und prüfen

| Befehl | Wirkung |
| --- | --- |
| `set -a && source ../.env && set +a` | Variablen aus `../.env` (u. a. `CLOUD_API_KEY`) in die Shell laden; gilt bis zum Schließen des Terminals, nach jeder Änderung an `../.env` erneut ausführen |
| `opencode --standalone` | TUI im Arbeitsordner starten, als eigener Prozess mit dem geladenen Key |
| `opencode models --standalone` | verfügbare Modelle auflisten (`openrouter/…`, `ollama/…`) |
| `opencode run --standalone --auto -m ollama/granite4:micro "…"` | einen Auftrag ohne TUI an ein bestimmtes Modell schicken; `--auto` genehmigt die Rückfragen dieses Laufs |
| `opencode debug agents --standalone \| python -c "import json,sys; [print(a['id'], a['mode']) for a in json.load(sys.stdin)]"` | alle Agenten mit Rolle (`primary`, `subagent`) anzeigen; `--standalone` liest die Dateien frisch ein |
| `opencode debug agents --standalone \| python -c "import json,sys; [print(p['action'], p['resource'], p['effect']) for a in json.load(sys.stdin) if a['id']=='build' for p in a['permissions']]"` | Rechte eines Agenten anzeigen (`'build'` durch `'reviewer'` ersetzen für den Prüf-Agenten) |

### Eingaben in der TUI

| Eingabe | Wirkung |
| --- | --- |
| `/init` | eigener Befehl aus `.opencode/commands/init.md`: `AGENTS.md` schreiben oder verbessern |
| `/models` | Modell wechseln, z. B. auf `ollama/granite4:micro` |
| `@test-writer …` | Skill `test-writer` ausdrücklich laden |
| „Nutze den Subagenten reviewer, um … zu prüfen." | Prüf-Agent starten |
| Allow once / Allow always / Reject | Rückfrage beantworten: einmal, für dieses Muster immer, ablehnen |

### Dateien im Arbeitsordner

| Datei | Inhalt |
| --- | --- |
| `opencode.json` | Modell, Anbieter, `permissions` (letzte passende Regel gewinnt; `allow`, `ask`, `deny`) |
| `AGENTS.md` | Projektregeln: Befehle, Code-Regeln, Datenregel, Tests (TDD) |
| `.opencode/commands/<name>.md` | eigener Befehl `/<name>` |
| `.opencode/skills/<id>/SKILL.md` | Skill mit Frontmatter `name`, `description` |
| `.opencode/agents/<id>.md` | Custom Agent mit `description`, `mode`, `permissions`, darunter Systemprompt |

### TDD-Zyklus und pytest

| Schritt / Befehl | Wirkung |
| --- | --- |
| rot | Tests aus Referenzwerten schreiben, `pytest` meldet `failed` |
| grün | Agent implementiert, Tests bleiben unverändert, `pytest` meldet `passed` |
| refaktorieren | Code aufräumen, `pytest` bleibt grün |
| `pytest -q` | alle `test_*.py` im Ordner ausführen, kurze Ausgabe |
| `pytest -q test_simulate.py \| tail -4` | eine Testdatei, nur die letzten vier Zeilen |
| `@pytest.mark.parametrize` | denselben Test für mehrere Eingaben ausführen |
| `pytest.approx(x, abs=0.1)` | Kommazahlen mit Toleranz vergleichen |
| `pytest.raises(ValueError)` | erwarteten Fehler prüfen |
| `cp ../examples/m03-agentic-coding/test_simulate.py .` | Referenzstand der Tests zurückholen, falls der Agent sie geändert hat |
