# Lab 3.5: Agenten-Team aus Tester, Entwickler und Prüfer

**Leitfragen:**

<details>
<summary>Warum sollte jemand, der Code prüft, ihn nicht gleichzeitig ändern dürfen?</summary>

Wer prüft und ändert, bewertet am Ende die eigene Arbeit. Das Vier-Augen-Prinzip gilt auch für Agenten.

</details>

<details>
<summary>Was braucht ein Team aus drei Personen, damit niemand die Arbeit der anderen überschreibt?</summary>

Klare Rollen, getrennte Zuständigkeit für Dateien und eine gemeinsame Vorlage. Im Lab sind das Agenten-Dateien, Rechte und `spec.md`.

</details>

<details>
<summary>Welcher Schritt sollte nie ohne einen Menschen passieren?</summary>

Die Freigabe. Ein Prüf-Agent kann empfehlen, er kann sich aber auch irren.

</details>

- Ein Agenten-Team ist ein Hauptagent, der Aufträge an Subagenten mit eigener Rolle vergibt.
- Rollen sind durch Rechte getrennt, nicht nur durch Worte im Prompt.
- Ein Auftrag je Agent und eine eigene Kontrolle dazwischen sind verlässlicher als ein großer Auftrag an alle.

## Begriffe

| Begriff | Bedeutung |
| --- | --- |
| Harness | das Programm um das Sprachmodell herum: Es gibt Werkzeuge, Rechte und Ablauf vor. Hier ist es opencode |
| Hauptagent | der Agent im Chatfenster (`build`); er nimmt den Auftrag an und verteilt ihn |
| Subagent | Helfer mit eigener Anleitung, eigenen Rechten und eigenem, leerem Gespräch; meldet nur sein Ergebnis zurück |
| Agenten-Datei | `.opencode/agents/<name>.md`: oben Beschreibung und Rechte, darunter der Arbeitsauftrag |
| Plausibilitätsregel | prüft, ob Werte zusammenpassen, auch wenn jeder einzelne erlaubt ist |

## Rollen und Rechte im Missions-Check

```mermaid
flowchart LR
  M["Mensch<br/>ergänzt spec.md"] --> T["tester<br/>schreibt Tests"]
  T -- "pytest: rot" --> B["builder<br/>schreibt Code"]
  B -- "pytest: grün" --> R["reviewer<br/>liest und prüft"]
  R -- Bericht --> F["Mensch<br/>gibt frei"]
```

| Agent | Darf ändern | Darf nicht ändern | Ergebnis |
| --- | --- | --- | --- |
| `tester` | `test_*.py` | alles andere | je Beispielzeile ein Test, dazu Vorschläge für fehlende Grenzfälle |
| `builder` | Code und `grenzwerte.yaml` | `test_*.py` | Code, der alle Tests besteht |
| `reviewer` | nichts | alles | fünf Prüfpunkte, Empfehlung zur Freigabe |

Die Rechte stehen im Kopf der Agenten-Datei, hier beim `tester`. Die letzte passende Regel gewinnt:

```yaml
permissions:
  - action: edit        # Dateien ändern …
    resource: "*"       # … überall
    effect: deny        # verboten
  - action: edit
    resource: "test_*.py"
    effect: ask         # nur Tests, und nur nach Rückfrage
```

## Neue Plausibilitätsregel: Wind und Reisegeschwindigkeit

Wind 10 m/s liegt unter dem Grenzwert von 12 m/s. Fliegt die Drohne selbst nur 12 m/s, kommt sie gegen diesen Wind trotzdem kaum voran. Das Handbuch verlangt deshalb: Wind unter 75 % der Reisegeschwindigkeit.

| Wind | Reisegeschwindigkeit | 75 % davon | Ergebnis |
| --- | --- | --- | --- |
| 10 m/s | 16 m/s | 12 m/s | erlaubt |
| 10 m/s | 12 m/s | 9 m/s | verboten |
| 9 m/s | 12 m/s | 9 m/s | verboten, 9 ist nicht kleiner als 9 |

## Grenzen von Agenten-Teams

Beobachtungen aus echten Läufen dieses Labs (opencode 2.5.1, Mistral Small 4, 10. und 11.12.2026):

