# Lab 3.3: Eigener Skill für Mini-Specs

**Leitfragen:**

<details>
<summary>Welche Aufgabe wird im eigenen Team immer wieder gleich erklärt?</summary>

Typisch sind Prüfregeln, Berichtsformate und Testabläufe. Was jedes Mal gleich erklärt wird, lässt sich einmal aufschreiben und danach dem Agenten als Skill mitgeben.

</details>

<details>
<summary>Was muss ein neuer Kollege wissen, bevor er ohne Rückfrage loslegen kann?</summary>

Was am Ende herauskommen soll, welche Werte gelten, woher sie stammen und woran erkennbar ist, dass die Arbeit fertig ist. Genau das steht in einer Mini-Spec.

</details>

<details>
<summary>Woran liegt es meistens, wenn ein Auftrag anders zurückkommt als gedacht?</summary>

An Lücken im Auftrag. Menschen fragen nach, ein Sprachmodell füllt die Lücke mit etwas Plausiblem.

</details>

- Ein vager Auftrag liefert ein Ergebnis, das gut aussieht und Erfundenes enthält.
- Eine Mini-Spec beschreibt auf einer Seite, was gebaut wird, bevor Code entsteht.
- Ein Skill sorgt dafür, dass jede Mini-Spec gleich aufgebaut ist. Fehler behebt man einmal im Skill, nicht jedes Mal im Prompt.

## Begriffe

| Begriff | Bedeutung |
| --- | --- |
| Missions-Check | kleines Python-Programm dieses Labs: Es sagt vor dem Start, ob eine Mission mit der Drohne KX-4 erlaubt ist |
| Grenzwert | höchster oder niedrigster erlaubter Wert, z. B. Wind höchstens 12 m/s; steht in `grenzwerte.yaml` |
| Mini-Spec | kurze Beschreibung (Spezifikation) auf einer Seite: Ziel, Eingaben, Regeln, Beispiele, was nicht dazugehört, wann es fertig ist |
| Skill | Anleitung in einer Datei `SKILL.md`, die der Agent nur lädt, wenn sie zur Aufgabe passt (Lab 3.2) |
| `description` | ein bis zwei Sätze im Kopf der `SKILL.md`; daran erkennt das Modell, wann der Skill passt |

## Vom vagen Auftrag zur Mini-Spec

```mermaid
flowchart LR
  I["Idee<br/>ein Satz"] --> S["Skill mini-spec<br/>Anleitung"]
  G["grenzwerte.yaml<br/>echte Zahlen"] --> S
  S --> M["spec.md<br/>eine Seite"]
  M --> F{"Mensch<br/>gibt frei?"}
  F -- nein --> M
  F -- ja --> B["Code bauen<br/>Lab 3.4"]
```

Derselbe Wunsch, einmal ohne und einmal mit Skill (echte Läufe, opencode 2.5.1 mit Mistral Small 4, 10.12.2026):

| | Ohne Skill | Mit Skill `mini-spec` |
| --- | --- | --- |
| Länge | 94 Zeilen | etwa 35 Zeilen |
| Inhalt | acht erfundene Eingaben, z. B. Flughöhe, Nachtflug, Nutzlast | nur Wind und Startmasse |
| Beispiele mit Zahlen | verstreut im Text | eine Tabelle mit Eingaben und Ausgabe |
| Nächster Schritt | bietet an, sofort Code zu schreiben | fragt nach der Freigabe |

## Aufbau der Datei SKILL.md

Der Skill liegt in `.opencode/skills/mini-spec/SKILL.md`. Der Ordnername und `name` sind gleich.

| Teil | Wozu | Im Missions-Check |
| --- | --- | --- |
| `name` | eindeutiger Name | `mini-spec` |
| `description` | entscheidet, ob der Agent den Skill findet | „Schreibt aus einer Idee eine einseitige Mini-Spec …" |
| nummerierte Schritte | Ablauf, den der Agent abarbeitet | lesen, schreiben, Beispiele, Freigabe abwarten |

<img src="https://assets.claude.com/10eadeae20d054c871c511c1b8529ad6d04860da.jpg" alt="Beispiel einer SKILL.md: oben der Kopf mit name und description, darunter die Anleitung als Markdown" width="560" />

_Quelle: Anthropic, „Equipping agents for the real world with Agent Skills", 16.10.2025 (https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills), abgerufen am 10.12.2026._

## Skills für Berechnungen, Änderungen und Dokumente

Derselbe Aufbau trägt auch größere Aufgaben. Für das Kestrel-Projekt liegen drei fertige Skills bereit, jeder mit einem eigenen Prüfskript im Ordner `scripts/`:

