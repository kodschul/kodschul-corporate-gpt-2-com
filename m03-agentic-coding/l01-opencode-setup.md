# Lab 3.1: Coding-Agent einrichten und Projektregeln

**Leitfragen:**

<details>
<summary>Was müsste ein Programm können, um eine Aufgabe wie „behebe den Fehler in Datei X" ohne Rückfrage zu erledigen?</summary>

Dateien lesen und ändern, Befehle wie Tests ausführen, das Ergebnis selbst prüfen und so lange weitermachen, bis der Fehler weg ist. Genau diese Schleife aus Planen, Handeln und Prüfen macht einen Coding-Agenten aus.

</details>

<details>
<summary>Was brauchen neue Kolleg:innen am ersten Tag über das eigene Projekt?</summary>

Wie man es startet und testet, welche Regeln im Code gelten und welche Daten tabu sind. Ein Agent braucht dieselben Angaben; sie stehen in der Datei `AGENTS.md`.

</details>

<details>
<summary>Welche Befehle sollte niemand ohne Rückfrage ausführen dürfen?</summary>

Alles, was Dateien ändert oder löscht, Software installiert, Daten verschickt oder Schlüssel liest. In opencode regelt das die Liste `permissions` in `opencode.json`.

</details>

- Ein Coding-Agent ist ein Sprachmodell in einer Schleife mit Werkzeugen: Er liest Dateien, ändert sie, führt Befehle aus und prüft das Ergebnis selbst.
- opencode 2.x erlaubt ohne eigene Regeln alles ohne Rückfrage. Im Kurs fragt der Agent deshalb vor jeder Änderung und jedem Shell-Befehl.
- `AGENTS.md` ist die Einarbeitung für den Agenten: Befehle, Code-Regeln, Datenregel. Ändern muss sie das Team, nicht der Agent.

## Begriffe

| Begriff | Bedeutung |
| --- | --- |
| Coding-Agent | Programm, das ein Sprachmodell (LLM, Lab 1.1) mit Werkzeugen verbindet und eine Programmieraufgabe in mehreren Schritten selbst erledigt; wie eine Fachkraft, die nicht nur Tipps gibt, sondern selbst am Rechner arbeitet |
| Werkzeug (Tool) | Fähigkeit, die das Programm dem Modell anbietet, z. B. „Datei lesen", „Datei ändern", „Shell-Befehl (Befehl im Terminal) ausführen"; das Modell wählt, das Programm führt aus |
| Agenten-Schleife | Wiederholung aus Plan → Werkzeug nutzen → Ergebnis prüfen, bis die Aufgabe erledigt ist |
| opencode | Open-Source-Coding-Agent für das Terminal (Open Source: Quellcode öffentlich einsehbar; MIT-Lizenz: freie Nutzung, auch kommerziell); arbeitet mit vielen Modellanbietern, auch mit Ollama |
| TUI | Terminal User Interface: Bedienoberfläche im Terminal mit Eingabezeile und Statuszeile, ohne Fenster |
| Agent `build` / `plan` | eingebaute Hauptagenten von opencode: `build` arbeitet (ändert, führt aus), `plan` liest nur und plant |
| `opencode.json` | Konfigurationsdatei von opencode im Arbeitsordner: Modell, Anbieter, Rechte |
| Rechte (`permissions`) | Liste von Regeln „Aktion + Datei/Befehl → `allow` (erlaubt), `ask` (Rückfrage), `deny` (verboten)"; die letzte passende Regel gewinnt |
| `AGENTS.md` | Markdown-Datei mit Projektregeln, die der Agent bei jeder Aufgabe liest; offenes Format, das viele Agenten verstehen |
| Befehl `/init` | Kurzbefehl in der opencode-TUI; im Kurs ein eigener Befehl aus `.opencode/commands/init.md`, der `AGENTS.md` schreibt |
| Diff | Gegenüberstellung alt/neu einer Datei: entfernte Zeilen mit `-`, neue mit `+` |
| pytest | Python-Testwerkzeug (bekannt aus Lab 2.3): sucht Dateien `test_*.py`, führt darin jede Funktion `test_…` aus und meldet `passed` oder `failed` |