| Beobachtung | Folge für die Arbeitsweise |
| --- | --- |
| Der Hauptagent meldete „Alle Tests sind nun grün", während der `builder` noch auf eine Erlaubnis wartete (Bild unten) | auf die Zeile `↳ Builder finished` warten |
| Ein einziger Auftrag an alle drei Agenten: Der `reviewer` meldete „7 passed", tatsächlich waren zwei Tests rot | ein Auftrag je Agent, `pytest -q` selbst ausführen |
| Alle Tests grün, „Freigabe empfohlen", aber das Programm ignorierte den dritten Wert im Aufruf; in der Spec fehlte der neue Aufruf | Programm selbst starten, Lücke in der Spec schließen |
| Programm richtig, acht Tests grün, trotzdem „Freigabe nicht empfohlen": Der `reviewer` hielt ein Wort in der Spec für einen Tippfehler | jeden Befund selbst nachprüfen |
| Die drei Aufträge dauerten zusammen etwa eine Minute für eine einzige neue Regel | Team nur, wenn getrennte Rollen etwas bringen |

<img src="../assets/images/m03/opencode-agententeam.png" alt="opencode: oben die erfundene Meldung, alle Tests seien grün, darunter die offene Rückfrage Permission required für mission_check.py mit Allow once, Always allow und Reject" width="640" />

_Quelle: eigene Aufnahme, Kestrel-Projekt, 11.12.2026 (opencode 2.5.1). Oben die verfrühte Erfolgsmeldung, unten die Rückfrage zur ersten Änderung am Code._

Wie selbstständig ein Agent arbeiten darf, lässt sich in drei Stufen festlegen: Er **schlägt vor**, er **handelt nach Rückfrage** (im Kurs), er **handelt allein**. Je größer der mögliche Schaden, desto niedriger die Stufe.

## Unabhängige Gegenrechnung mit dem Agenten rechenpruefer

Bei sicherheitsrelevanten Berechnungen rechnet eine zweite Person nach, ohne die erste Lösung zu kennen. Der Agent `rechenpruefer` überträgt das auf das Simulationstool:

```mermaid
flowchart LR
  D["simtool-doku.md<br/>Formeln"] --> A["rechenpruefer<br/>schreibt gegenrechnung.py"]
  A --> V["pruefe_gegenrechnung.py<br/>200 Missionen"]
  S["simulate.py<br/>für den Agenten gesperrt"] --> V
  V --> E["Ergebnis<br/>bestätigt oder nicht"]
```

| Recht | Einstellung | Grund |
| --- | --- | --- |
| Code des Tools lesen | verboten, auch über `cat` in der Shell | wer den Code kennt, übernimmt seine Fehler |
| `gegenrechnung.py` schreiben | erlaubt | die eigene Rechnung |
| Befehle ausführen | nur `python pruefe_gegenrechnung.py` | der Vergleich ist fester Code, kein Urteil des Modells |

Anders als `tester`, `builder` und `reviewer` wird er direkt gestartet, ohne Hauptagent dazwischen. So kann niemand ein Ergebnis melden, das es noch nicht gibt. Datei und Befehl: [`project/examples/m03-skills-agents/`](../project/examples/m03-skills-agents/README.md).

## Typische Fehler

| Symptom | Ursache | Lösung |
| --- | --- | --- |
| opencode kennt `tester` nicht | Agenten wurden nach dem Start kopiert | opencode mit `Strg+C` beenden und mit `opencode --standalone` neu starten |
| Hauptagent ändert `mission_check.py` schon im ersten Schritt | Prompt verkürzt eingegeben | Prompt wörtlich kopieren, er endet mit „Höre danach auf …" |
| Text mit `<background-result>` erscheint, aber keine Zeile `↳ … finished` | Hauptagent meldet ein Ergebnis, das es noch nicht gibt | weiter warten und Rückfragen mit **Allow once** bestätigen |
| Nach Aufgabe 3 meldet `pytest -q` noch `failed` | `builder` hat zu früh aufgehört | `/new`, dann: „Nutze nur den Subagenten builder: pytest -q meldet noch failed. Korrigiere mission_check.py, bis alle Tests passed sind. Ändere keine Tests." |
| `python mission_check.py 10 5.8 12` zeigt nur den Hinweis zum Aufruf | dritter Wert nicht eingebaut | Prompt: „Nutze nur den Subagenten builder: Der Aufruf mit drei Werten aus spec.md funktioniert nicht. Korrigiere mission_check.py." |

## Fazit

- Rollen, Rechte und eine gemeinsame Spec machen aus mehreren Agenten ein Team.
- Der Bericht eines Agenten ist eine Meinung, `pytest` und der eigene Probelauf sind der Nachweis.
- Die Freigabe bleibt beim Menschen.

Die Übung erweitert den Missions-Check mit drei Agenten um die neue Regel.

## Übung: Missions-Check mit drei Agenten erweitern