| Skill | Wann einsetzen | Was das Skript erledigt | Was das Modell erledigt |
| --- | --- | --- | --- |
| `berechnung-pruefen` | Rechencode wurde geändert | Vergleich mit sechs Referenzwerten und drei Zusammenhängen | Muster erkennen, Formel und Codezeile vergleichen |
| `aenderung-bewerten` | eine Servicemitteilung ändert Werte | alle Stellen in Doku, Grenzwerten und Code suchen | neue Werte aus der Mitteilung eintragen, Fragen formulieren |
| `doku-aufnehmen` | ein neues Dokument soll durchsuchbar werden | Kopfdaten, Datenklasse und versteckte Anweisungen prüfen, ohne dass ein Modell den Text liest | Befunde erklären |

Was genau stimmen muss, gehört ins Skript. Die Anleitung allein reicht nicht: In der ersten Fassung von `berechnung-pruefen` sollte das Modell Doku und Code selbst lesen und erfand eine Formel samt Zeilennummer. Seit das Skript beides mitliefert, waren fünf von fünf Läufen richtig (opencode 2.5.1, Mistral Small 4, 11.12.2026).

Dateien, Prompts und Ergebnisse: [`project/examples/m03-skills-agents/`](../project/examples/m03-skills-agents/README.md).

## Typische Fehler

| Symptom | Ursache | Lösung |
| --- | --- | --- |
| Nach Klick auf `+ 1 tool` steht dort kein `Skill "mini-spec"` | Skill nicht geladen | Prompt mit „Nutze den Skill mini-spec." beginnen; Pfad `.opencode/skills/mini-spec/SKILL.md` prüfen, opencode neu starten |
| Spec nennt falsche Zahlen, z. B. „12 m/s verboten" | Agent hat `grenzwerte.yaml` nicht geöffnet | Schritt 6 im Skill ergänzen (Aufgabe 4) |
| opencode meldet einen fehlenden Schlüssel | `.env` in diesem Terminal nicht geladen | opencode beenden, `set -a && source ../.env && set +a`, neu starten |
| opencode schreibt schon Code | Spec wurde ohne Freigabe umgesetzt | Rückfrage mit **Reject** ablehnen |

## Fazit

- Ein Skill macht aus einer guten Anleitung einen wiederholbaren Ablauf.
- Ein Sprachmodell füllt Lücken mit Erfundenem. Deshalb verlangt der Skill echte Zahlen mit Quelle.
- Erst die Spec, dann die Freigabe, dann der Code.

Die Übung schreibt den Skill, zeigt einen echten Fehler und behebt ihn im Skill.

## Übung: Skill mini-spec schreiben und verbessern

**Dauer:** ca. 20 Minuten
**Ändert die Kestrel-Projektbasis?** Ja — der Ordner `missions-check/` entsteht neben `playground/`; Lab 3.4 und 3.5 arbeiten darin weiter.

Alle Prompts und Befehle stehen auch zum Kopieren in [`project/starters/PROMPTS.md`](../project/starters/PROMPTS.md).

### Vorbereitung

Kopiere den ganzen Block in ein neues Terminal:

```bash
cd ~/project              # Projektordner; auf dem eigenen Rechner: Ordner project/ der Kursunterlagen
source .venv/bin/activate
cp -r starters/m03-missions-check missions-check
cd missions-check
set -a && source ../.env && set +a
ls -A
```

Erwartete Ausgabe:

```text
.opencode	AGENTS.md	grenzwerte.yaml	opencode.json	pytest.ini
```

Der Ordner liegt neben `playground/`, weil opencode auch die `AGENTS.md` aus übergeordneten Ordnern lädt. So gelten hier nur die Regeln des Missions-Checks.

Starte opencode. Es bleibt bis zum Ende von Lab 3.5 in diesem Terminal offen:

```bash
opencode --standalone
```

Fragt opencode vor dem Schreiben einer Datei nach, bestätige mit **Allow once**.

### Aufgaben

#### Aufgabe 1: Spec ohne Skill schreiben lassen

Gib in opencode ein:

```text
Ich brauche ein Programm, das prüft, ob eine Drohnenmission erlaubt ist. Schreibe noch keinen Code, lege nur die Datei spec-ohne-skill.md an.
```

Öffne `spec-ohne-skill.md` im Editor. Suche eine Regel oder einen Wert, der nirgends verlangt wurde.

#### Aufgabe 2: Skill fertigstellen

Öffne `.opencode/skills/mini-spec/SKILL.md` im Editor und ersetze die drei Lücken. Der Text darf kopiert oder in eigenen Worten geschrieben werden.

Lücke `TODO(Aufgabe 2a)`:

```text
Schreibt aus einer Idee eine einseitige Mini-Spec (spec.md) mit Regeln, Grenzwerten, Einheiten und Beispielen. Immer verwenden, bevor ein Programm oder eine neue Prüfregel gebaut wird.
```

Lücke `TODO(Aufgabe 2b)`:

```text
Schreibe unter Beispiele eine Tabelle mit mindestens vier Zeilen: Eingabewerte als Zahlen und die genaue Ausgabe. Mindestens zwei Fälle sind erlaubt, mindestens zwei verboten.
```