## Coding-Agenten: Autovervollständigung, Chat und Agent

Drei Stufen, wie ein Sprachmodell beim Programmieren hilft:

| Stufe | Was passiert | Wer handelt | Beispiel |
| --- | --- | --- | --- |
| Autovervollständigung | Modell schlägt die nächsten Zeichen oder Zeilen im Editor vor | Mensch tippt, Modell ergänzt | Tab übernimmt einen Vorschlag |
| Chat | Modell beantwortet Fragen und liefert Code als Text | Mensch kopiert und führt aus | „Wie rechne ich km/h in m/s um?" |
| Agent | Modell liest Dateien, ändert sie, führt Tests aus und prüft das Ergebnis | Programm führt aus, Mensch gibt frei | „Lege `units.py` mit Test an und lass `pytest` laufen." |

Der Agent arbeitet in einer Schleife. Das Modell entscheidet je Schritt, welches Werkzeug es braucht; opencode führt das Werkzeug aus und gibt das Ergebnis (Dateiinhalt, Testausgabe, Fehlermeldung) als neuen Kontext zurück:

```mermaid
flowchart LR
  A[Aufgabe] --> B[Plan: nächster Schritt]
  B --> C[Werkzeug: lesen, ändern, ausführen]
  C --> D[Ergebnis prüfen: Testausgabe, Fehler]
  D -->|nicht fertig| B
  D -->|fertig| E[Antwort und Änderungen]
```

<img src="https://assets.claude.com/ecba32d35b19d94e892c3c89c3bf59b130e25eb0.png" alt="Agenten-Schleife: Mensch gibt Aufgabe an LLM-Aufruf, LLM-Aufruf löst Aktion in der Umgebung aus, Rückmeldung geht zurück an das LLM, gestrichelter Pfeil zu Stop" width="640" />

_Quelle: Anthropic, „Building effective agents", 19.12.2024 (https://www.anthropic.com/engineering/building-effective-agents), abgerufen am 10.12.2026._

Werkzeuge am Markt (Stand 12/2026):

| Werkzeug | Seit | Projektregeln | Modelle |
| --- | --- | --- | --- |
| Claude Code (Anthropic, Agent im Terminal) | allgemein verfügbar 22.05.2025 | `CLAUDE.md`; liest `AGENTS.md`, wenn keine `CLAUDE.md` existiert (ab v2.1.277) | Claude |
| GitHub Copilot (KI-Assistent von GitHub), Agent-Modus im Editor VS Code | Vorschau 06.02.2025, stabil ab 04.04.2025 | `AGENTS.md` u. a. | mehrere Anbieter |
| OpenAI Codex CLI (Agent im Terminal) | 16.04.2025, Apache 2.0 | `AGENTS.md` (Obergrenze 32 KiB, etwa 32 000 Zeichen) | OpenAI |
| opencode (Agent im Terminal) | Version 2.0.0 am 11.09.2026, aktuell 2.5.1 (09.12.2026), MIT | `AGENTS.md`, Ersatz `CLAUDE.md` | beliebige Anbieter, auch Ollama lokal |