**Dauer:** ca. 20 Minuten
**Ändert die Kestrel-Projektbasis?** Ja — `spec.md`, Tests, Code und `grenzwerte.yaml` in `missions-check/`; spätere Labs brauchen diesen Ordner nicht.

### Vorbereitung

Beende opencode mit `Strg+C`. Im zweiten Terminal (Ordner `missions-check/`):

```bash
cp -r ../starters/m03-agent-team/. .
cat erweiterung.md >> spec.md
```

Wiedereinstieg, nur wenn Lab 3.4 fehlt, **vor** den zwei Zeilen oben:

```bash
cp -r ../examples/m03-missions-check/l04-mini-spec/. .
```

`erweiterung.md` enthält die neue Regel mit drei Beispielen; `>>` hängt sie an `spec.md` an. Den Befehl nur einmal ausführen.

### Aufgaben

#### Aufgabe 1: Schreibrecht des reviewer sperren

Öffne `.opencode/agents/reviewer.md` und ersetze die Zeile `# TODO(Aufgabe 1) …` durch diese drei Zeilen, Einrückung beibehalten:

```yaml
  - action: edit
    resource: "*"
    effect: deny
```

Speichere und starte opencode im ersten Terminal neu:

```bash
opencode --standalone
```

#### Aufgabe 2: tester beauftragen

Ein Subagent arbeitet im Hintergrund. Fertig ist er erst, wenn opencode `↳ Tester finished` zeigt; bis dahin Rückfragen mit **Allow once** bestätigen.

```text
Nutze nur den Subagenten tester: Ergänze die fehlenden Tests zu spec.md. Höre danach auf und ändere mission_check.py nicht.
```

Prüfe im zweiten Terminal:

```bash
pytest -q 2>&1 | tail -1
```

Erwartete Ausgabe (die Zahl vor `failed` kann abweichen, rot muss es sein):

```text
3 failed, 5 passed in 0.08s
```

#### Aufgabe 3: builder beauftragen

Gib `/new` ein, danach den Prompt, und warte auf `↳ Builder finished`:

```text
Nutze nur den Subagenten builder: Setze die Erweiterung aus spec.md in mission_check.py um, bis pytest -q nur passed meldet. Ändere keine Tests.
```

Prüfe im zweiten Terminal die Tests und das Programm:

```bash
pytest -q 2>&1 | tail -1
python mission_check.py 10 5.8 16
python mission_check.py 10 5.8 12
```

Erwartete Ausgabe:

```text
8 passed in 0.02s
Erlaubt
Nicht erlaubt: Wind 10 m/s zu stark für 12 m/s Reisegeschwindigkeit
```

#### Aufgabe 4: reviewer beauftragen

Wieder `/new`, danach:

```text
Nutze nur den Subagenten reviewer: Prüfe den Missions-Check gegen spec.md. Gib seinen Bericht unverändert aus und ändere nichts.
```

Vergleiche Punkt 1 des Berichts mit der eigenen Ausgabe von `pytest -q`. Entscheide danach selbst: freigeben oder nicht?

### Checkpoint

- Nach Aufgabe 2 sind neue Tests rot, `mission_check.py` ist unverändert.
- Nach Aufgabe 3 meldet `pytest -q` `8 passed`, und beide Aufrufe liefern den erwarteten Text.
- Der Bericht des `reviewer` endet mit „Freigabe empfohlen" oder „Freigabe nicht empfohlen".

### Abschlusskriterien

- Drei Agenten-Dateien liegen in `.opencode/agents/`, der `reviewer` darf nichts ändern.
- `grenzwerte.yaml` enthält `wind_anteil_max: 0.75`.

### Erweiterung

Nimm einen Vorschlag des `tester` für einen fehlenden Grenzfall als neue Zeile in `spec.md` auf und lass das Team noch einmal arbeiten.

### Fallback

- Kein Netz oder keine Zeit mehr: fertigen Stand samt Prüfbericht (`bericht-reviewer.md`) kopieren:

  ```bash
  cp -r ../examples/m03-missions-check/l05-agent-team/. .
  ```

## Lösung

### Aufgabe 1: Schreibrecht des reviewer sperren

<details>
<summary>Lösung Aufgabe 1</summary>

Fertige Datei: `project/examples/m03-missions-check/l05-agent-team/.opencode/agents/reviewer.md`. Ohne die Regel könnte der Prüfer Befunde selbst „reparieren", und niemand sähe sie.

</details>

### Aufgabe 2: tester beauftragen

<details>
<summary>Lösung Aufgabe 2</summary>

Drei neue Tests, je einer pro Zeile der neuen Tabelle. Sie sind rot, weil `check_mission` den dritten Wert noch nicht kennt. Die fünf alten Tests bleiben grün.

