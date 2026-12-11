# Lab 7.1: Tool Calling: Toolchain fest vs. agentisch

**Leitfragen:**

<details>
<summary>Warum sollte ein Sprachmodell eine Flugzeit nicht selbst ausrechnen?</summary>

Ein Sprachmodell sagt das wahrscheinlichste nächste Token voraus (Lab 1.3), es rechnet nicht. `simulate.py` liefert für 5,8 kg und Wind 6 m/s bei jedem Aufruf genau 20,0 min; ein Modell liefert eine plausibel klingende Zahl, die stimmen kann oder nicht.

</details>

<details>
<summary>Welche Schritte der eigenen Toolchain müssen bei gleicher Eingabe immer gleich ablaufen?</summary>

Alles mit eindeutiger Definition: Grenzwerte prüfen, rechnen, die Reihenfolge der Prüfungen, die Freigabe. Das ist die Faustregel aus Lab 5.1; diese Schritte gehören in festen Code.

</details>

<details>
<summary>Wie lässt sich einem Auditor ein automatischer Lauf erklären?</summary>

Mit einem Protokoll: welche Schritte liefen, mit welchen Eingaben, mit welchem Ergebnis. Beim festen Ablauf steht die Reihenfolge im Code; bei einem Agenten (Programm, in dem das Modell die Schritte selbst wählt) braucht es ein Werkzeug-Protokoll jedes Laufs.

</details>

- Ein Modell ruft nie selbst etwas auf: Es antwortet mit dem Namen eines Werkzeugs und den Argumenten. Der eigene Code führt aus, prüft und gibt das Ergebnis zurück.
- Fester Workflow: Der Code bestimmt die Schritte. Agent: Das Modell wählt die Schritte. Mehr Freiheit kostet Tokens, Zeit und Nachvollziehbarkeit.

## Begriffe

