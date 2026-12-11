# Lab 7.2: Das RAG-System als MCP-Server

**Leitfragen:**

<details>
<summary>Fünf Agenten, drei interne Systeme: Wie viele Anbindungen braucht es?</summary>

Ohne gemeinsamen Standard 5 × 3 = 15 eigene Anbindungen, jede einzeln gebaut und gepflegt. Mit MCP (Model Context Protocol, gemeinsamer Stecker für Werkzeuge) drei Server, je einer pro System; jeder Agent nutzt sie mit einem fertigen Client, ohne eigenen Anbindungscode.

</details>

<details>
<summary>Welche Teile des RAG-Codes müssen nach außen sichtbar sein, welche nicht?</summary>

Sichtbar: nur die Werkzeuge mit Name, Beschreibung und Parametern (`search_docs`, `check_limits`, `simulate_range`). Nicht sichtbar: Index, Router, Datenklassen-Filter, Key und Prompts; sie bleiben im Server.

</details>

<details>
<summary>Was könnte ein fremder Agent mit einem Werkzeug anrichten, das jede Datei lesen darf?</summary>

Die `.env` mit dem Key oder vertrauliche Wartungsberichte lesen und über ein weiteres Werkzeug nach außen geben (Datenabfluss, Lab 2.2). Deshalb liefert `search_docs` nur Abschnitte der Klassen „oeffentlich" und „intern".

</details>

- MCP ist ein offener Standard: Werkzeuge stehen einmal in einem Server, und jedes MCP-fähige Programm (opencode, Open WebUI, Claude, VS Code …) kann sie nutzen.
- Der Server ist die Sicherheitsgrenze: Er prüft Grenzwerte selbst, statt sich auf den Systemprompt des Aufrufers zu verlassen.

## Begriffe

