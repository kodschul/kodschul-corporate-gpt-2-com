# Setup und Installation

In der Kursumgebung ist alles vorinstalliert: Python 3.12, Ollama mit den Kursmodellen, opencode, Node.js, das Projekt und alle Pakete. Dieser Abschnitt erklärt, was wo liegt, wie der Setup-Check läuft und wie das Projekt auf einem eigenen Rechner oder Server nachgebaut wird.

Der **Projektordner** liegt in der Schulungs-VM unter `~/project`, auf dem eigenen Rechner im Ordner `project/` der heruntergeladenen Kursunterlagen. Alle Befehle der Labs beginnen dort.

## Bausteine der Kursumgebung

| Baustein | Was es ist | Wofür im Kurs |
| --- | --- | --- |
| **Python 3.12** mit virtueller Umgebung `.venv` | eigene Paketsammlung nur für dieses Projekt, getrennt vom System-Python | alle Skripte |
| **Ollama** | Programm, das Sprachmodelle auf dem eigenen Rechner ausführt und über eine Web-Schnittstelle (API) anbietet, Adresse `http://localhost:11434` | lokale Modelle ohne Internet |
| `granite4:micro` | Granite 4 Micro von IBM, 3 Mrd. Parameter (gelernte Zahlen), ca. 2,1 GB | lokales Arbeitsmodell |
| `gemma3:1b` | Gemma 3 mit 1 Mrd. Parametern von Google, ca. 0,8 GB | zweites lokales Modell, Prüfer in Lab 5.3 |
| `granite-embedding:278m` | Embedding-Modell: macht aus Text eine Liste von 768 Zahlen, mehrsprachig inkl. Deutsch, ca. 0,6 GB | Suche in der Doku ab Lab 1.2 |
| `gemma3:270m` | kleinstes Gemma-3-Modell, ca. 0,3 GB | Varianten-Vergleich und Fine-Tuning in Lab 8.1 |
| **OpenRouter** | Cloud-Dienst, der viele Modellanbieter hinter einer Adresse und einem Schlüssel bündelt; gleiche Schnittstelle wie Ollama | große Cloud-Modelle |
| **opencode** | Coding-Agent im Terminal (Open Source), liest und ändert Code nach Rückfrage | ab Lab 3.1 |
| **Node.js** mit `npx` | JavaScript-Laufzeit; `npx` startet ein Werkzeug ohne Installation | MCP Inspector in Lab 7.2 |

Ollama und OpenRouter sprechen dieselbe Schnittstelle (OpenAI-kompatibel: gleicher Aufbau der Anfrage wie bei der OpenAI-API). Deshalb wechselt ein Skript zwischen lokal und Cloud nur über Adresse, Modellname und Schlüssel (in `.env`: `LOCAL_BASE_URL`, `LOCAL_MODEL` bzw. `CLOUD_BASE_URL`, `CLOUD_MODEL`, `CLOUD_API_KEY`); `endpoint` in `config.yaml` wählt die Kombination.

## Konfiguration in `.env` und `config.yaml`

| Datei | Inhalt | Wer ändert sie |
| --- | --- | --- |
| `project/.env` | Adressen, Modellnamen, OpenRouter-Schlüssel `CLOUD_API_KEY`, Modus `LLM_MODE` | einmal beim Einrichten; wird nie geteilt oder versioniert |
| `project/.env.example` | Vorlage für `.env` ohne Schlüssel | niemand |
| `playground/config.yaml` | Einstellungen des eigenen Assistenten: Endpunkt, Prompt, Anzahl Quellen | in den Labs |

Die Endpunkte (benannte Kombination aus Adresse und Modell) im Kurs:

| Endpunkt | Modell | Wo es läuft |
| --- | --- | --- |
| `local` | `granite4:micro` | Ollama auf dem eigenen Rechner |
| `judge_local` | `gemma3:1b` | Ollama auf dem eigenen Rechner |
| `cloud` | `mistralai/mistral-small-2603` (Mistral Small 4) | OpenRouter |
| `cloud_small` | `mistralai/ministral-8b-2512` | OpenRouter |
| `reasoning` | `openai/gpt-oss-120b` (Reasoning-Modell: denkt vor der Antwort in Zwischenschritten) | OpenRouter |

_Modell-IDs und Preise: [openrouter.ai/api/v1/models](https://openrouter.ai/api/v1/models), abgerufen am 10.12.2026._

Bei jedem Cloud-Aufruf (`hello_llm.py`, `reasoning.py` und alle Skripte mit `kestrel.llm.chat`) sendet das Projekt die Einstellung `provider.data_collection = "deny"`: OpenRouter leitet die Anfrage dann nur an Anbieter weiter, die Eingaben weder speichern noch zum Training nutzen ([OpenRouter Provider Routing](https://openrouter.ai/docs/features/provider-routing), abgerufen am 10.12.2026). Im Kurs gehen trotzdem nur erfundene Daten an die Cloud.

## Setup-Check

Öffne ein Terminal (Bash) und führe aus:

```bash
cd ~/project              # Projektordner; auf dem eigenen Rechner: Ordner project/ der Kursunterlagen
source .venv/bin/activate
python check_env.py
```

Erwartete Ausgabe (gekürzt):

```text
✓ Python 3.12.13 (mindestens 3.12)
✓ .env vorhanden (sonst: cp .env.example .env)
✓ Paket openai
...
✓ Ollama erreichbar unter http://localhost:11434
✓ Ollama-Modell granite4:micro (LOCAL_MODEL)  ->  sonst: ollama pull granite4:micro
✓ Ollama-Modell gemma3:1b (LOCAL_JUDGE_MODEL)  ->  sonst: ollama pull gemma3:1b
✓ Ollama-Modell granite-embedding:278m (EMBED_MODEL)  ->  sonst: ollama pull granite-embedding:278m
✓ Ollama-Modell gemma3:270m (Lab 8.1, Varianten-Vergleich)  ->  sonst: ollama pull gemma3:270m
✓ OpenRouter antwortet mit mistralai/mistral-small-2603 (HTTP 200)
✓ Werkzeug node (MCP Inspector, Lab 7.2)
✓ Werkzeug npx (MCP Inspector, Lab 7.2)
✓ Werkzeug opencode (Coding-Agent, ab Lab 3.1)

Alles bereit.
```

Jede Zeile mit `✗` nennt die Abhilfe direkt dahinter. Ohne Schlüssel erscheint `✗ CLOUD_API_KEY fehlt in .env`; dann den Schlüssel in `.env` eintragen.

## Arbeitsweise in den Labs

```bash
cd playground                                 # aus dem Projektordner: einziger Arbeitsordner
cp ../starters/m01-l01-hello_llm.py hello_llm.py   # Starter des Labs holen
python hello_llm.py                           # läuft sofort, zeigt offene TODO(Aufgabe n)
```

- `starters/`: Startdatei je Lab mit Lücken `TODO(Aufgabe n)`; der Zielname steht in Zeile 1.
- `examples/<modul>/`: fertiger Stand des Arbeitsordners nach dem Modul, zum Vergleichen und zum Wiedereinstieg.
- Wiedereinstieg zu Beginn eines Moduls: `cp -r ../examples/<vormodul>/. .`; ab Modul 5 danach einmal `python ingest.py` (baut den Suchindex neu).
- In jedem neuen Terminal zuerst `cd ~/project`, `source .venv/bin/activate`, `cd playground` (auf dem eigenen Rechner statt `~/project` der Ordner `project/` der Kursunterlagen).
- Ohne Netz oder Schlüssel: `LLM_MODE=replay python <skript>.py` spielt aufgezeichnete Antworten ab (ab Lab 2.1; Lab 1.x: Replay-Server, siehe Fallback in Lab 1.1).

Alle Startdateien und Wiedereinstiege je Lab: [`project/README.md`](project/README.md).

## Nachbau auf eigenem Rechner oder Server

Getestet auf macOS (Apple Silicon) und Linux mit Bash, Python 3.12, Stand 10.12.2026.

1. Installiere Ollama ([ollama.com/download](https://ollama.com/download); macOS mit Homebrew: `brew install ollama && brew services start ollama`).
2. Lade die Kursmodelle:

   ```bash
   ollama pull granite4:micro
   ollama pull gemma3:1b
   ollama pull granite-embedding:278m     # immer mit Tag; ohne Tag kommt ein anderes, englisches Modell
   ollama pull gemma3:270m                # Lab 8.1
   ```

3. Richte Python im Projektordner ein:

   ```bash
   cd project                             # Ordner project/ der Kursunterlagen
   python3.12 -m venv .venv && source .venv/bin/activate
   pip install torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu   # nur Linux ohne GPU: spart mehrere GB
   pip install -r requirements.txt -r requirements-finetune.txt
   pip install -e .                       # Hilfspaket kestrel
   cp .env.example .env                   # danach CLOUD_API_KEY eintragen
   ```

4. Installiere Node.js ab Version 22.19 ([nodejs.org](https://nodejs.org); macOS: `brew install node`, Homebrew = Paketverwaltung unter macOS). Node.js liefert `npm` (für opencode) und `npx` (MCP Inspector, Lab 7.2); getestet mit Node 25.2.1.
5. Installiere opencode: `npm install -g @opencode/cli` ([opencode.ai/docs](https://opencode.ai/docs/), abgerufen am 10.12.2026).
6. Lege einen OpenRouter-Schlüssel an ([openrouter.ai/keys](https://openrouter.ai/keys)), setze in den Kontoeinstellungen ein Ausgabenlimit und trage den Schlüssel in `.env` ein.
7. Prüfe alles mit `python check_env.py` und `LLM_MODE=replay pytest -q` (Projekt-Tests ohne Netz).

Für die eigene Infrastruktur nach dem Kurs genügt es, in `.env` `LOCAL_BASE_URL` und `LOCAL_MODEL` auf den eigenen Ollama-Server und dessen Modelle zu setzen; die Skripte bleiben gleich.

## Typische Fehler

| Symptom | Ursache | Lösung |
| --- | --- | --- |
| `Connection refused` bei `localhost:11434` | Ollama läuft nicht | `ollama serve` oder `brew services start ollama` |
| `model "granite4:micro" not found` | Modell nicht geladen | `ollama pull granite4:micro` |
| `401` oder `No auth credentials found` | Schlüssel fehlt oder falsch | `CLOUD_API_KEY` in `.env` im Projektordner prüfen |
| `ModuleNotFoundError: kestrel` | venv nicht aktiv oder `pip install -e .` fehlt | `source .venv/bin/activate` im Projektordner |
| `✗ Python 3.9…` (oder eine andere Version unter 3.12), darunter `Gestartet mit: …` mit einem Pfad außerhalb von `.venv` | venv nicht aktiv, oder ein Shell-Alias `python` zeigt auf ein anderes Python | `source .venv/bin/activate`; zeigt `type python` danach einen Alias: `unalias python` |
| Adresse wie `http://127.0.0.1:5001` öffnet sich im Browser nicht (Schulungs-VM mit Browser-IDE) | `127.0.0.1` meint den Rechner, auf dem der Browser läuft, nicht die VM | in einer Browser-IDE über die Port-Weiterleitung der IDE öffnen (Bereich „Ports“, Portnummer aus der Adresse) |
| erste lokale Antwort dauert lange | Modell wird beim ersten Aufruf in den Speicher geladen | zweiten Aufruf abwarten; danach deutlich schneller |