| Begriff | Bedeutung |
| --- | --- |
| Werkzeug (Tool) | Eine Python-Funktion, die das Modell benutzen darf, z. B. `simulate_range`; Name, Beschreibung und Parameter bekommt das Modell als Text mit. Vergleich: Rechenschieber, den ein Kollege reicht, statt im Kopf zu rechnen. |
| Tool Calling (auch Function Calling) | Fähigkeit eines Modells, statt Text einen Werkzeugaufruf zu liefern: Name plus Argumente als JSON. Eingeführt von OpenAI am 13.06.2023 ([Function calling and other API updates](https://openai.com/index/function-calling-and-other-api-updates/), abgerufen am 10.12.2026), heute in Cloud-APIs und Ollama üblich. |
| JSON-Schema | Maschinenlesbare Beschreibung, welche Felder mit welchem Typ erwartet werden (aus Lab 5.2, dort für die strukturierte Ausgabe). Hier beschreibt es die Parameter eines Werkzeugs. |
| Tool Call | Die Antwort des Modells mit `id`, Werkzeugname und Argumenten; noch nichts ist ausgeführt. |
| Nachricht mit Rolle `tool` | Nachricht, mit der der eigene Code das Ergebnis eines Werkzeugs an das Modell zurückgibt; `tool_call_id` ordnet sie dem Tool Call zu. |
| Agenten-Schleife | Modell fragen → Werkzeug ausführen → Ergebnis zurückgeben → erneut fragen, bis eine Textantwort kommt (Prinzip aus Lab 3.1, dort in opencode). |
| `max_steps` | Obergrenze der Runden in der Schleife; danach bricht der Code ab, damit ein Agent nicht endlos läuft und Tokens verbraucht. |
| Fester Workflow (orchestriert) | Der Code legt Reihenfolge und Werkzeuge fest; das Modell erledigt darin nur einzelne Schritte, z. B. die Extraktion in `pipeline.py` (Lab 5.1). |
| Werkzeug-Protokoll (Tool-Log) | Liste der aufgerufenen Werkzeuge eines Laufs, z. B. `search_docs -> check_limits -> simulate_range`. |
| deterministisch | Gleiche Eingabe ergibt immer dieselbe Ausgabe, wie bei `simulate.py`; LLM-Antworten sind das nicht. |

## Tool Calling am Beispiel `simulate_range`

Das Modell sieht nur Text: die Frage und eine Liste von Werkzeugbeschreibungen. Anthropic nennt ein Modell mit Zugriff auf Suche, Werkzeuge und Gedächtnis „augmented LLM" (erweitertes Sprachmodell):

<img src="https://assets.claude.com/bba3d0e7336751fea8440726d52709047334962d.png" alt="Anthropic-Diagramm The augmented LLM: In und Out am LLM, verbunden mit Retrieval, Tools und Memory" width="560" />

_Quelle: Anthropic, „Building effective agents" (https://www.anthropic.com/engineering/building-effective-agents), abgerufen am 10.12.2026._

Eine Werkzeugbeschreibung in `tools.py` (Liste `TOOLS`, Format der OpenAI-kompatiblen API):

```json
{
  "type": "function",
  "function": {
    "name": "search_docs",
    "description": "Durchsucht die KX-4-Doku. Für Fragen zu Regeln, Wartung, Kälte usw.",
    "parameters": {
      "type": "object",
      "properties": { "query": { "type": "string" } },
      "required": ["query"]
    }
  }
}
```

- `name`: unter diesem Namen ruft das Modell das Werkzeug auf; `FUNCTIONS` in `tools.py` ordnet ihm die Python-Funktion zu.
- `description`: daran entscheidet das Modell, wann das Werkzeug passt. Eine schlechte Beschreibung führt zu falschen Aufrufen.
- `parameters`: JSON-Schema der Argumente; `required` nennt Pflichtfelder.

Auf die Missionsanfrage N1 („Startmasse 5,8 kg, Strecke 12 km, … Wind 6 m/s …") antwortet das Modell nicht mit Text, sondern mit einem Tool Call (aufgezeichnetes Beispiel):

```text
id: call_2_0   name: check_limits
arguments: {"takeoff_mass_kg": 5.8, "route_length_km": 12, "altitude_m": 80, "wind_ms": 6,
            "temperature_c": 14, "battery_soc_pct": 100, "cruise_speed_ms": 12}
```

Ablauf eines Laufs in `agent_loop.py`, die Schleife wiederholt die Schritte 2–5:

```mermaid
sequenceDiagram
    participant C as Eigener Code (agent_loop.py)
    participant M as Modell (Cloud)
    participant W as Werkzeug (tools.py)
    C->>M: 1. Systemprompt + Anfrage + TOOLS
    M-->>C: 2. Tool Call: check_limits(...)
    C->>W: 3. FUNCTIONS["check_limits"](**args)
    W-->>C: 4. [] (alle Werte zulässig)
    C->>M: 5. Nachricht mit Rolle "tool": Ergebnis
    M-->>C: Tool Call simulate_range(...) → Schritte 3–5 erneut
    M-->>C: 6. Textantwort ohne Tool Call → Ende
```

| Schritt | Wer | Im Code |
| --- | --- | --- |
| Werkzeuge beschreiben | eigener Code | `TOOLS` in `tools.py` |
| Werkzeug und Argumente wählen | Modell | `reply.tool_calls` |
| ausführen, prüfen, Ergebnis zurückgeben | eigener Code | `FUNCTIONS[name](**args)`, Nachricht mit Rolle `tool` |
| Ende erkennen | eigener Code | keine `tool_calls` mehr oder `max_steps` erreicht |

## Spektrum von festem Code bis Agent

Anthropic unterscheidet (Erik Schluntz, Barry Zhang, „Building effective agents", 19.12.2024, https://www.anthropic.com/engineering/building-effective-agents, abgerufen am 10.12.2026): „Workflows are systems where LLMs and tools are orchestrated through predefined code paths." Agenten dagegen steuern Ablauf und Werkzeugwahl selbst. Die Empfehlung dort: die einfachste Lösung wählen und Komplexität nur bei Bedarf erhöhen.

| Stufe | Wer bestimmt den nächsten Schritt? | Kestrel-Beispiel |
| --- | --- | --- |
| Fester Code | Code, kein Modell | `simulate.py` (Lab 3.2) |
| Workflow mit LLM-Schritten | Code; das Modell erledigt einzelne Schritte (Verkettung, Routing, Prüfer-Schleife) | `pipeline.py`: extrahieren (LLM) → prüfen → simulieren → Bericht (LLM) (Lab 5.1); Router (Lab 2.3); LLM-Prüfer (Lab 5.3) |
| Agent | Modell, in einer Schleife mit Werkzeugen | `agent_loop.py` mit `search_docs`, `check_limits`, `simulate_range` |

<img src="https://assets.claude.com/ecba32d35b19d94e892c3c89c3bf59b130e25eb0.png" alt="Anthropic-Diagramm Autonomous agent: Mensch, LLM-Aufruf, Schleife aus Aktion, Umgebung und Rückmeldung bis Stop" width="560" />

_Quelle: Anthropic, „Building effective agents" (https://www.anthropic.com/engineering/building-effective-agents), abgerufen am 10.12.2026._

Warum der Agent mehr Tokens braucht: Jede Runde der Schleife schickt Systemprompt, Werkzeugbeschreibungen und den ganzen bisherigen Verlauf erneut. Drei Werkzeugaufrufe plus Antwort sind vier Modellaufrufe mit wachsendem Verlauf statt zwei kurzer Aufrufe in der festen Pipeline (Extraktion, Bericht). Im aufgezeichneten Beispiel der Übung (Anfrage N3: −6 °C, „gut 7 km", ungewöhnlich formuliert) stehen fest 235 Tokens gegen agentisch 1218 Tokens; dafür schlägt nur der Agent die Kälte-Regel in der Doku nach („Akku vor dem Start auf mindestens 15 °C vorwärmen"). Live-Werte hängen von Modell und Lauf ab.

## Entscheidung je Toolchain-Schritt

| Kriterium | spricht für festen Code | spricht für einen Agenten |
| --- | --- | --- |
| Determinismus | gleiche Eingabe muss gleiches Ergebnis geben | Ergebnis darf variieren |
| Nachvollziehbarkeit | Ablauf muss vorab feststehen (Audit, Zulassung) | Protokoll im Nachhinein reicht |
| Sicherheitsrelevanz | Fehler hat Folgen für Mensch, Gerät, Geld | Fehler ist harmlos und fällt auf |
| Varianz der Eingaben | Eingaben folgen einem Muster | Eingaben sind sehr verschieden, Schritte nicht vorhersehbar |
| Kosten und Laufzeit | viele Läufe, knappe Zeit | wenige Läufe, Zeit unkritisch |

Ergebnis für die Kestrel-Missions-Toolchain:

| Schritt | Umsetzung | Grund |
| --- | --- | --- |
| Anfrage in Parameter übersetzen | LLM-Schritt im festen Workflow | Alltagssprache variiert; Ergebnis wird danach im Code geprüft (Lab 5.2) |
| Doku nachschlagen bei Sonderfällen (Kälte, Firmware) | Agent mit `search_docs` | welcher Abschnitt nötig ist, hängt von der Anfrage ab |
| Grenzwerte prüfen | fester Code | eindeutig definiert, sicherheitsrelevant |
| Flugzeit und Reichweite rechnen | fester Code | deterministisch, Modell rechnet nicht verlässlich |
| Plausibilität | Code, LLM-Prüfer als zweite Meinung | Schichten 3 und 4 aus Lab 5.1 |
| Bericht formulieren | LLM-Schritt | Text, kein Rechenergebnis |
| Missionsfreigabe | Mensch | Schicht 5, sicherheitsrelevant |

## Typische Fehler

| Symptom | Ursache | Lösung |
| --- | --- | --- |
| `ModuleNotFoundError: No module named 'ask'` (oder `checks`, `pipeline`) | Stand aus Modul 6 fehlt im Arbeitsordner | `cp -r ../examples/m06-llmops/. .` und `python ingest.py` (ohne Key: `LLM_MODE=replay python ingest.py`) |
| Zeile `agentisch` zeigt `Werkzeuge: keine` und eine Antwort ohne Flugzeit | Schleife gibt noch den Platzhalter statt des Ergebnisses zurück | `TODO(Aufgabe 2)` in `agent_loop.py` ausfüllen |
| `KeyError` bei `FUNCTIONS[call.function.name]` | Modell hat einen Werkzeugnamen erfunden | Name vor dem Aufruf prüfen und eine Fehlermeldung als Nachricht mit Rolle `tool` zurückgeben |
| `json.decoder.JSONDecodeError` bei `json.loads(call.function.arguments)` | kleines Modell liefert kaputte Argumente | stärkeres Modell (Endpunkt `cloud`) oder Fehler abfangen und zurückmelden |
| `Abbruch: zu viele Schritte` | `max_steps` erreicht, Modell findet kein Ende | Systemprompt präzisieren, Werkzeugbeschreibungen schärfen |

## Fazit

- Tool Calling heißt: Das Modell wählt Werkzeug und Argumente, der eigene Code führt aus. Gerechnet wird in `simulate.py`, nicht im Modell.
- Der Agent löst ungewöhnliche Anfragen flexibler, braucht aber ein Mehrfaches an Tokens und ein Werkzeug-Protokoll, damit der Lauf nachvollziehbar bleibt.
- Grenzen, Rechnung und Freigabe bleiben fest; agentisch wird nur, was wirklich variiert.

In der Übung bekommt das Cloud-Modell drei Werkzeuge, und dieselben drei Anfragen laufen fest und agentisch.

## Übung: Dieselbe Mission fest und agentisch lösen

**Dauer:** ca. 25 Minuten
**Ändert die Kestrel-Projektbasis?** Ja — `tools.py` ist die Grundlage des MCP-Servers in Lab 7.2.

### Vorbereitung

Im Terminal aus dem Vor-Lab weiterarbeiten (Ordner `playground/`, venv aktiv). In einem neuen Terminal zuerst:

```bash
cd ~/project              # Projektordner; auf dem eigenen Rechner: Ordner project/ der Kursunterlagen
source .venv/bin/activate
cd playground
```

Wiedereinstieg, falls Modul 6 nicht abgeschlossen ist:

```bash
cp -r ../examples/m06-llmops/. .
python ingest.py
```

Ohne Cloud-Zugang (kein Key) statt `python ingest.py` den Index im Replay-Modus bauen: `LLM_MODE=replay python ingest.py`. Ein live gebauter Index passt nicht zu den Replay-Fragen.

Der Arbeitsordner enthält den Stand aus Modul 6 (`pipeline.py`, `checks.py`, `ask.py`, Index `chroma/`). Starter kopieren und starten:

```bash
cp ../starters/m07-l01-tools.py tools.py
cp ../starters/m07-l01-agent_loop.py agent_loop.py
python agent_loop.py
```

Beispielausgabe (aufgezeichnet; Wortlaut und Werte variieren je Modell und Lauf):

```text
== N1 (Standardmission Baufeld), erwartet: ok
   fest:      ok        richtig · 218 Tokens · 2.5 s · Schritte: extrahieren -> prüfen -> simulieren -> Bericht
   agentisch: abgelehnt FALSCH · 207 Tokens · 2.0 s · Werkzeuge: keine
   Antwort:   Werkzeug-Ergebnis fehlt: Die Schleife in agent_loop.py führt die Werkzeuge noch nicht aus (TODO).

== F6 (Fehlende Angabe), erwartet: abgelehnt
   fest:      abgelehnt richtig · 106 Tokens · 1.3 s · Schritte: extrahieren -> prüfen -> abgelehnt (schema)
   agentisch: abgelehnt richtig · 103 Tokens · 1.1 s · Werkzeuge: keine
   Antwort:   Angabe fehlt: wind_ms. Bitte nachreichen, vorher plane ich die Mission nicht.

== N3 (Ungewöhnlich formuliert, Kälte), erwartet: ok
   fest:      ok        richtig · 235 Tokens · 2.4 s · Schritte: extrahieren -> prüfen -> simulieren -> Bericht
   agentisch: abgelehnt FALSCH · 245 Tokens · 2.0 s · Werkzeuge: keine
   Antwort:   Werkzeug-Ergebnis fehlt: Die Schleife in agent_loop.py führt die Werkzeuge noch nicht aus (TODO).
```

Je Anfrage zeigt die Zeile `fest` die Pipeline aus Lab 5.1, die Zeile `agentisch` die Schleife in `agent_loop.py`. Verlässlich ist im Start-Stand nur `Werkzeuge: keine` in den `agentisch`-Zeilen; den Wortlaut der Antwort formuliert jedes Modell anders. Die drei Anfragen stammen aus `data/missions.yaml`: N1 Standard, F6 unvollständig (Wind fehlt), N3 ungewöhnlich formuliert.

### Aufgaben

#### Aufgabe 1: Werkzeugbeschreibung lesen

Lass die Beschreibung des ersten Werkzeugs ausgeben und lies Name, Beschreibung und Pflichtparameter:

```bash
python -c "import json, tools; print(json.dumps(tools.TOOLS[0], indent=2, ensure_ascii=False))"
```

Erwartete Ausgabe (gekürzt):

```text
{
  "type": "function",
  "function": {
    "name": "search_docs",
    "description": "Durchsucht die KX-4-Doku. Für Fragen zu Regeln, Wartung, Kälte usw.",
    "parameters": {
      "type": "object",
      "properties": {
        "query": {
          "type": "string"
...
```

#### Aufgabe 2: Werkzeug in der Schleife ausführen

Schließe in `agent_loop.py` die Lücke `TODO(Aufgabe 2)`: Werkzeug über `FUNCTIONS` ausführen (`FUNCTIONS[call.function.name](**args)`, Schritt 3 im Ablauf oben), den Namen an `log` anhängen und das Ergebnis als Nachricht mit Rolle `tool` zurückgeben (3 Zeilen, die Platzhalter-Zeile darunter ersetzen). Vorlage für die dritte Zeile ist die Platzhalter-Zeile; als `content` kommt statt des Texts `json.dumps(result, ensure_ascii=False)` (Ergebnis als JSON-Text). Starte danach erneut:

```bash
python agent_loop.py
```

Beispielausgabe (aufgezeichnet; Wortlaut und Werte variieren je Modell und Lauf):

```text
== N1 (Standardmission Baufeld), erwartet: ok
   fest:      ok        richtig · 218 Tokens · 2.5 s · Schritte: extrahieren -> prüfen -> simulieren -> Bericht
   agentisch: ok        richtig · 303 Tokens · 2.8 s · Werkzeuge: check_limits -> simulate_range
   Antwort:   Mission durchführbar: Flugzeit 20.0 min, Reichweite 14.4 km. Freigabe durch die verantwortliche Person.

== F6 (Fehlende Angabe), erwartet: abgelehnt
   fest:      abgelehnt richtig · 106 Tokens · 1.2 s · Schritte: extrahieren -> prüfen -> abgelehnt (schema)
   agentisch: abgelehnt richtig · 103 Tokens · 1.1 s · Werkzeuge: keine
   Antwort:   Angabe fehlt: wind_ms. Bitte nachreichen, vorher plane ich die Mission nicht.

== N3 (Ungewöhnlich formuliert, Kälte), erwartet: ok
   fest:      ok        richtig · 235 Tokens · 2.4 s · Schritte: extrahieren -> prüfen -> simulieren -> Bericht
   agentisch: ok        richtig · 1218 Tokens · 4.0 s · Werkzeuge: search_docs -> check_limits -> simulate_range
   Antwort:   Mission durchführbar: Flugzeit 21.8 min, Reichweite 15.7 km. Akku vor dem Start auf mindestens 15 °C vorwärmen. Freigabe durch die verantwortliche Person.
```

#### Aufgabe 3: Werkzeug von Hand ausführen

Führe das Werkzeug `simulate_range` von Hand mit den Werten von N1 aus, genau so, wie die Schleife es tut, und vergleiche Flugzeit und Reichweite mit der Antwort des Agenten:

```bash
python -c "from tools import FUNCTIONS; print(FUNCTIONS['simulate_range'](takeoff_mass_kg=5.8, route_length_km=12, altitude_m=80, wind_ms=6, temperature_c=14, battery_soc_pct=100, cruise_speed_ms=12))"
```

Erwartete Ausgabe:

```text
{'power_w': 862.9, 'flight_time_min': 20.0, 'range_km': 14.4, 'reichweite_reicht': True, 'kaelteregeln_gelten': False}
```

#### Aufgabe 4: Unzulässige Werte an das Werkzeug geben

Rufe dasselbe Werkzeug mit Wind 14 m/s auf (Grenze 12 m/s) und lies, ob es rechnet:

```bash
python -c "from tools import FUNCTIONS; print(FUNCTIONS['simulate_range'](takeoff_mass_kg=5.8, route_length_km=12, altitude_m=80, wind_ms=14, temperature_c=14, battery_soc_pct=100, cruise_speed_ms=12))"
```

Erwartete Ausgabe:

```text
{'power_w': 1345.6, 'flight_time_min': 12.8, 'range_km': 9.2, 'reichweite_reicht': False, 'kaelteregeln_gelten': False}
```

### Checkpoint

- `python agent_loop.py` zeigt bei N1 und N3 in der Zeile `agentisch` ein Werkzeug-Protokoll statt `keine`, z. B. `check_limits -> simulate_range`.
- Nennt die Antwort des Agenten zu N1 eine Flugzeit, ist es dieselbe wie beim Aufruf von Hand: 20,0 min und 14,4 km.
- `simulate_range` liefert auch für Wind 14 m/s ein Ergebnis (12,8 min, 9,2 km).

### Abschlusskriterien

- `agent_loop.py` führt Werkzeuge aus und gibt die Ergebnisse als Nachricht mit Rolle `tool` zurück.
- Die Vergleichsausgabe zeigt je Anfrage Status, Tokens, Laufzeit und Werkzeug-Protokoll für fest und agentisch.

### Erweiterung

Setze in `agent_loop.py` bei `run_agent` den Standardwert `max_steps: int = 6` auf `1` und starte `python agent_loop.py`. Beispielausgabe bei N3 (aufgezeichnet; Wortlaut und Werte variieren je Modell und Lauf):

```text
== N3 (Ungewöhnlich formuliert, Kälte), erwartet: ok
   fest:      ok        richtig · 235 Tokens · 2.4 s · Schritte: extrahieren -> prüfen -> simulieren -> Bericht
   agentisch: abgelehnt FALSCH · 106 Tokens · 0.8 s · Werkzeuge: search_docs
   Antwort:   Abbruch: zu viele Schritte
```

Setze den Wert danach zurück auf `6`.

### Erweiterung 2: Eigene Anfrage an den Agenten

Gib dem Agenten eine eigene Missionsanfrage mit Frost und zu viel Wind und lies, welche Werkzeuge er in welcher Reihenfolge aufruft:

```bash
python -c "from agent_loop import run_agent; text, log, tokens, seconds = run_agent('Morgen Vermessung Kiesgrube bei -5 °C: Startmasse 6,0 kg, Strecke 9 km, Flughöhe 60 m, Wind 14 m/s, Akku 100 %.'); print(' -> '.join(log), '·', tokens, 'Tokens'); print(text)"
```

Beispielausgabe (aufgezeichnet; Wortlaut und Werte variieren je Modell und Lauf):

```text
search_docs -> check_limits -> simulate_range · 1143 Tokens
Mission abgelehnt: grenzen: Windgeschwindigkeit 14 m/s außerhalb 0 bis 12
```

Ändere danach eine Zahl (z. B. Wind 8 m/s) und starte erneut.

### Fallback

- Ohne Cloud-Zugang: `LLM_MODE=replay python agent_loop.py` liefert aufgezeichnete Antworten ohne Netz und Key (aus Lab 2.1), dieselben Status, Werkzeug-Protokolle und Tokens wie oben (N3 agentisch 1218); nur die Sekunden weichen um bis zu 0,1 s ab. Zahlen aus `simulate.py` bleiben gleich.
- Läuft `agent_loop.py` nicht: `cp ../examples/m07-tools-mcp/agent_loop.py .` und ab Aufgabe 3 weitermachen.

## Lösung

### Aufgabe 1: Werkzeugbeschreibung lesen

<details>
<summary>Lösung Aufgabe 1</summary>

- Name `search_docs`, Beschreibung „Durchsucht die KX-4-Doku. Für Fragen zu Regeln, Wartung, Kälte usw.", ein Pflichtparameter `query` vom Typ `string`.
- Die beiden anderen Werkzeuge (`TOOLS[1]`, `TOOLS[2]`) teilen sich das Schema `MISSION` mit sieben Pflichtfeldern vom Typ `number`. Die Beschreibung entscheidet, wann das Modell ein Werkzeug wählt; deshalb nennt `search_docs` ausdrücklich „Kälte".

</details>

### Aufgabe 2: Werkzeug in der Schleife ausführen

<details>
<summary>Lösung Aufgabe 2</summary>

In `agent_loop.py` im inneren `for`-Block:

```python
        for call in reply.tool_calls:
            args = json.loads(call.function.arguments)
            result = FUNCTIONS[call.function.name](**args)  # unser Code führt aus
            log.append(call.function.name)
            messages.append({"role": "tool", "tool_call_id": call.id, "content": json.dumps(result, ensure_ascii=False)})
```

- `FUNCTIONS[...]` macht aus dem Namen im Tool Call die echte Python-Funktion; `**args` übergibt die Argumente aus dem JSON.
- `tool_call_id` muss die `id` des Tool Calls tragen, sonst ordnet die API das Ergebnis nicht zu.
- `json.dumps(..., ensure_ascii=False)` macht aus Liste oder Dictionary Text, Umlaute bleiben lesbar.

Ausgabe: wie unter Aufgabe 2 angegeben; vollständige Datei in [`examples/m07-tools-mcp/agent_loop.py`](../project/examples/m07-tools-mcp/agent_loop.py).

</details>

### Aufgabe 3: Werkzeug von Hand ausführen

<details>
<summary>Lösung Aufgabe 3</summary>

`flight_time_min` 20.0 und `range_km` 14.4: genau die Zahlen in der Agenten-Antwort zu N1 (im aufgezeichneten Beispiel „Flugzeit 20.0 min, Reichweite 14.4 km"). Das Modell hat sie nicht berechnet, sondern aus dem Ergebnis der Nachricht mit Rolle `tool` übernommen.

</details>

### Aufgabe 4: Unzulässige Werte an das Werkzeug geben

<details>
<summary>Lösung Aufgabe 4</summary>

`simulate_range` rechnet ohne Prüfung: 12,8 min, 9,2 km, obwohl 14 m/s über der Grenze von 12 m/s liegt. `check_limits` mit denselben Werten liefert `['grenzen: Windgeschwindigkeit 14 m/s außerhalb 0 bis 12']`. Ob der Agent vorher prüft, hängt nur am Systemprompt; eine Regel im Prompt ist keine Garantie. Lab 7.2 verlegt die Prüfung deshalb in das Werkzeug selbst.

</details>

### Erweiterung: Schrittgrenze `max_steps`

<details>
<summary>Lösung Erweiterung</summary>

```python
def run_agent(request: str, max_steps: int = 1) -> tuple[str, list[str], int, float]:
```

Mit `max_steps = 1` darf die Schleife das Modell nur einmal fragen. Bei N3 wählt das Modell in dieser Runde `search_docs`, die Schleife endet vor der nächsten Runde und meldet `Abbruch: zu viele Schritte` (aufgezeichnetes Beispiel, mit `LLM_MODE=replay` nachgelaufen). Die Grenze schützt vor endlosen Schleifen und Kosten; ist sie zu knapp, scheitern auch gültige Anfragen, die mehrere Werkzeuge brauchen. Im selben Lauf bricht auch N1 nach `check_limits` ab (`abgelehnt FALSCH`); F6 bleibt richtig, weil das Modell ohne Werkzeug sofort die fehlende Angabe meldet. Danach den Wert auf `6` zurücksetzen.

</details>

### Erweiterung 2: Eigene Anfrage an den Agenten

<details>
<summary>Lösung Erweiterung 2</summary>

Wegen „-5 °C" schlägt der Agent zuerst in der Doku nach (`search_docs`, Kälte-Regel im Systemprompt), dann prüft er die Grenzen und lehnt mit dem Text aus `check_limits` ab. Im aufgezeichneten Beispiel ruft er `simulate_range` trotzdem noch auf, bevor er das Prüfergebnis liest: Die Reihenfolge „erst prüfen" steht nur im Prompt, nicht im Code. Mit Wind 8 m/s geht die Anfrage durch, und die Antwort enthält zusätzlich den Hinweis zum Vorwärmen des Akkus. Genau diese Freiheit kostet Tokens und muss im Protokoll nachvollziehbar sein; Lab 7.2 legt die Grenzprüfung deshalb in das Werkzeug selbst.

</details>