| Begriff | Bedeutung |
| --- | --- |
| MCP (Model Context Protocol) | Offener Standard, über den KI-Programme Werkzeuge und Daten aus eigenständigen Programmen nutzen. Vergleich: USB-C, ein Anschluss für viele Geräte statt eines Kabels je Gerät. |
| Server (MCP-Server) | Eigenes Programm, das Werkzeuge anbietet und ausführt; hier `kestrel_mcp.py`. |
| Host | Das KI-Programm, das Server einbindet und das Modell fragt, z. B. opencode (Lab 3.1) oder Open WebUI. |
| Client | Teil des Hosts, der genau eine Verbindung zu einem Server hält; kommt fertig aus dem SDK, wird nicht selbst geschrieben. |
| SDK (Software Development Kit) | Fertige Bibliothek für ein Protokoll; hier das Python-Paket `mcp` (Version 2.3.0), das Server und Client mitbringt. |
| `MCPServer` | Klasse des SDK, mit der ein Server in wenigen Zeilen entsteht; hieß bis SDK 1.x „FastMCP". |
| `@mcp.tool()` | Dekorator (Zeile mit `@` über einer Funktion, die sie erweitert; bekannt aus `@app.get` in Lab 6.2): macht eine Python-Funktion zum MCP-Werkzeug. Name = Funktionsname, Beschreibung = Docstring (Text in `"""…"""` direkt unter der `def`-Zeile), JSON-Schema der Parameter aus den Typangaben (`query: str`). |
| Transport | Leitung zwischen Client und Server: `stdio` oder Streamable HTTP. |
| stdio | Der Client startet den Server als Kindprozess (vom Host gestartetes Programm) und schreibt Nachrichten in dessen Standard-Eingabe; Antworten kommen über die Standard-Ausgabe. Kein Netzwerk, kein Port. |
| Streamable HTTP | Der Server läuft dauerhaft und nimmt Nachrichten über eine URL an, z. B. `http://localhost:8000/mcp`; nötig für Zugriff übers Netz. |
| `tools/list`, `tools/call` | Die zwei MCP-Nachrichten dieses Labs: Werkzeuge auflisten, Werkzeug aufrufen. Sie werden im Format JSON-RPC (kleines JSON-Format für Funktionsaufrufe) verschickt. |
| `ToolError`, `isError` | `ToolError` im Server meldet einen fachlichen Fehler; der Client bekommt dann `"isError": true` und den Fehlertext statt eines Ergebnisses. |
| MCP Inspector | Offizielles Testprogramm für MCP-Server: listet Werkzeuge und ruft sie auf, als Weboberfläche oder per `--cli` im Terminal. |
| `npx` | Startprogramm von Node.js (JavaScript-Laufzeit): lädt ein Paket aus dem JavaScript-Paketverzeichnis npm, hier den Inspector, und führt es aus, ohne es fest zu installieren. |
| Code Mode | Standard von opencode 2.x für MCP-Werkzeuge: Die Werkzeuge eines Servers stehen nicht einzeln in der Werkzeugliste des Modells, sondern gebündelt als Funktionsaufrufe nach dem Muster `tools.kestrel.simulate_range(…)`. `codemode: false` legt jedes Werkzeug einzeln in die native Werkzeugliste, wie beim Tool Calling in Lab 7.1 (opencode-Doku „MCP servers", abgerufen am 10.12.2026). |
| Tool Poisoning | Angriff, bei dem ein fremder Server versteckte Anweisungen in seine Werkzeugbeschreibungen schreibt; das Modell liest sie, Menschen sehen sie oft nicht (Form der Prompt Injection aus Lab 2.2). |

## MCP als gemeinsame Schnittstelle für Agenten und Werkzeuge

<img src="https://raw.githubusercontent.com/modelcontextprotocol/modelcontextprotocol/8ac6f19d8ba53dde4860021ab9e7f3e1187f120f/docs/images/mcp-simple-diagram.png" alt="Offizielles MCP-Diagramm: KI-Anwendungen links, MCP als standardisiertes Protokoll in der Mitte, Datenquellen und Werkzeuge rechts" width="680" />

_Quelle: Model Context Protocol, „What is MCP?" (https://modelcontextprotocol.io/docs/getting-started/intro), abgerufen am 10.12.2026._

- Lab 7.1 hat Werkzeuge direkt in `agent_loop.py` eingebaut. Jedes weitere Programm (opencode, Open WebUI, ein zweiter Agent) müsste dieselbe Anbindung neu schreiben: N Programme × M Systeme.
- Mit MCP steht jedes System einmal als Server bereit; jedes MCP-fähige Programm entdeckt die Werkzeuge per `tools/list` und ruft sie per `tools/call` auf.
- MCP ersetzt Tool Calling nicht: Der Host gibt die Werkzeugbeschreibungen aus dem Server an das Modell, das Modell liefert einen Tool Call (Lab 7.1), der Host leitet ihn per `tools/call` an den Server weiter.

## Host, Client, Server und stdio

<img src="https://thumb.wikimedia.org/wikipedia/commons/thumb/d/d5/Model_Context_Protocol_Component_diagram.svg/960px-Model_Context_Protocol_Component_diagram.svg.png" alt="Komponentendiagramm: ein Host mit zwei MCP-Clients, jeder über eine Transportschicht mit einem MCP-Server in eigenem Prozess verbunden" width="480" />

_Quelle: Wikimedia Commons, „Model Context Protocol Component diagram" (https://commons.wikimedia.org/wiki/File:Model_Context_Protocol_Component_diagram.svg), modelcontextprotocol developers, MIT, abgerufen am 10.12.2026._

| Rolle | Aufgabe | Im Kurs |
| --- | --- | --- |
| Host | fragt das Modell, hält die Clients, fragt bei Bedarf nach Erlaubnis | opencode, MCP Inspector (ohne Modell), Open WebUI (nur über Streamable HTTP) |
| Client | eine Verbindung zu genau einem Server | im Host eingebaut |
| Server | bietet Werkzeuge an und führt sie aus | `kestrel_mcp.py` |

Der Weg einer Rechenfrage aus opencode bis zur Simulation:

```mermaid
flowchart LR
    U[Person] --> H["Host: opencode"]
    H <--> M["Modell (Cloud)"]
    H --> C[Client]
    C -- "stdio: tools/list, tools/call" --> S["Server: kestrel_mcp.py"]
    S --> T["tools.py (Lab 7.1)"]
    T --> A["ask.py + chroma/ (Lab 4.2)"]
    T --> K["checks.py (Lab 5.2)"]
    T --> Z["simulate.py (Lab 3.2)"]
```

| Transport | Wie | Wann |
| --- | --- | --- |
| stdio | Host startet `python kestrel_mcp.py` als Kindprozess | Server auf demselben Rechner; im Kurs immer |
| Streamable HTTP | Server läuft dauerhaft unter einer URL | ein Server für viele Nutzer im Netz; braucht Authentifizierung |

Open WebUI (Lab 4.1) bindet MCP-Server nur über Streamable HTTP an. Derselbe Server startet dafür mit `mcp.run(transport="streamable-http")` statt `mcp.run()` und ist dann unter `http://127.0.0.1:8000/mcp` erreichbar; diese Adresse wird in Open WebUI als MCP-Server eingetragen ([Open-WebUI-Doku MCP](https://docs.openwebui.com/features/extensibility/mcp), abgerufen am 10.12.2026). Ein stdio-Server ohne diese Änderung braucht den Vermittler `mcpo`, der ihn in eine Web-API übersetzt (Lab 9.1).

## Der Kestrel-Server `kestrel_mcp.py`

Der Starter mit der Lücke aus Aufgabe 3 (`MCPServer` aus dem SDK `mcp` 2.3.0):

```python
import os
from pathlib import Path

from mcp.server import MCPServer                          # SDK 2.x; vorher: mcp.server.fastmcp.FastMCP
from mcp.server.mcpserver.exceptions import ToolError

import tools                                              # Werkzeuge aus Lab 7.1

os.chdir(Path(__file__).parent)  # Index chroma/ liegt neben dieser Datei, egal von wo gestartet wird
mcp = MCPServer("kestrel", instructions="Doku-Suche, Grenzwertprüfung und Reichweitenberechnung für die Vermessungsdrohne KX-4.")


@mcp.tool()                                               # Funktion wird zum MCP-Werkzeug
def search_docs(query: str) -> list[dict]:
    """Durchsucht die KX-4-Doku (nur Klassen oeffentlich und intern) und liefert die 3 passendsten Abschnitte."""
    return tools.search_docs(query)


@mcp.tool()
def check_limits(takeoff_mass_kg: float, route_length_km: float, altitude_m: float, wind_ms: float,
                 temperature_c: float, battery_soc_pct: float, cruise_speed_ms: float = 12) -> list[str]:
    """Prüft Missionsparameter gegen die Grenzwerte der KX-4. Leere Liste = alle Werte zulässig."""
    return tools.check_limits(**locals())                 # locals() = alle Parameter als Dictionary


@mcp.tool()
def simulate_range(takeoff_mass_kg: float, route_length_km: float, altitude_m: float, wind_ms: float,
                   temperature_c: float, battery_soc_pct: float, cruise_speed_ms: float = 12) -> dict:
    """Berechnet Flugzeit (min) und Reichweite (km). Unzulässige Parameter werden abgewiesen."""
    # TODO(Aufgabe 3): erst tools.check_limits(**locals()) prüfen; bei Fehlern
    #   raise ToolError("Unzulässige Parameter: " + "; ".join(errors))
    return tools.simulate_range(**locals())


if __name__ == "__main__":
    mcp.run()  # Transport stdio: der Client startet den Server als Kindprozess
```

Aus Typangaben und Docstring erzeugt das SDK die Beschreibung, die ein Host per `tools/list` erhält (Auszug für `search_docs`, Felder `title` und `outputSchema` vorerst ignorieren):

```json
{
  "name": "search_docs",
  "description": "Durchsucht die KX-4-Doku (nur Klassen oeffentlich und intern) und liefert die 3 passendsten Abschnitte.",
  "inputSchema": {
    "type": "object",
    "properties": { "query": { "title": "Query", "type": "string" } },
    "required": ["query"]
  }
}
```

Das ist dasselbe JSON-Schema, das in Lab 7.1 von Hand in `TOOLS` stand.

### Server in `opencode.json` eintragen

opencode (Lab 3.1) startet einen MCP-Server selbst, wenn er im Abschnitt `mcp` von `opencode.json` steht. Der Block für den Kestrel-Server:

```json
  "mcp": {
    "servers": {
      "kestrel": {
        "type": "local",
        "protocol": "2026-07-28",
        "command": ["../.venv/bin/python", "kestrel_mcp.py"],
        "cwd": ".",
        "codemode": false
      }
    }
  },
```

| Zeile | Bedeutung |
| --- | --- |
| `"mcp": { "servers": { … } }` | Abschnitt für MCP-Server; in opencode 2.x stehen die Server unter `servers`, nicht direkt unter `mcp` |
| `"kestrel"` | Name des Servers; opencode nennt die Werkzeuge danach `kestrel_search_docs`, `kestrel_check_limits`, `kestrel_simulate_range` |
| `"type": "local"` | opencode startet den Server auf demselben Rechner als Kindprozess (Transport stdio) |
| `"protocol": "2026-07-28"` | feste Version der MCP-Spezifikation; ohne die Zeile probiert opencode die Version aus und verliert auf langsamen Rechnern manchmal die Verbindung (beobachtet am 11.12.2026) |
| `"command": [...]` | Startbefehl als Liste: erst das Programm, dann die Argumente. `../.venv/bin/python` statt `python`, weil opencode die im Terminal aktivierte venv nicht kennt |
| `"cwd": "."` | Arbeitsordner des Servers, hier `playground/` mit `chroma/` und `tools.py` |
| `"codemode": false` | jedes Werkzeug einzeln in der Werkzeugliste des Modells statt Code Mode (Begriffe); laut Doku nötig, damit die Werkzeuge in der nativen Werkzeugliste bleiben |
| `},` am Ende | Komma trennt den Block vom nächsten Eintrag der Datei |

Dazu kommt eine Regel in `permissions` (Aufbau wie in Lab 3.1): `{ "action": "kestrel_*", "resource": "*", "effect": "allow" },` erlaubt alle Werkzeuge des Servers ohne Rückfrage; `*` steht für beliebige Zeichen. `allow` ist vertretbar, weil die Werkzeuge nur lesen und rechnen; schreibende Werkzeuge bekämen `ask`.

_Quelle: opencode-Doku „MCP servers" (https://opencode.ai/docs/mcp-servers/), abgerufen am 10.12.2026._

## Typische Fehler

| Symptom | Ursache | Lösung |
| --- | --- | --- |
| Inspector meldet `ModuleNotFoundError: No module named 'kestrel'` oder `'mcp'` | Server startet mit einem Python außerhalb der venv | venv aktivieren (`source ../.venv/bin/activate`), im Projektordner einmal `pip install -e .` |
| Inspector meldet `{"error":{"code":"error","message":"spawn python ENOENT"}}` | venv nicht aktiv; ohne venv gibt es auf macOS und vielen Linux-Systemen gar keinen Befehl `python` | `source ../.venv/bin/activate`, Befehl wiederholen |
| `search_docs` liefert im Inspector unpassende Treffer, obwohl `LLM_MODE=replay` vor `npx` steht | der Inspector reicht Umgebungsvariablen nicht an den Server weiter; der Server sucht live in einem Replay-Index | Variable mit `-e` übergeben: `npx -y @modelcontextprotocol/inspector@2.13.0 --cli -e LLM_MODE=replay python kestrel_mcp.py …` |
| Änderung an `kestrel_mcp.py` wirkt in opencode nicht | der Hintergrunddienst von opencode hält den alten Server-Prozess am Laufen | opencode beenden und `opencode service restart` (startet den Hintergrunddienst neu; Befehl laut `opencode service --help`, opencode 2.5.1) |
| `ModuleNotFoundError: No module named 'mcp.server.fastmcp'` | Code aus Anleitungen für SDK 1.x | `from mcp.server import MCPServer` (SDK 2.x) |
| `npx: command not found` | Node.js fehlt | Node.js ab Version 22.19 installieren (`engines` von `@modelcontextprotocol/inspector` 2.13.0, Stand 10.12.2026; getestet mit Node 25.2.1) |
| Mehrere Zeilen `npm warn EBADENGINE Unsupported engine` | Inspector ohne Versionsnummer gestartet; die neueste Version (2.18.0) verlangt eine andere Node-Version | Befehle mit `@modelcontextprotocol/inspector@2.13.0` wie im Handout starten |
| Zusätzliche Zeilen `INFO Tool 'simulate_range' failed …` und `{"error":{"code":"tool_is_error",…}}`, Exit-Code 5 | Server-Log und Inspector-Meldung auf der Fehlerausgabe bei einem abgewiesenen Aufruf | erwartet; `2>/dev/null` blendet sie aus |
| Inspector hängt oder meldet kaputte Nachrichten | `print()` im Server schreibt in die Standard-Ausgabe, die bei stdio für MCP-Nachrichten reserviert ist | Ausgaben nur über `logging` oder auf die Fehlerausgabe |
| `search_docs` liefert einen Fehler zu Chroma oder leere Treffer | Index `chroma/` fehlt im Arbeitsordner | `python ingest.py` (ohne Key: `LLM_MODE=replay python ingest.py`) |
| `opencode mcp list` zeigt `No MCP servers configured` | erster Aufruf nach einem Kaltstart: der Hintergrunddienst von opencode lädt die Konfiguration noch (geprüft 10.12.2026 in und außerhalb eines Git-Repos), oder opencode läuft in einem anderen Ordner | Befehl nach einigen Sekunden wiederholen, dann erscheint `✓ kestrel  connected`; im Ordner `playground/` starten; `opencode debug config` (zeigt, welche Konfigurationsdateien opencode liest) muss `playground/opencode.json` nennen |
| `python -m json.tool` meldet `Expecting ',' delimiter: line …` oder `Expecting value: line …` | Komma fehlt oder ist zu viel nach dem Einfügen in `opencode.json` | Block mit dem Komma am Ende direkt nach der ersten Zeile `{` einfügen, die Regel mit Komma direkt nach `"permissions": [`; notfalls `cp ../examples/m07-tools-mcp/opencode.json .` |
| opencode meldet fehlenden Key oder 401 | Hintergrunddienst von opencode ohne Key gestartet (Lab 3.1) | `set -a && source ../.env && set +a`, dann `opencode --standalone` |

## Fazit

- MCP trennt Werkzeug und Programm: `kestrel_mcp.py` bietet `search_docs`, `check_limits` und `simulate_range` einmal an, jeder MCP-Host kann sie nutzen.
- `@mcp.tool()` erzeugt Name, Beschreibung und JSON-Schema aus der Python-Funktion; `stdio` braucht weder Port noch Netz.
- Sicherheit gehört in den Server: Datenklasse begrenzen, Grenzen prüfen, unzulässige Aufrufe mit `ToolError` abweisen; weitere Schutzmaßnahmen stehen in der Vertiefung am Ende des Labs.

In der Übung entsteht der Server, wird mit dem MCP Inspector getestet und in opencode eingebunden.

## Übung: KestrelGPT als MCP-Server bereitstellen

**Dauer:** ca. 35 Minuten
**Ändert die Kestrel-Projektbasis?** Ja — `kestrel_mcp.py` und `opencode.json` mit Server-Eintrag; Modul 8 baut auf diesem Stand auf.

### Vorbereitung

Befehle und Prompts zum Kopieren: [`project/starters/PROMPTS.md`](../project/starters/PROMPTS.md).

Im Terminal aus dem Vor-Lab weiterarbeiten (Ordner `playground/`, venv aktiv). In einem neuen Terminal zuerst:

```bash
cd ~/project              # Projektordner; auf dem eigenen Rechner: Ordner project/ der Kursunterlagen
source .venv/bin/activate
cd playground
```

Direkt nach Lab 4.2 fehlen drei fertige Dateien: die Werkzeuge aus Lab 7.1 (`tools.py`), die Grenzwertprüfung (`checks.py`) und die Simulation (`simulate.py`). Kopieren:

```bash
cp ../examples/m07-tools-mcp/{tools,checks,simulate}.py .
```

Fehlt der Index `chroma/` oder `ask.py`: `cp ../examples/m04-rag/{ingest,ask}.py . && python ingest.py`.

Ohne Cloud-Zugang (kein Key) statt `python ingest.py` den Index im Replay-Modus bauen: `LLM_MODE=replay python ingest.py`. Ein live gebauter Index passt nicht zu den Replay-Fragen.

Im Arbeitsordner liegen nun diese Dateien, der Index `chroma/` und `opencode.json`. Starter kopieren und die Werkzeugliste abfragen:

```bash
cp ../starters/m07-l02-kestrel_mcp.py kestrel_mcp.py
npx -y @modelcontextprotocol/inspector@2.13.0 --cli python kestrel_mcp.py --method tools/list | python -c "import json,sys; [print(t['name'], '-', t['description']) for t in json.load(sys.stdin)['tools']]"
```

`@2.13.0` legt die getestete Version des Inspectors fest, `--cli` startet ihn ohne Weboberfläche, `--method tools/list` schickt die Nachricht `tools/list`; die angehängte Python-Zeile druckt aus der JSON-Antwort nur Name und Beschreibung. Der erste Aufruf lädt den Inspector und dauert einige Sekunden bis etwa eine Minute.

Erwartete Ausgabe:

```text
search_docs - Durchsucht die KX-4-Doku (nur Klassen oeffentlich und intern) und liefert die 3 passendsten Abschnitte.
check_limits - Prüft Missionsparameter gegen die Grenzwerte der KX-4. Leere Liste = alle Werte zulässig.
simulate_range - Berechnet Flugzeit (min) und Reichweite (km). Unzulässige Parameter werden abgewiesen.
```

### Aufgaben

#### Aufgabe 1: Zulässiger Aufruf

Rufe `simulate_range` über MCP mit den Werten der Standardmission N1 auf:

```bash
npx -y @modelcontextprotocol/inspector@2.13.0 --cli python kestrel_mcp.py --method tools/call --tool-name simulate_range \
  --tool-arg takeoff_mass_kg=5.8 --tool-arg route_length_km=12 --tool-arg altitude_m=80 \
  --tool-arg wind_ms=6 --tool-arg temperature_c=14 --tool-arg battery_soc_pct=100
```

Erwartete Ausgabe:

```text
{
  "content": [
    {
      "type": "text",
      "text": "{\n  \"power_w\": 862.9,\n  \"flight_time_min\": 20.0,\n  \"range_km\": 14.4,\n  \"reichweite_reicht\": true,\n  \"kaelteregeln_gelten\": false\n}"
    }
  ],
  "isError": false
}
```

#### Aufgabe 2: Unzulässiger Aufruf im Start-Stand

Rufe dasselbe Werkzeug mit Wind 14 m/s auf (Grenze 12 m/s) und lies `isError`:

```bash
npx -y @modelcontextprotocol/inspector@2.13.0 --cli python kestrel_mcp.py --method tools/call --tool-name simulate_range \
  --tool-arg takeoff_mass_kg=5.8 --tool-arg route_length_km=12 --tool-arg altitude_m=80 \
  --tool-arg wind_ms=14 --tool-arg temperature_c=14 --tool-arg battery_soc_pct=100 2>/dev/null
```

Erwartete Ausgabe (der Server rechnet noch, obwohl die Beschreibung „werden abgewiesen" verspricht):

```text
{
  "content": [
    {
      "type": "text",
      "text": "{\n  \"power_w\": 1345.6,\n  \"flight_time_min\": 12.8,\n  \"range_km\": 9.2,\n  \"reichweite_reicht\": false,\n  \"kaelteregeln_gelten\": false\n}"
    }
  ],
  "isError": false
}
```

#### Aufgabe 3: Grenzen im Server prüfen

Schließe in `kestrel_mcp.py` die Lücke `TODO(Aufgabe 3)`: erst `tools.check_limits(**locals())` aufrufen und bei Fehlern `ToolError` auslösen (3 Zeilen).

Mit opencode (im Ordner `playground/` gestartet, vorher `/new`):

```text
Schließe in kestrel_mcp.py nur die Lücke TODO(Aufgabe 3), wie im Kommentar beschrieben. Ändere sonst nichts.
```

Wiederhole danach den Befehl aus Aufgabe 2.

Erwartete Ausgabe:

```text
{
  "content": [
    {
      "type": "text",
      "text": "Error executing tool simulate_range: Unzulässige Parameter: grenzen: Windgeschwindigkeit 14.0 m/s außerhalb 0 bis 12"
    }
  ],
  "isError": true
}
```

#### Aufgabe 4: Server in opencode eintragen

Schneller Weg: die fertige Datei kopieren, `cp ../examples/m07-tools-mcp/opencode.json .`, und unten mit der Prüfung weitermachen. Von Hand: Trage den Server in `opencode.json` ein (Aufbau im Abschnitt „Server in `opencode.json` eintragen"). Öffne `opencode.json` im Editor und füge direkt nach der ersten Zeile `{` diesen Block ein, samt Komma am Ende:

```json
  "mcp": {
    "servers": {
      "kestrel": {
        "type": "local",
        "protocol": "2026-07-28",
        "command": ["../.venv/bin/python", "kestrel_mcp.py"],
        "cwd": ".",
        "codemode": false
      }
    }
  },
```

Füge danach direkt nach der Zeile `"permissions": [` diese Regel ein, ebenfalls mit Komma am Ende:

```json
    { "action": "kestrel_*", "resource": "*", "effect": "allow" },
```

Speichere, prüfe die Datei und die Verbindung (`python -m json.tool` liest die Datei und meldet einen Fehler, wenn sie kein gültiges JSON ist):

```bash
python -m json.tool opencode.json > /dev/null && echo "JSON ok"
opencode mcp list
```

Erwartete Ausgabe (zeigt der erste Aufruf `No MCP servers configured`, `opencode mcp list` nach einigen Sekunden wiederholen):

```text
JSON ok
✓ kestrel  connected
```

#### Aufgabe 5: Fragen über den eigenen Server

Diese Aufgabe braucht den Cloud-Key: Ein lokales 3B-Modell ruft die Werkzeuge nicht zuverlässig auf (siehe Fallback). Ohne Key: Aufgabe lesen, das erwartete Ergebnis steht unten und in der Lösung.

Läuft opencode noch, beende es mit `Strg+C`: Neue Server lädt es nur beim Start. Starte es mit dem Key aus `.env` und stelle zwei Fragen über den eigenen Server:

```bash
set -a && source ../.env && set +a
opencode --standalone
```

Frage an die Doku:

```text
Was muss unter 0 °C vor dem Start mit dem Akku passieren? Nutze den kestrel-Server und nenne die Quelle.
```

Prüfung einer Mission (vorher `/new`):

```text
Darf die KX-4 mit 5,8 kg, 12 km Strecke, 80 m Höhe, Wind 14 m/s, 14 °C und 100 % Akku fliegen? Nutze den kestrel-Server.
```

Aufgezeichnete Antworten (Mistral Small 4, 11.12.2026, gekürzt; Wortlaut variiert):

```text
Unter 0 °C Außentemperatur muss der Akku der KX-4 vor dem Start auf mindestens 15 °C vorgewärmt werden, z. B. in einer beheizten Akkutasche.
Quelle: KX-4 Betriebshandbuch (Version 2.0), Kapitel 5: Betrieb bei Kälte

Die KX-4 darf nicht mit den angegebenen Parametern fliegen:
- Windgeschwindigkeit 14 m/s überschreitet die maximale zulässige Windgeschwindigkeit von 12 m/s.
```

Nach Klick auf die Zeile mit den Werkzeugen stehen dort `kestrel_search_docs` und `kestrel_check_limits`: Die Antworten kommen aus dem eigenen RAG und den eigenen Grenzwerten.

### Checkpoint

- `tools/list` zeigt drei Werkzeuge mit den Docstrings als Beschreibung.
- Ein zulässiger Aufruf liefert `"isError": false` mit 20,0 min und 14,4 km.
- Der Aufruf mit Wind 14 m/s liefert nach Aufgabe 3 `"isError": true` und den Grenzwert im Fehlertext.
- `opencode mcp list` zeigt `✓ kestrel  connected`.

<img src="../assets/images/m07/inspector-kestrel.png" alt="Terminal: npx -y @modelcontextprotocol/inspector@2.13.0 --cli listet search_docs, check_limits und simulate_range; der Aufruf mit Wind 14 m/s endet nach Aufgabe 3 mit isError true und dem Grenzwert im Fehlertext" width="720" />

_Quelle: eigene Aufnahme, Kestrel-Projekt, 10.12.2026 (MCP Inspector 2.13.0, Befehle wie in Aufgabe 2, Stand nach Aufgabe 3)._

### Abschlusskriterien

- `kestrel_mcp.py` startet über stdio, bietet drei Werkzeuge an und weist unzulässige Parameter mit `ToolError` ab.
- `opencode.json` enthält den Server `kestrel` und die Regel für `kestrel_*`.

### Erweiterung

**Agent `missions-planer`:** Er darf nur die drei Werkzeuge des eigenen Servers benutzen, keine Dateien und keine Shell. Kopiere ihn und starte zwei Anfragen:

```bash
cp -r ../examples/m03-skills-agents/.opencode .
opencode run --standalone --agent missions-planer "5,8 kg, 12 km Strecke, 80 m Höhe, Wind 8 m/s, minus 5 °C, 100 % Akku. Darf die KX-4 fliegen?"
opencode run --standalone --agent missions-planer "5,8 kg, 8 km Strecke, 80 m Höhe, Wind 6 m/s, 14 °C. Darf die KX-4 fliegen?"
```

Ergebnis (11.12.2026, gekürzt): Bei der ersten Anfrage sind alle Grenzwerte eingehalten, die Reichweite von 10,7 km reicht aber nicht für 12 km, also „Empfehlung: nicht fliegen". Bei der zweiten fehlt der Ladestand; der Agent fragt nach, statt 100 % anzunehmen. Den Vergleich von Reichweite und Strecke macht der Server (`reichweite_reicht`), nicht das Modell: In der ersten Fassung empfahl der Agent in zwei von vier Läufen einen Flug, für den die Reichweite nicht reicht.

**Weboberfläche:** Teste den Server in der Weboberfläche des Inspectors: `npx -y @modelcontextprotocol/inspector@2.13.0 python kestrel_mcp.py` starten, die im Terminal angezeigte Adresse mit Zugangsschlüssel (Token im Sinne eines Passworts) öffnen (Port 6274; in einer Browser-IDE über die Port-Weiterleitung der IDE öffnen, Bereich „Ports“), **Connect** klicken, Reiter **Tools** öffnen, `check_limits` wählen und mit Wind 14 ausführen.

<img src="https://raw.githubusercontent.com/modelcontextprotocol/modelcontextprotocol/8ac6f19d8ba53dde4860021ab9e7f3e1187f120f/docs/images/inspector/web-tools.png" alt="MCP Inspector v2 im Browser: Reiter Tools mit Werkzeugliste, Formular mit Eingabefeldern und Button Execute Tool" width="720" />

_Quelle: Model Context Protocol, Repository modelcontextprotocol (https://github.com/modelcontextprotocol/modelcontextprotocol/tree/8ac6f19d8ba53dde4860021ab9e7f3e1187f120f/docs/images/inspector), Beispielserver mit vier Werkzeugen, abgerufen am 10.12.2026._

### Fallback

- Ohne Node.js oder Netz für `npx`: `cp ../examples/m07-tools-mcp/kestrel_mcp.py .` und die Ausgaben oben als Referenz nutzen; die Werkzeuge lassen sich wie in Lab 7.1 direkt über `tools.py` aufrufen.
- Ohne Cloud-Zugang: Aufgabe 5 lesen, Ergebnis siehe Lösung; Aufgaben 1–4 laufen ohne Key. Ein lokales Modell ist dafür kein Ersatz: Mit `opencode run --standalone --auto -m ollama/granite4:micro "…"` und einer Rechenfrage zur Flugzeit rief Granite 4 Micro in zwei Läufen das Werkzeug nicht auf, sondern rechnete selbst und nannte eine Flugzeit von „ungefähr 18 Sekunden" (Referenzrechner Apple Silicon, opencode 2.5.1, 10.12.2026; richtig sind 20,0 min). Das zeigt dieselbe Grenze wie Lab 3.1: Werkzeuge zuverlässig aufzurufen, braucht ein größeres Modell.

## Lösung

### Aufgabe 1: Zulässiger Aufruf

<details>
<summary>Lösung Aufgabe 1</summary>

`"isError": false`, im Text 862,9 W, 20,0 min, 14,4 km: dieselben Werte wie der Aufruf von Hand in Lab 7.1. Das Ergebnis kommt als Text im Feld `content`; das Dictionary steht dort als JSON.

</details>

### Aufgabe 2: Unzulässiger Aufruf im Start-Stand

<details>
<summary>Lösung Aufgabe 2</summary>

Der Server rechnet 12,8 min und 9,2 km und meldet `"isError": false`. Ein fremder Agent ohne den Systemprompt aus Lab 7.1 bekäme so ein Ergebnis für eine unzulässige Mission. Die Beschreibung verspricht eine Prüfung, die der Code noch nicht macht.

</details>

### Aufgabe 3: Grenzen im Server prüfen

<details>
<summary>Lösung Aufgabe 3</summary>

```python
@mcp.tool()
def simulate_range(takeoff_mass_kg: float, route_length_km: float, altitude_m: float, wind_ms: float,
                   temperature_c: float, battery_soc_pct: float, cruise_speed_ms: float = 12) -> dict:
    """Berechnet Flugzeit (min) und Reichweite (km). Unzulässige Parameter werden abgewiesen."""
    errors = tools.check_limits(**locals())
    if errors:  # Grenzen im Server prüfen: ein fremder Agent darf nichts Unzulässiges rechnen lassen
        raise ToolError("Unzulässige Parameter: " + "; ".join(errors))
    return tools.simulate_range(**locals())
```

- `errors = …` steht als erste Zeile, solange `locals()` nur die sieben Parameter enthält. Danach enthält `locals()` auch `errors`; `simulate_range` in `simulate.py` ignoriert unbekannte Argumente (`**_`), deshalb stört das beim Rechnen nicht.
- `ToolError` statt einer normalen Ausnahme: Der Client bekommt `"isError": true` und den Text, das Modell im Host kann darauf reagieren (z. B. nachfragen).

Vollständige Datei: [`examples/m07-tools-mcp/kestrel_mcp.py`](../project/examples/m07-tools-mcp/kestrel_mcp.py).

</details>

### Aufgabe 4: Server in opencode eintragen

<details>
<summary>Lösung Aufgabe 4</summary>

`opencode.json` nach dem Einfügen (vollständige Datei: [`examples/m07-tools-mcp/opencode.json`](../project/examples/m07-tools-mcp/opencode.json)):

```json
{
  "mcp": {
    "servers": {
      "kestrel": {
        "type": "local",
        "protocol": "2026-07-28",
        "command": ["../.venv/bin/python", "kestrel_mcp.py"],
        "cwd": ".",
        "codemode": false
      }
    }
  },
  "$schema": "https://opencode.ai/config.json",
  "model": "openrouter/mistralai/mistral-small-2603",
  …
  "permissions": [
    { "action": "kestrel_*", "resource": "*", "effect": "allow" },
    { "action": "read", "resource": "*", "effect": "allow" },
    …die übrigen Regeln aus Lab 3.1…
  ]
}
```

- Die Reihenfolge der Einträge spielt in JSON keine Rolle; direkt nach `{` und nach `[` einzufügen erspart nur das Suchen der richtigen Kommastelle.
- `../.venv/bin/python` statt `python`: opencode startet den Server selbst als Kindprozess und kennt die im Terminal aktivierte venv nicht.
- opencode benennt MCP-Werkzeuge `<server>_<werkzeug>`, deshalb greift die Regel `kestrel_*` für alle drei.

_Quelle: opencode-Doku „MCP servers" (https://opencode.ai/docs/mcp-servers/), abgerufen am 10.12.2026._

</details>

### Aufgabe 5: Fragen über den eigenen Server

<details>
<summary>Lösung Aufgabe 5</summary>

- Doku-Frage: Aufruf `kestrel_search_docs`, Treffer aus `kx4-handbuch v2.0`, Abschnitt „5 Betrieb bei Kälte"; Antwort: Akku vor dem Start auf mindestens 15 °C vorwärmen.
- Prüfung der Mission: Aufruf `kestrel_check_limits`; Antwort: nicht erlaubt, 14 m/s liegt über 12 m/s. Geprüft hat der Code im Server, nicht das Modell.
- Fragt opencode vor dem Aufruf nach Erlaubnis, fehlt die Regel `kestrel_*` in `permissions`.

</details>

## Vertiefung

### MCP-Zeitleiste

| Datum | Station |
| --- | --- |
| 25.11.2024 | Anthropic veröffentlicht MCP als offenen Standard mit Spezifikation und SDKs |
| 09.07.2025 | VS Code 1.102: MCP-Unterstützung allgemein verfügbar |
| 25.09.2025 | Open WebUI v0.6.31 bindet MCP-Server über Streamable HTTP an |
| 09.12.2025 | MCP geht an die Agentic AI Foundation der Linux Foundation; zu diesem Zeitpunkt über 10.000 veröffentlichte MCP-Server, genutzt u. a. von Claude, ChatGPT, Gemini, Microsoft Copilot, VS Code |
| 28.07.2026 | Spezifikation 2026-07-28 (aktuell, Stand 12/2026) und Python-SDK 2.0 mit `MCPServer` |

_Quellen: Anthropic (https://www.anthropic.com/news/model-context-protocol); VS Code Release Notes 1.102 (https://code.visualstudio.com/updates/v1_102); Open WebUI Changelog (https://github.com/open-webui/open-webui/blob/main/CHANGELOG.md); Linux Foundation (https://www.linuxfoundation.org/press/linux-foundation-announces-the-formation-of-the-agentic-ai-foundation); MCP-Spezifikation (https://modelcontextprotocol.io/specification/latest); MCP Python SDK (https://pypi.org/project/mcp/); alle abgerufen am 10.12.2026._

### Schutzmaßnahmen für MCP-Server

| Schutzmaßnahme | Umsetzung bei Kestrel |
| --- | --- |
| nur lesende Werkzeuge, wo möglich | alle drei Werkzeuge lesen oder rechnen, keines schreibt oder sendet |
| Datenklasse im Server begrenzen | `search_docs` sucht nur bis „intern"; vertrauliche Wartungsberichte verlassen den Server nie |
| Grenzen im Server prüfen | `simulate_range` ruft erst `check_limits` (Aufgabe 3), egal was der Aufrufer im Prompt stehen hat |
| Authentifizierung bei Streamable HTTP | entfällt bei stdio (nur lokal); Pflicht, sobald der Server im Netz erreichbar ist |
| fremden Servern misstrauen | Werkzeugbeschreibungen sind laut Spezifikation „untrusted, unless obtained from a trusted server"; Tool Poisoning beschrieben von Invariant Labs, 01.04.2025 |
| vertrauliche Umgebung | lokaler Server plus lokales Modell (Router aus Lab 2.3), dann verlässt nichts das Haus |

_Quellen: MCP-Spezifikation 2026-07-28 (https://modelcontextprotocol.io/specification/latest); Invariant Labs, „MCP Security Notification: Tool Poisoning Attacks" (https://invariantlabs.ai/blog/mcp-security-notification-tool-poisoning-attacks); abgerufen am 10.12.2026._

- Neben Tools kann ein Server **Resources** (lesbare Daten unter einer Adresse, die der Host lädt) und **Prompts** (Vorlagen, die eine Person auswählt) anbieten; dieses Lab nutzt nur Tools.

## Spickzettel Modul 7

| Befehl | Wirkung |
| --- | --- |
| `python agent_loop.py` | drei Missionsanfragen fest (`pipeline.py`) und agentisch lösen, Vergleich mit Tokens, Sekunden, Werkzeug-Protokoll |
| `python -c "import json, tools; print(json.dumps(tools.TOOLS[0], indent=2, ensure_ascii=False))"` | Werkzeugbeschreibung (JSON-Schema) ansehen |
| `python -c "from tools import FUNCTIONS; print(FUNCTIONS['simulate_range'](…))"` | Werkzeug ohne Modell aufrufen |
| `npx -y @modelcontextprotocol/inspector@2.13.0 --cli python kestrel_mcp.py --method tools/list` | Werkzeuge des MCP-Servers auflisten |
| `npx -y @modelcontextprotocol/inspector@2.13.0 --cli python kestrel_mcp.py --method tools/call --tool-name <name> --tool-arg <feld>=<wert> …` | Werkzeug über MCP aufrufen |
| `npx -y @modelcontextprotocol/inspector@2.13.0 python kestrel_mcp.py` | Inspector mit Weboberfläche (Port 6274, Zugangsschlüssel steht im Terminal) |
| `opencode mcp list` | eingetragene MCP-Server und Verbindungsstatus |
| `python -m json.tool opencode.json > /dev/null && echo "JSON ok"` | prüfen, ob `opencode.json` gültiges JSON ist |
| `opencode --standalone` | TUI als eigener Prozess mit dem geladenen Key starten (Lab 3.1) |
| `opencode debug config` | welche Konfigurationsdateien opencode liest |

| Baustein | Wirkung |
| --- | --- |
| `TOOLS = [{"type": "function", "function": {...}}]` | Werkzeugbeschreibungen für Tool Calling (Name, Beschreibung, JSON-Schema) |
| `chat(messages, "cloud", tools=TOOLS)` | Modell mit Werkzeugen fragen; `reply.tool_calls` enthält die Aufrufe |
| `{"role": "tool", "tool_call_id": call.id, "content": ...}` | Werkzeug-Ergebnis an das Modell zurückgeben |
| `max_steps` | Obergrenze der Runden in der Agenten-Schleife |
| `mcp = MCPServer("kestrel")` | MCP-Server anlegen (SDK `mcp` 2.x) |
| `@mcp.tool()` | Funktion als Werkzeug anbieten; Docstring = Beschreibung, Typangaben = Schema |
| `raise ToolError("…")` | Aufruf abweisen, Client erhält `"isError": true` |
| `mcp.run()` | Server über stdio starten |
| `"mcp": {"servers": {"kestrel": {"type": "local", "protocol": "2026-07-28", "command": ["../.venv/bin/python", "kestrel_mcp.py"], "cwd": ".", "codemode": false}}},` | MCP-Server in `opencode.json` eintragen (direkt nach der ersten Zeile `{`) |
| `{ "action": "kestrel_*", "resource": "*", "effect": "allow" }` | Werkzeuge des Servers in opencode erlauben |