</details>

### Aufgabe 3: builder beauftragen

<details>
<summary>Lösung Aufgabe 3</summary>

Der `builder` trägt `wind_anteil_max: 0.75` in `grenzwerte.yaml` ein und ergänzt die Regel in `mission_check.py`. Referenz: `project/examples/m03-missions-check/l05-agent-team/`.

</details>

### Aufgabe 4: reviewer beauftragen

<details>
<summary>Lösung Aufgabe 4</summary>

Beispielbericht: `project/examples/m03-missions-check/l05-agent-team/bericht-reviewer.md`. Stimmt Punkt 1 nicht mit der eigenen `pytest`-Ausgabe überein, zählt die eigene Ausgabe.

</details>

## Spickzettel Modul 3

### opencode starten und prüfen

| Befehl | Wirkung |
| --- | --- |
| `set -a && source ../.env && set +a` | Variablen aus `../.env` (u. a. `CLOUD_API_KEY`) in die Shell laden; gilt bis zum Schließen des Terminals, nach jeder Änderung an `../.env` erneut ausführen |
| `opencode --standalone` | TUI im Arbeitsordner starten, als eigener Prozess mit dem geladenen Key |
| `opencode run --standalone --agent rechenpruefer "…"` | einen Agenten mit `mode: primary` direkt beauftragen, ohne Hauptagent dazwischen |
| `opencode models --standalone` | verfügbare Modelle auflisten (`openrouter/…`, `ollama/…`) |
| `opencode run --standalone --auto -m ollama/granite4:micro "…"` | einen Auftrag ohne TUI an ein bestimmtes Modell schicken; `--auto` genehmigt die Rückfragen dieses Laufs |
| `opencode debug agents --standalone \| python -c "import json,sys; [print(a['id'], a['mode']) for a in json.load(sys.stdin)]"` | alle Agenten mit Rolle (`primary`, `subagent`) anzeigen; `--standalone` liest die Dateien frisch ein |
| `opencode debug agents --standalone \| python -c "import json,sys; [print(p['action'], p['resource'], p['effect']) for a in json.load(sys.stdin) if a['id']=='build' for p in a['permissions']]"` | Rechte eines Agenten anzeigen (`'build'` durch `'reviewer'` ersetzen für den Prüf-Agenten) |

### Eingaben in der TUI

| Eingabe | Wirkung |
| --- | --- |
| `/init` | eigener Befehl aus `.opencode/commands/init.md`: `AGENTS.md` schreiben oder verbessern |
| `/new` | neues Gespräch; vor jedem neuen Auftrag eingeben |
| `/models` | Modell wechseln, z. B. auf `ollama/granite4:micro` |
| `@test-writer …` | Skill `test-writer` ausdrücklich laden |
| „Nutze den Skill mini-spec. Idee: …" | Skill mit normalem Satz laden |
| „Nutze nur den Subagenten <name>: …" | genau einen Subagenten beauftragen; fertig erst bei `↳ <Name> finished` |
| Klick auf `+ 1 tool` | aufklappen, welche Werkzeuge und Dateien benutzt wurden |
| `Strg+C` | opencode beenden; nach neuen Agenten oder MCP-Servern neu starten |
| Allow once / Always allow / Reject | Rückfrage beantworten: einmal, für dieses Muster immer, ablehnen |

### Dateien im Arbeitsordner

| Datei | Inhalt |
| --- | --- |
| `opencode.json` | Modell, Anbieter, `permissions` (letzte passende Regel gewinnt; `allow`, `ask`, `deny`) |
| `AGENTS.md` | Projektregeln: Befehle, Code-Regeln, Datenregel, Tests (TDD) |
| `.opencode/commands/<name>.md` | eigener Befehl `/<name>` |
| `.opencode/skills/<id>/SKILL.md` | Skill mit Frontmatter `name`, `description` |
| `.opencode/agents/<id>.md` | Custom Agent mit `description`, `mode`, `permissions`, darunter Systemprompt |

### Mini-Spec mit sechs Abschnitten

| Abschnitt | Inhalt |
| --- | --- |
| Ziel | ein Satz: was das Programm leistet |
| Eingaben | jeder Wert mit Einheit, Aufruf im Terminal |
| Regeln | Grenzwerte mit Zahl, Einheit und Datei; Reihenfolge der Prüfungen |
| Beispiele | Eingaben und genauer Ausgabetext; jede Zeile wird ein Test |
| Nicht dabei | was bewusst fehlt |
| Fertig wenn | prüfbar, z. B. `pytest -q` meldet nur `passed` |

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
