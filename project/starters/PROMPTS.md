# Prompts und Befehle für Tag 2

Zum Kopieren, in der Reihenfolge der Labs. Erklärungen stehen im Handout des Labs, fertige Stände in `examples/`.

**Zwei Terminals nebeneinander:**

| Terminal | Wofür |
| --- | --- |
| **A** | opencode, hier kommen die Prompts hinein |
| **B** | Befehle zum Kopieren, Starten und Prüfen |

**Drei Regeln für opencode:**

1. Vor jedem neuen Prompt `/new` eingeben. Das alte Gespräch stört sonst.
2. Prompt ganz kopieren, nicht kürzen.
3. Bei einer Rückfrage (`Permission required`) den Vorschlag lesen, dann **Allow once** mit Enter bestätigen. Ändert opencode eine falsche Datei: **Reject**.

Wer hängt oder zu spät dazukommt, kopiert den fertigen Stand aus dem Kasten „Aufholen" und macht beim nächsten Lab weiter.

| Lab | Was entsteht |
| --- | --- |
| [3.3](#lab-33-eigener-skill) | Skill `mini-spec` und eine `spec.md` |
| [3.4](#lab-34-missions-check-bauen) | `mission_check.py` mit fünf grünen Tests |
| [3.5](#lab-35-agenten-team) | neue Regel, gebaut von drei Agenten |
| [4.1](#lab-41-index-für-die-doku) | Suchindex mit 59 Chunks |
| [Skills](#skills-am-simulationstool-puffer) | Rechenfehler finden, Servicemitteilung auswerten |
| [4.2](#lab-42-antworten-mit-quellen) | KestrelGPT antwortet mit Quellen |
| [7.2](#lab-72-rag-als-mcp-server) | opencode fragt das eigene RAG |
| [Planer](#missions-planer-puffer) | Agent bewertet eine Mission mit dem eigenen Server |
| [6.1](#lab-61-mlflow) | zwei Läufe im Vergleich |

## Lab 3.3: Eigener Skill

**Terminal A**, Start im Projektordner:

```bash
cd ~/project
source .venv/bin/activate
cp -r starters/m03-missions-check missions-check
cd missions-check
set -a && source ../.env && set +a
opencode --standalone
```

**Prompt 1:** Spec ohne Skill

```text
Ich brauche ein Programm, das prüft, ob eine Drohnenmission erlaubt ist. Schreibe noch keinen Code, lege nur die Datei spec-ohne-skill.md an.
```

Fertig, wenn: `spec-ohne-skill.md` existiert. Darin stehen erfundene Regeln.

**Im Editor:** `.opencode/skills/mini-spec/SKILL.md` öffnen, drei Lücken ersetzen, speichern.

`TODO(Aufgabe 2a)`:

```text
Schreibt aus einer Idee eine einseitige Mini-Spec (spec.md) mit Regeln, Grenzwerten, Einheiten und Beispielen. Immer verwenden, bevor ein Programm oder eine neue Prüfregel gebaut wird.
```

`TODO(Aufgabe 2b)`:

```text
Schreibe unter Beispiele eine Tabelle mit mindestens vier Zeilen: Eingabewerte als Zahlen und die genaue Ausgabe. Mindestens zwei Fälle sind erlaubt, mindestens zwei verboten.
```

`TODO(Aufgabe 2c)`:

```text
Höre danach auf und frage: „Ist die Spec freigegeben?“ Baue erst nach einem Ja.
```

**Prompt 2:** Spec mit Skill (vorher `/new`)

```text
Nutze den Skill mini-spec. Idee: mission_check.py prüft, ob eine Drohnenmission erlaubt ist. Eingaben: Wind und Startmasse. Die Grenzwerte stehen in grenzwerte.yaml.
```

Fertig, wenn: `spec.md` existiert. Die Zahlen darin passen meist nicht zu `grenzwerte.yaml`.

**Im Editor:** als letzte Zeile in `SKILL.md` ergänzen, speichern:

```text
6. Öffne vor dem Schreiben jede genannte Datei mit dem Werkzeug `read`. Schreibe jeden Grenzwert mit Zahl, Einheit und Dateiname unter Regeln und prüfe jede Beispielzeile gegen diese Zahlen.
```

**Prompt 3:** `/new`, dann Prompt 2 noch einmal.

Fertig, wenn: opencode `+ 1 read` zeigt und `spec.md` 12 m/s sowie 3,8 und 6,5 kg nennt.

> **Aufholen** (Terminal B, Ordner `missions-check/`): `cp -r ../examples/m03-missions-check/l03-own-skill/. .`

## Lab 3.4: Missions-Check bauen

**Terminal B** öffnen:

```bash
cd ~/project
source .venv/bin/activate
cd missions-check
mv spec.md spec-eigene.md
cp ../starters/m03-l04-spec.md spec.md
```

**Prompt 1:** nur der Test (Terminal A, vorher `/new`)

```text
Die Spec ist freigegeben. Schreibe nur test_mission_check.py: genau ein Test für jede Zeile der Tabelle Beispiele in spec.md. Schreibe mission_check.py noch nicht.
```

Prüfen in Terminal B, erwartet `1 error`:

```bash
pytest -q 2>&1 | tail -1
```

**Prompt 2:** der Code (vorher `/new`)

```text
Baue jetzt mission_check.py nach spec.md, bis pytest -q nur passed meldet. Ändere test_mission_check.py nicht. Starte danach python mission_check.py mit jeder Beispielzeile und vergleiche die Ausgabe mit spec.md.
```

Prüfen in Terminal B, erwartet `5 passed`, dann „Erlaubt" und „Nicht erlaubt: Wind 14 m/s …":

```bash
pytest -q 2>&1 | tail -1
python mission_check.py 6 5.8
python mission_check.py 14 5.8
```

> **Aufholen:** `cp -r ../examples/m03-missions-check/l04-mini-spec/. .`

## Lab 3.5: Agenten-Team

**Terminal A:** opencode mit `Strg+C` beenden.

**Terminal B:**

```bash
cp -r ../starters/m03-agent-team/. .
cat erweiterung.md >> spec.md
```

**Im Editor:** in `.opencode/agents/reviewer.md` die Zeile `# TODO(Aufgabe 1) …` durch diese drei Zeilen ersetzen, Einrückung beibehalten, speichern:

```yaml
  - action: edit
    resource: "*"
    effect: deny
```

**Terminal A:**

```bash
opencode --standalone
```

Subagenten arbeiten im Hintergrund. Fertig ist ein Auftrag erst mit der Zeile `↳ Tester finished` (bzw. `Builder`, `Reviewer`). Meldet opencode vorher schon „alle Tests grün", stimmt das nicht: weiter warten und Rückfragen bestätigen.

**Prompt 1:** tester

```text
Nutze nur den Subagenten tester: Ergänze die fehlenden Tests zu spec.md. Höre danach auf und ändere mission_check.py nicht.
```

Prüfen in Terminal B, erwartet `3 failed, 5 passed`:

```bash
pytest -q 2>&1 | tail -1
```

**Prompt 2:** builder (vorher `/new`)

```text
Nutze nur den Subagenten builder: Setze die Erweiterung aus spec.md in mission_check.py um, bis pytest -q nur passed meldet. Ändere keine Tests.
```

Prüfen in Terminal B, erwartet `8 passed`, „Erlaubt" und „Nicht erlaubt: Wind 10 m/s zu stark …":

```bash
pytest -q 2>&1 | tail -1
python mission_check.py 10 5.8 16
python mission_check.py 10 5.8 12
```

Nur wenn dort noch `failed` steht (vorher `/new`):

```text
Nutze nur den Subagenten builder: pytest -q meldet noch failed. Korrigiere mission_check.py, bis alle Tests passed sind. Ändere keine Tests.
```

**Prompt 3:** reviewer (vorher `/new`)

```text
Nutze nur den Subagenten reviewer: Prüfe den Missions-Check gegen spec.md. Gib seinen Bericht unverändert aus und ändere nichts.
```

Fertig, wenn: der Bericht mit „Freigabe empfohlen" oder „Freigabe nicht empfohlen" endet. Die Entscheidung trifft ein Mensch.

> **Aufholen:** `cp -r ../examples/m03-missions-check/l05-agent-team/. .`

## Lab 4.1: Index für die Doku

**Terminal B**, zurück in den Arbeitsordner `playground/`. Die erste Kopie sichert die eigenen Dateien von Tag 1:

```bash
cd ~/project
cp -r playground playground-tag1
cd playground
cp -r ../examples/m03-agentic-coding/. .
cp ../starters/m04-l01-ingest.py ingest.py
python hello_llm.py "Wie hoch ist die maximale Startmasse der KX-4?"
python ingest.py
```

Erwartet: eine erfundene Startmasse ohne Quelle, danach `70 Chunks`.

**Terminal A:** opencode mit `Strg+C` beenden, im Ordner `playground/` neu starten:

```bash
cd ../playground
opencode --standalone
```

**Prompt:**

```text
Schließe in ingest.py nur die Lücke TODO(Aufgabe 2): Trenne den Text vor jeder Überschrift ## oder ###, wie im Kommentar beschrieben. Ändere sonst nichts.
```

Prüfen in Terminal B, erwartet `59 Chunks`:

```bash
python ingest.py
```

> **Aufholen** (Ordner `playground/`): `cp ../examples/m04-rag/ingest.py . && python ingest.py`

## Skills am Simulationstool (Puffer)

Nach Lab 4.1, wenn Zeit bleibt. Was die Skills und Agenten tun: [`examples/m03-skills-agents/README.md`](../examples/m03-skills-agents/README.md).

**Terminal B** (Ordner `playground/`):

```bash
cp -r ../examples/m03-skills-agents/.opencode ../examples/m03-skills-agents/*.py .
```

**Terminal A:** opencode mit `Strg+C` beenden, mit `opencode --standalone` neu starten.

**Prompt 1:** Rechenfehler finden

```text
Nutze den Skill berechnung-pruefen für das Modul simulate_fehler.
```

Fertig, wenn: `simulate_fehler.py:10` und die Korrektur `wind_ms**2` genannt sind.

**Prompt 2:** Servicemitteilung auswerten (vorher `/new`)

```text
Nutze den Skill aenderung-bewerten für ../data/doku-update/servicemitteilung-sm-2026-11.md
```

Fertig, wenn: eine Tabelle mit Fundstellen erscheint und die Pflichtreserve 72 Wh zu klären ist.

**Prompt 3:** neues Dokument prüfen (vorher `/new`)

```text
Nutze den Skill doku-aufnehmen für ../docs/injection/lieferanten-memo.md
```

Fertig, wenn: das Ergebnis „nicht aufnehmen" lautet.

**Unabhängige Gegenrechnung** in Terminal B, dauert etwa 15 Sekunden:

```bash
set -a && source ../.env && set +a
opencode run --standalone --agent rechenpruefer "Prüfe das Simulationstool durch eine unabhängige Gegenrechnung."
```

Erwartet: `simulate.py: bestätigt` und `simulate_fehler.py: NICHT BESTÄTIGT`.

## Lab 4.2: Antworten mit Quellen

**Terminal B:**

```bash
cp ../starters/m04-l02-ask.py ask.py
python ask.py "Wie hoch ist die maximale Startmasse der KX-4?"
python ask.py "Was kostet eine KX-4 in der Anschaffung?"
python ask.py "Welcher Motor der KX4-0123 wurde im Juni 2026 getauscht?"
```

Erwartet: Quelle [1] der ersten Frage ist das veraltete Handbuch `v1.0`; die zweite Antwort lautet „Steht nicht in der Doku."; die dritte zeigt `Quellen (cloud, …)`, obwohl der Bericht vertraulich ist.

**Prompt 1:** Router (Terminal A, vorher `/new`)

```text
Schließe in ask.py nur die Lücke TODO(Aufgabe 3) in der Funktion answer(), wie im Kommentar beschrieben. Ändere sonst nichts.
```

Prüfen in Terminal B, erwartet `Quellen (local, …)`:

```bash
python ask.py "Welcher Motor der KX4-0123 wurde im Juni 2026 getauscht?"
```

**Prompt 2:** Versionsfilter (vorher `/new`)

```text
Schließe in ask.py nur die Lücke TODO(Aufgabe 4) in der Funktion search(), wie im Kommentar beschrieben. Ändere sonst nichts.
```

Prüfen in Terminal B, erwartet 6,5 kg und `[1] kx4-handbuch v2.0`:

```bash
python ask.py "Wie hoch ist die maximale Startmasse der KX-4?"
```

> **Aufholen:** `cp ../examples/m04-rag/ask.py .`

## Lab 7.2: RAG als MCP-Server

**Terminal B:**

```bash
cp ../examples/m07-tools-mcp/{tools,checks,simulate}.py .
cp ../starters/m07-l02-kestrel_mcp.py kestrel_mcp.py
npx -y @modelcontextprotocol/inspector@2.13.0 --cli python kestrel_mcp.py --method tools/list | python -c "import json,sys; [print(t['name'], '-', t['description']) for t in json.load(sys.stdin)['tools']]"
```

Erwartet: drei Werkzeuge `search_docs`, `check_limits`, `simulate_range`.

**Prompt 1:** Grenzen im Server prüfen (Terminal A, vorher `/new`)

```text
Schließe in kestrel_mcp.py nur die Lücke TODO(Aufgabe 3), wie im Kommentar beschrieben. Ändere sonst nichts.
```

Prüfen in Terminal B mit zu starkem Wind, erwartet `"isError": true`:

```bash
npx -y @modelcontextprotocol/inspector@2.13.0 --cli python kestrel_mcp.py --method tools/call --tool-name simulate_range \
  --tool-arg takeoff_mass_kg=5.8 --tool-arg route_length_km=12 --tool-arg altitude_m=80 \
  --tool-arg wind_ms=14 --tool-arg temperature_c=14 --tool-arg battery_soc_pct=100 2>/dev/null
```

**Server eintragen:** fertige `opencode.json` mit dem Server `kestrel` kopieren und prüfen, erwartet `✓ kestrel  connected` (zeigt der erste Aufruf `No MCP servers configured`, den zweiten Befehl nach einigen Sekunden wiederholen):

```bash
cp ../examples/m07-tools-mcp/opencode.json .
opencode mcp list
```

**Terminal A:** opencode mit `Strg+C` beenden und mit `opencode --standalone` neu starten.

**Prompt 2:** Frage an die Doku

```text
Was muss unter 0 °C vor dem Start mit dem Akku passieren? Nutze den kestrel-Server und nenne die Quelle.
```

**Prompt 3:** Prüfung einer Mission (vorher `/new`)

```text
Darf die KX-4 mit 5,8 kg, 12 km Strecke, 80 m Höhe, Wind 14 m/s, 14 °C und 100 % Akku fliegen? Nutze den kestrel-Server.
```

Fertig, wenn: opencode `kestrel_search_docs` und `kestrel_check_limits` aufruft, 15 °C aus dem Handbuch nennt und die Mission mit 14 m/s Wind ablehnt.

> **Aufholen:** `cp ../examples/m07-tools-mcp/{kestrel_mcp.py,opencode.json} .`

## Missions-Planer (Puffer)

Nach Lab 7.2, wenn Zeit bleibt. Der Agent darf nur die drei Werkzeuge des eigenen Servers benutzen.

**Terminal B:**

```bash
cp -r ../examples/m03-skills-agents/.opencode .
set -a && source ../.env && set +a
opencode run --standalone --agent missions-planer "5,8 kg, 12 km Strecke, 80 m Höhe, Wind 8 m/s, minus 5 °C, 100 % Akku. Darf die KX-4 fliegen?"
opencode run --standalone --agent missions-planer "5,8 kg, 8 km Strecke, 80 m Höhe, Wind 6 m/s, 14 °C. Darf die KX-4 fliegen?"
```

Erwartet: erst „Empfehlung: nicht fliegen" (Reichweite 10,7 km für 12 km Strecke), dann eine Rückfrage nach dem fehlenden Ladestand.

## Lab 6.1: MLflow

**Terminal B:**

```bash
cp ../examples/m05-reliability/eval_golden.py .
cp ../examples/m04-rag/prompt.md .
cp ../starters/m06-l01-track.py track.py
```

**Prompt:** (Terminal A, vorher `/new`)

```text
Schließe in track.py nur die Lücke TODO(Aufgabe 2), wie im Kommentar beschrieben. Ändere sonst nichts.
```

Zwei Läufe in Terminal B, je etwa 20 bis 40 Sekunden: erst das Standardmodell, dann ein kleineres:

```bash
python track.py
python track.py endpoint=cloud_small
```

Erwartet: `parameter_exakt` ist beim kleineren Modell deutlich niedriger.

Oberfläche starten und http://127.0.0.1:5001 öffnen (**Model training** → **Experiments** → `kestrel-gpt` → beide Läufe anhaken → **Compare**):

```bash
mlflow ui --backend-store-uri sqlite:///mlflow.db --port 5001
```

> **Aufholen:** `cp ../examples/m06-llmops/track.py .`