_Quellen: [Anthropic, Claude 4](https://www.anthropic.com/news/claude-4) · [Claude Code Memory](https://code.claude.com/docs/en/memory) · [GitHub Blog, Agent-Modus](https://github.blog/news-insights/product-news/github-copilot-the-agent-awakens/) · [GitHub Blog, Agent-Modus stabil](https://github.blog/news-insights/product-news/github-copilot-agent-mode-activated/) · [OpenAI Codex](https://github.com/openai/codex) · [opencode](https://github.com/anomalyco/opencode), abgerufen am 10.12.2026._

<img src="https://raw.githubusercontent.com/anomalyco/opencode/7cfe71d1c33f861f7819e6d691dc93f15b213f9d/services/site/public/v1/docs/assets/lander/screenshot.png" alt="opencode-TUI: Aufgabe in der Eingabezeile, darüber Werkzeugaufrufe Grep, Glob und Read auf Projektdateien, unten die Statuszeile mit Agent Build und Modell" width="560" />

_Quelle: opencode-README (https://github.com/anomalyco/opencode), MIT, abgerufen am 10.12.2026._

opencode passt zum Kurs aus drei Gründen: Open Source, läuft im Terminal, und dasselbe Werkzeug spricht OpenRouter (Cloud) und Ollama (lokal) an. Im Kurs arbeitet der Agent mit dem Cloud-Modell `mistralai/mistral-small-2603`, weil der Kurscode laut `DATA_POLICY.md` (Lab 2.3) „intern" ist und in die Cloud darf. Vertraulicher Code bleibt im Haus: `providers.ollama.settings.baseURL` zeigt dann auf den eigenen Ollama-Server (mit `/v1` am Ende), z. B. mit GPT-OSS (Lab 2.1).

## opencode.json: Modell, Anbieter und Rechte

opencode liest `opencode.json` im Arbeitsordner (JSON: Textformat aus Schlüsseln und Werten, aufgebaut wie ein Python-dict; Format V2 laut https://opencode.ai/docs/config, Stand opencode 2.5.1). So sieht die Datei nach dieser Übung aus:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "model": "openrouter/mistralai/mistral-small-2603",
  "providers": {
    "openrouter": {
      "settings": { "apiKey": "{env:CLOUD_API_KEY}" }
    },
    "ollama": {
      "settings": { "baseURL": "http://127.0.0.1:11434/v1" }
    }
  },
  "permissions": [
    { "action": "read", "resource": "*", "effect": "allow" },
    { "action": "glob", "resource": "*", "effect": "allow" },
    { "action": "grep", "resource": "*", "effect": "allow" },
    { "action": "skill", "resource": "*", "effect": "allow" },
    { "action": "read", "resource": "*.env", "effect": "deny" },
    { "action": "edit", "resource": "*", "effect": "ask" },
    { "action": "shell", "resource": "*", "effect": "ask" }
  ]
}
```

| Feld | Bedeutung |
| --- | --- |
| `$schema` | Adresse der Formatbeschreibung; der Editor prüft damit die Datei (ignorierbar) |
| `model` | Standardmodell als `anbieter/modell` |
| `providers.openrouter.settings.apiKey` | `{env:CLOUD_API_KEY}` liest den Key aus der Umgebung; der Key steht nie in der Datei |
| `providers.ollama.settings.baseURL` | Adresse des lokalen Ollama (OpenAI-kompatibel, Lab 1.1); Ollama-Modelle erscheinen als `ollama/<name>` |
| `permissions` | Regeln von oben nach unten; die **letzte** passende Regel gewinnt |

Die Aktionen: `read` (Datei lesen), `glob` (Dateien nach Muster finden, z. B. `*.py`), `grep` (Text in Dateien suchen), `skill` (Anleitung laden, Lab 3.2), `edit` (Datei anlegen oder ändern), `shell` (Befehl im Terminal ausführen). `"resource": "*"` heißt „jede Datei bzw. jeder Befehl". Die Regel `read *.env deny` steht nach `read * allow` und gewinnt deshalb für `.env`: Der Agent liest den Key nie.

Ohne eigene Regeln gilt in opencode 2.x die Basisregel `* * allow`: Der Agent ändert Dateien und führt Befehle aus, ohne zu fragen; nur `.env` lesen löst eine Rückfrage aus (https://opencode.ai/docs/permissions, Stand 12/2026). Bei `ask` zeigt opencode eine Rückfrage mit drei Antworten: **Allow once** (einmal erlauben), **Allow always** (für dieses Muster im Projekt merken), **Reject** (ablehnen). Die eigenen Regeln hängt opencode an seine eingebauten an:

<img src="../assets/images/m03/opencode-rechte.png" alt="Terminal: opencode debug agents --standalone zeigt die Rechte des Agenten build zweimal; vorher mit der Starter-opencode.json die eingebauten Regeln plus fünf eigene (read, glob, grep, skill allow und read .env deny), nachher zusätzlich edit ask und shell ask, also sieben eigene Regeln" width="640" />

_Quelle: eigene Aufnahme, Kestrel-Projekt, 10.12.2026 (opencode 2.5.1, oben Starter `m03-l01-opencode.json`, unten Stand nach Aufgabe 3)._

## AGENTS.md und Tests mit pytest

`AGENTS.md` liegt im Arbeitsordner. opencode lädt alle `AGENTS.md` vom Arbeitsordner aufwärts und gibt sie dem Modell bei jeder Aufgabe mit (https://opencode.ai/docs/instructions/, Stand 12/2026). Das Format ist offen: Seit 09.12.2025 betreut die Agentic AI Foundation (Stiftung unter dem Dach der Linux Foundation für offene Agenten-Standards) `AGENTS.md`; Codex, opencode, der KI-Editor Cursor und GitHub Copilot lesen die Datei (https://agents.md/). Die Kestrel-Fassung nach dieser Übung:

```markdown
# KestrelGPT – Arbeitsordner

Assistent und Missions-Toolchain für die Vermessungsdrohne KX-4 (Kursprojekt, nur Dummy-Daten).

## Befehle

- Skripte starten: `python <skript>.py` (in diesem Ordner, venv aktiv)
- Tests: `pytest -q`
- Konfiguration: `config.yaml` (Endpunkt, Temperatur), Adressen und Key in `../.env`

## Code-Regeln

- Python 3.12, Typ-Hinweise bei allen Funktionen, kurze deutsche Kommentare.
- Modelle nur über `kestrel.llm.chat()` ansprechen, nie direkt mit Adresse oder Key.
- Kleine Änderungen, eine Aufgabe pro Schritt; neue Funktionen bekommen einen Test in `test_<modul>.py`.

## Datenregel

- `DATA_POLICY.md` beachten: „vertraulich" nur an `local`, „geheim" an kein Modell (`router.route`).
- Keine echten Firmendaten, keine Keys in Dateien; `.env` nie lesen oder ausgeben.
```

- **Typ-Hinweise** sind Angaben wie `def km_to_m(km: float) -> float`: Sie sagen Mensch und Agent, welche Werte hineingehen und herauskommen.
- `/init` ist in der Dokumentation von opencode 2.x nicht mehr beschrieben (Stand 10.12.2026). Der Kurs liefert ihn deshalb als eigenen Befehl: Jede Datei `.opencode/commands/<name>.md` wird zum Befehl `/<name>`; ihr Text ist der Auftrag an den Agenten.
- pytest ist das Sicherheitsnetz für Agentenarbeit: Der Agent schreibt eine Funktion und einen Test, `pytest -q` zeigt `passed` oder `failed`. Ein grüner Test ist ein Beleg, eine Beteuerung des Agenten nicht.

## Typische Fehler

| Symptom | Ursache | Lösung |
| --- | --- | --- |
| `Error: No cookie auth credentials found`, fehlender Key oder 401 | Key nicht in der Shell geladen, oder der Hintergrunddienst von opencode wurde ohne Key gestartet | `set -a && source ../.env && set +a` ausführen, dann `opencode --standalone` (eigener Prozess statt Hintergrunddienst) |
| Agent ändert Dateien ohne Rückfrage | `permissions` fehlt in `opencode.json` (opencode 2.x erlaubt sonst alles) | Aufgabe 3 erledigen, opencode neu starten |
| `/init` unbekannt | `init.md` nicht unter `.opencode/commands/` | `mkdir -p .opencode/commands` und Starter erneut kopieren |
| Key eingetragen, trotzdem `No cookie auth credentials found` oder 401 | Terminal hat die alten Werte aus `../.env` geladen | `set -a && source ../.env && set +a` erneut ausführen oder neues Terminal |
| Agent mit `ollama/granite4:micro` schreibt Code nur in den Chat | kleines Modell ruft Werkzeuge nicht zuverlässig auf | für Agentenarbeit ein großes Modell wählen (`/models`) |
| `pytest -q` läuft lange oder zeigt Tests aus `tests/test_project.py` | Befehl im Projektordner statt in `playground/` gestartet | `cd playground`, dann erneut |

## Fazit

- Ein Coding-Agent ist eine Schleife aus Plan, Werkzeug und Prüfung; opencode führt die Werkzeuge aus.
- Rechte gehören in `opencode.json`: lesen erlaubt, ändern und ausführen nur nach Rückfrage, `.env` nie.
- `AGENTS.md` macht Befehle, Code-Regeln und Datenregel für jeden Agenten verbindlich.

Die Übung richtet opencode im Arbeitsordner ein und lässt den Agenten die erste geprüfte Änderung machen.

## Übung: opencode im Kestrel-Projekt einrichten

**Dauer:** ca. 20 Minuten
**Ändert die Kestrel-Projektbasis?** Ja — `opencode.json`, `AGENTS.md`, `units.py`, `test_units.py`; Lab 3.2 baut darauf auf.

### Vorbereitung

Im Terminal aus dem Vor-Lab weiterarbeiten (Ordner `playground/`, venv aktiv). In einem neuen Terminal zuerst:

```bash
cd ~/project              # Projektordner; auf dem eigenen Rechner: Ordner project/ der Kursunterlagen
source .venv/bin/activate
cd playground
```

Wiedereinstieg, nur wenn Modul 2 fehlt:

```bash
cp -r ../examples/m02-models-security/. .
```

Lege die Ordner an, kopiere die zwei Starter und lass opencode die Modelle auflisten. Die Zeile mit `set -a` lädt die Variablen aus `../.env` (darunter `CLOUD_API_KEY`) in die Shell, damit opencode den Key findet:

```bash
mkdir -p .opencode/commands
cp ../starters/m03-l01-opencode.json opencode.json
cp ../starters/m03-l01-init.md .opencode/commands/init.md
set -a && source ../.env && set +a
opencode models --standalone | grep -E "ollama|openrouter/mistralai/mistral-small-2603"
```

Die Werte aus `../.env` gelten in diesem Terminal, bis es geschlossen wird; nach jeder Änderung an `../.env` den Befehl `set -a && source ../.env && set +a` erneut ausführen.

Erwartete Ausgabe (Beispiel):

```text
ollama/gemma3:1b
ollama/gemma3:270m
ollama/granite4:micro
openrouter/mistralai/mistral-small-2603
```

opencode kennt damit das Cloud-Modell aus `opencode.json` und findet die lokalen Ollama-Modelle von selbst. Starte die TUI im Arbeitsordner:

```bash
opencode --standalone
```

`--standalone` startet opencode als eigenen Prozess dieser Shell, der den geladenen Key sieht (ohne die Option verbindet sich opencode mit einem Hintergrunddienst, der beim ersten Start ohne Key entstanden sein kann). Die Statuszeile zeigt den Agenten `Build` und das Modell `mistral-small-2603`.

### Aufgaben

#### Aufgabe 1: Projekt erklären lassen

Tippe in die Eingabezeile von opencode:

```text
Erkläre dieses Projekt in fünf Sätzen: Welche Dateien gibt es, und wozu dient router.py?
```

Erwartete Ausgabe (Beispiel, variiert je Modell): Über der Antwort stehen die Werkzeugaufrufe (Dateien finden und lesen), die Antwort nennt `router.py`, `DATA_POLICY.md` und die Datenklassen aus Lab 2.3.

#### Aufgabe 2: Einheitenumrechnung samt Test erzeugen lassen

Gib diesen Auftrag ein und beobachte, ob opencode vor dem Anlegen der Dateien fragt:

```text
Lege units.py mit km_to_m, m_to_km, kmh_to_ms und ms_to_kmh an (mit Typ-Hinweisen) und dazu test_units.py mit pytest-Tests. Führe danach pytest -q aus.
```

Prüfe die Änderung in der TUI und öffne `units.py` im Editor. Die TUI belegt das erste Terminal; öffne deshalb ein zweites Terminal und führe dort aus:

```bash
cd ~/project              # Projektordner; auf dem eigenen Rechner: Ordner project/ der Kursunterlagen
source .venv/bin/activate
cd playground
pytest -q
```

Erwartete Ausgabe (Beispiel; drei Router-Tests aus Lab 2.3 plus die Tests des Agenten, Anzahl variiert):

```text
......                                                                   [100%]
6 passed in 0.01s
```

#### Aufgabe 3: Rechte eintragen

Beende opencode (`Strg+C`). Der Starter enthält in `permissions` schon fünf Regeln: vier Leseregeln (`read`, `glob`, `grep`, `skill`) und `read *.env deny`. Ergänze am Ende der Liste die zwei Regeln `{ "action": "edit", "resource": "*", "effect": "ask" }` und `{ "action": "shell", "resource": "*", "effect": "ask" }` (Komma nach der bisher letzten Regel nicht vergessen). Prüfe danach die Rechte des Agenten `build` (im zweiten Terminal oder nach dem Beenden der TUI):

```bash
opencode debug agents --standalone | python -c "import json,sys; [print(p['action'], p['resource'], p['effect']) for a in json.load(sys.stdin) if a['id']=='build' for p in a['permissions']]"
```

`opencode debug agents` gibt alle Agenten als JSON aus; der Python-Einzeiler sucht darin den Agenten `build` und druckt je Regel eine Zeile mit Aktion, Ziel und Wirkung. `--standalone` liest `opencode.json` frisch ein; ohne die Option antwortet der Hintergrunddienst und zeigt direkt nach einer Änderung manchmal noch die alten Regeln.

Erwartete Ausgabe (Beispiel):

```text
* * allow
read *.env ask
read *.env.* ask
read *.env.example allow
question * allow
read * allow
glob * allow
grep * allow
skill * allow
read *.env deny
edit * ask
shell * ask
browser * deny
skill browser deny
```

#### Aufgabe 4: AGENTS.md mit /init erzeugen und ergänzen

Starte `opencode --standalone`, tippe `/init` und bestätige die Rückfrage zum Schreiben von `AGENTS.md` mit **Allow once**. Öffne `AGENTS.md` im Editor und ergänze, was fehlt: den Testbefehl `pytest -q`, die Regel „Typ-Hinweise bei allen Funktionen" und einen Verweis auf `DATA_POLICY.md`.

Erwartete Ausgabe (Beispiel, Wortlaut variiert je Modell): opencode fragt vor dem Schreiben von `AGENTS.md`; danach enthält die Datei die Abschnitte Projekt, Befehle, Code-Regeln und Datenregel mit höchstens 30 Zeilen.

#### Aufgabe 5: Lokales Modell granite4:micro als Agent testen

Beende opencode und stelle dieselbe Art Aufgabe an das lokale Modell `granite4:micro`:

```bash
opencode run --standalone --auto -m ollama/granite4:micro "Lege units2.py mit der Funktion km_to_m(km: float) -> float an."
ls units2.py
```

Erwartete Ausgabe (Beispiel, variiert je Lauf; die letzte Zeile lautet unter Linux `ls: cannot access 'units2.py'…`):

````text
> build · granite4:micro
```python
def km_to_m(km: float) -> float:
    """Convert kilometers to meters."""
    return km * 1000
```
ls: units2.py: No such file or directory
````

Das 3B-Modell schreibt den Code nur in die Antwort, statt das Werkzeug „Datei anlegen" aufzurufen. `opencode run` schickt einen einzelnen Auftrag ohne TUI; `-m` wählt das Modell. `--auto` genehmigt die Rückfragen dieses einen Laufs (außer `deny`-Regeln), denn ohne TUI ließe sich `edit * ask` nicht bestätigen; so macht nur das Modell den Unterschied. In der TUI wechselt `/models` das Modell auf dieselbe Weise.

### Checkpoint

- `opencode models` listet `openrouter/mistralai/mistral-small-2603` und die drei Ollama-Modelle.
- `pytest -q` meldet nur `passed`, darunter die Tests aus `test_units.py`.
- Die Rechte von `build` enden mit `edit * ask` und `shell * ask` vor den eingebauten `browser`-Regeln.
- `AGENTS.md` enthält `pytest -q`, Typ-Hinweise und `DATA_POLICY.md`.

### Abschlusskriterien

- `opencode.json` mit sieben Regeln unter `permissions`, `AGENTS.md` mit Projektsatz und den Abschnitten Befehle, Code-Regeln, Datenregel, `units.py` und `test_units.py` liegen in `playground/`.
- opencode fragt vor jeder Dateiänderung.

### Erweiterung

Erlaube `pytest` ohne Rückfrage: Ergänze als letzte Regel `{ "action": "shell", "resource": "pytest *", "effect": "allow" }` und prüfe mit dem Befehl aus Aufgabe 3, dass sie nach `shell * ask` steht.

### Fallback

- Kein Cloud-Zugang: Kopiere das Ergebnis aus dem Beispiel und mache mit Aufgabe 3 weiter: `cp ../examples/m03-agentic-coding/units.py ../examples/m03-agentic-coding/test_units.py ../examples/m03-agentic-coding/AGENTS.md .` Aufgabe 3 und 5 laufen ohne Cloud. Diese `AGENTS.md` enthält schon den Abschnitt „Tests (TDD)" aus Lab 3.2; dort Aufgabe 3 überspringen.
- opencode startet nicht: Die fertigen Dateien liegen in `../examples/m03-agentic-coding/` (`opencode.json`, `AGENTS.md`, `units.py`, `test_units.py`).

## Lösung

### Aufgabe 1: Projekt erklären lassen

<details>
<summary>Lösung Aufgabe 1</summary>

Die Antwort variiert je Modell. Eine gute Antwort nennt die Skripte aus Modul 1 und 2 (`hello_llm.py`, `compare_models.py`, `assistant.py`, `attack_test.py`), den Router `router.py` mit `route(data_class)` und die Regel aus `DATA_POLICY.md` („vertraulich" → `local`, „geheim" → abgelehnt). In der TUI stehen davor die Werkzeugaufrufe zum Finden und Lesen der Dateien: Der Agent erklärt das Projekt aus den Dateien, nicht aus dem Gedächtnis.

</details>

### Aufgabe 2: Einheitenumrechnung samt Test erzeugen lassen

<details>
<summary>Lösung Aufgabe 2</summary>

opencode legt die Dateien ohne Rückfrage an: Für `edit` und `shell` gibt es noch keine eigene Regel, also gilt die Basisregel `* * allow`. Ein geprüftes Ergebnis (`../examples/m03-agentic-coding/units.py`):

```python
"""Einheitenumrechnung für Missionsdaten (Lab 3.1, vom Coding-Agenten erzeugt und geprüft)."""


def km_to_m(km: float) -> float:
    """Kilometer in Meter."""
    return km * 1000


def m_to_km(m: float) -> float:
    """Meter in Kilometer."""
    return m / 1000


def kmh_to_ms(kmh: float) -> float:
    """Kilometer pro Stunde in Meter pro Sekunde."""
    return kmh / 3.6


def ms_to_kmh(ms: float) -> float:
    """Meter pro Sekunde in Kilometer pro Stunde."""
    return ms * 3.6
```

`test_units.py` mit drei Tests; `pytest.approx` vergleicht Kommazahlen mit kleiner Toleranz, weil `43.2 / 3.6` nicht exakt `12.0` ergibt:

```python
"""Tests für units.py (Lab 3.1, vom Coding-Agenten erzeugt)."""

import pytest

from units import km_to_m, kmh_to_ms, m_to_km, ms_to_kmh


def test_km_und_m():
    assert km_to_m(1.5) == 1500
    assert m_to_km(250) == 0.25


def test_geschwindigkeit():
    assert kmh_to_ms(43.2) == pytest.approx(12.0)
    assert ms_to_kmh(12) == pytest.approx(43.2)


def test_hin_und_zurueck():
    assert m_to_km(km_to_m(7.3)) == pytest.approx(7.3)
```

```text
$ pytest -q
......                                                                   [100%]
6 passed in 0.01s
```

Prüfpunkte im Diff: Typ-Hinweise vorhanden, Faktor 3,6 zwischen km/h und m/s, keine weiteren Dateien geändert.

</details>

### Aufgabe 3: Rechte eintragen

<details>
<summary>Lösung Aufgabe 3</summary>

Die zwei neuen Zeilen am Ende von `permissions`:

```json
    { "action": "read", "resource": "*.env", "effect": "deny" },
    { "action": "edit", "resource": "*", "effect": "ask" },
    { "action": "shell", "resource": "*", "effect": "ask" }
```

`opencode.json` ist damit vollständig wie im Theorieteil. Die Reihenfolge zählt: `read *.env deny` steht nach `read * allow`, sonst dürfte der Agent `.env` lesen. Die Ausgabe von `opencode debug agents --standalone` zeigt die eigenen sieben Regeln zwischen den eingebauten Regeln (`* * allow` am Anfang, `browser` am Ende). Für `edit` und `shell` passt zuletzt `ask`, also fragt opencode.

</details>

### Aufgabe 4: AGENTS.md mit /init erzeugen und ergänzen

<details>
<summary>Lösung Aufgabe 4</summary>

Der Befehl `/init` schickt den Text aus `.opencode/commands/init.md` als Auftrag an den Agenten:

```markdown
---
description: AGENTS.md für dieses Projekt erzeugen oder verbessern
---

Lies die wichtigsten Dateien dieses Arbeitsordners (Python-Skripte, config.yaml, Tests, DATA_POLICY.md) und schreibe eine kurze AGENTS.md auf Deutsch mit diesen Abschnitten: Projekt (ein Satz), Befehle (wie Skripte und Tests gestartet werden), Code-Regeln, Datenregel. Gibt es schon eine AGENTS.md, verbessere sie, statt sie zu ersetzen. Höchstens 30 Zeilen.
```

`description` erscheint in der Befehlsliste der TUI. Die ergänzte `AGENTS.md` entspricht dem Stand im Theorieteil (`../examples/m03-agentic-coding/AGENTS.md` ohne den Abschnitt „Tests (TDD)", der in Lab 3.2 dazukommt). Die drei Ergänzungen von Hand sind Pflicht, weil sie Teamregeln sind, die der Agent aus dem Code nicht ablesen kann.

</details>

### Aufgabe 5: Lokales Modell granite4:micro als Agent testen

<details>
<summary>Lösung Aufgabe 5</summary>

`granite4:micro` (3B Parameter, CPU) gibt den Code als Text aus, `units2.py` entsteht nicht, obwohl `--auto` das Anlegen erlaubt hätte (geprüft am 10.12.2026 mit opencode 2.5.1). Ein Agent braucht ein Modell, das Werkzeugaufrufe zuverlässig im richtigen Format erzeugt; das leisten erst größere Modelle. Für vertraulichen Code heißt das: ein großes Modell auf dem eigenen Server (z. B. GPT-OSS, Lab 2.1), eingetragen über `providers.ollama.settings.baseURL`.

</details>

### Erweiterung

<details>
<summary>Lösung Erweiterung</summary>

```json
{ "action": "shell", "resource": "pytest *", "effect": "allow" }
```

Als letzte Regel in `permissions`: Für `pytest -q` passt sie zuletzt und erlaubt den Befehl; jeder andere Shell-Befehl trifft weiter auf `shell * ask`.

</details>