Lücke `TODO(Aufgabe 2c)`:

```text
Höre danach auf und frage: „Ist die Spec freigegeben?" Baue erst nach einem Ja.
```

Speichere die Datei.

#### Aufgabe 3: Spec mit Skill schreiben lassen

Tippe in opencode `/new` (neues Gespräch, damit das alte Ergebnis nicht mitspielt) und danach:

```text
Nutze den Skill mini-spec. Idee: mission_check.py prüft, ob eine Drohnenmission erlaubt ist. Eingaben: Wind und Startmasse. Die Grenzwerte stehen in grenzwerte.yaml.
```

Beantworte die Frage nach der Freigabe noch nicht. Vergleiche die Zahlen in `spec.md` mit `grenzwerte.yaml`: Stimmt jede Zeile der Beispiele?

#### Aufgabe 4: Skill verbessern

Füge in `SKILL.md` als letzte Zeile hinzu und speichere:

```text
6. Öffne vor dem Schreiben jede genannte Datei mit dem Werkzeug `read`. Schreibe jeden Grenzwert mit Zahl, Einheit und Dateiname unter Regeln und prüfe jede Beispielzeile gegen diese Zahlen.
```

Tippe `/new` und gib den Prompt aus Aufgabe 3 noch einmal ein. Vergleiche die neue `spec.md` mit `grenzwerte.yaml`.

### Checkpoint

- opencode zeigt in Aufgabe 3 und 4 die Zeile `+ 1 tool`; ein Klick darauf klappt `Skill "mini-spec"` auf.
- In Aufgabe 4 erscheint zusätzlich `+ 1 read`: opencode hat `grenzwerte.yaml` geöffnet.

<img src="../assets/images/m03/opencode-skill.png" alt="opencode: unter dem Prompt die aufgeklappte Zeile 1 tool mit Skill mini-spec, darunter 1 edit und die Frage: Ist die Spec freigegeben?" width="640" />

_Quelle: eigene Aufnahme, Kestrel-Projekt, 10.12.2026 (opencode 2.5.1, Aufgabe 3: kein `+ 1 read`, deshalb geratene Zahlen)._
- `spec.md` nennt 12 m/s sowie 3,8 und 6,5 kg.

### Abschlusskriterien

- `SKILL.md` hat sechs Schritte und kein `TODO` mehr.
- `spec.md` enthält die sechs Abschnitte und richtige Zahlen; es gibt noch keine `mission_check.py`.

### Fallback

- Kein Netz, kein Schlüssel oder keine Zeit mehr: fertigen Stand kopieren, beide Specs liegen dabei:

  ```bash
  cp -r ../examples/m03-missions-check/l03-own-skill/. .
  ```

## Lösung

### Aufgabe 1: Spec ohne Skill schreiben lassen

<details>
<summary>Lösung Aufgabe 1</summary>

Das Ergebnis variiert je Lauf. Aufgezeichnetes Beispiel: `project/examples/m03-missions-check/l03-own-skill/spec-ohne-skill.md`. Dort erfand das Modell acht Eingaben und Regeln wie „Flughöhe höchstens 120 Meter" und „Nutzlast höchstens 500 Gramm"; Wind kommt gar nicht vor. Die Spec klingt vollständig; nur der Vergleich mit dem Auftrag zeigt das Erfundene.

</details>

### Aufgabe 2: Skill fertigstellen

<details>
<summary>Lösung Aufgabe 2</summary>

Fertige Datei: `project/examples/m03-missions-check/l03-own-skill/.opencode/skills/mini-spec/SKILL.md`. Dort steht auch schon Schritt 6 aus Aufgabe 4.

</details>

### Aufgabe 3: Spec mit Skill schreiben lassen

<details>
<summary>Lösung Aufgabe 3</summary>

Aufbau und Tabelle stimmen, die Zahlen meist nicht. Auszug aus einem echten Lauf:

| Wind (m/s) | Startmasse (kg) | Ausgabe |
| --- | --- | --- |
| 10.0 | 12.0 | Erlaubt |
| 12.5 | 10.0 | Erlaubt |

Beides ist falsch: 12 kg und 10 kg liegen über 6,5 kg, und 12,5 m/s liegt über 12 m/s. Das Modell hat `grenzwerte.yaml` nicht geöffnet und Werte geraten (ganze Datei: `spec-aufgabe3.md` im Beispielordner). Liest das Modell die Datei doch schon hier, stimmen die Zahlen; Schritt 6 macht dieses Verhalten verlässlich.

</details>

### Aufgabe 4: Skill verbessern

<details>
<summary>Lösung Aufgabe 4</summary>

opencode zeigt nun `+ 1 read` (`grenzwerte.yaml`), und die Regeln nennen „maximal 12 m/s (aus grenzwerte.yaml)" und „zwischen 3,8 kg und 6,5 kg". Der Fehler ist im Skill behoben und damit für jede künftige Spec, nicht nur für diesen einen Prompt.

</details>
