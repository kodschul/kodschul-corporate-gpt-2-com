# Lab 3.4: Missions-Check nach Mini-Spec bauen lassen

**Leitfragen:**

<details>
<summary>Woher ist bekannt, dass eine Berechnung stimmt, bevor sie programmiert ist?</summary>

Aus Fällen mit bekanntem Ergebnis: Handrechnung, Handbuch, Messung. Wer solche Fälle zuerst aufschreibt, hat einen Maßstab, der nicht vom Code abhängt.

</details>

<details>
<summary>Welche Grenze eines Werkzeugs steht heute nur im Kopf erfahrener Kolleg:innen?</summary>

Oft sind es Einsatzgrenzen und Gültigkeitsbereiche von Rechenmodellen. Solange sie nirgends stehen, prüft sie auch keine Software.

</details>

<details>
<summary>Was soll ein Programm bei einem verbotenen Wert tun: abbrechen, korrigieren oder nachfragen?</summary>

Ablehnen und den Grund mit Wert, Einheit und Grenze nennen. Stilles Korrigieren verdeckt den Fehler.

</details>

- Beispiele mit Eingabe und genauer Ausgabe sind der wichtigste Teil der Spec: Aus jeder Zeile wird ein Test.
- Zuerst entsteht der Test, dann der Code. Der Agent darf den Test nicht ändern.
- Grenzwerte stehen in einer Datei und werden vom Code geprüft, nicht vom Sprachmodell.

## Begriffe

| Begriff | Bedeutung |
| --- | --- |
| Spec-driven | Arbeitsweise: erst beschreiben, dann freigeben, dann bauen lassen |
| Test | kleines Programmstück, das eine Funktion aufruft und das Ergebnis mit dem erwarteten Wert vergleicht |
| rot / grün | Test schlägt fehl (`failed`, `error`) / Test besteht (`passed`) |
| TDD | Test-Driven Development: zuerst der Test (rot), dann der Code, bis der Test grün ist |
| `pytest -q` | Befehl, der alle Dateien `test_*.py` im Ordner ausführt und kurz zusammenfasst |

## Vom Beispiel zum Test

Eine Zeile der Spec:

| Wind (m/s) | Startmasse (kg) | Ausgabe |
| --- | --- | --- |
| 14.0 | 5.8 | Nicht erlaubt: Wind 14 m/s über dem Grenzwert 12 m/s |

Der Test dazu:

```python
def test_wind_zu_stark():
    assert check_mission(14.0, 5.8) == "Nicht erlaubt: Wind 14 m/s über dem Grenzwert 12 m/s"
```

`assert` heißt „das muss stimmen". Liefert `check_mission` einen anderen Text, ist der Test rot.

<img src="https://thumb.wikimedia.org/wikipedia/commons/thumb/a/a2/Tdd-abstract.png/960px-Tdd-abstract.png" alt="TDD-Kreislauf: erst ein fehlschlagender Test (rot), dann Code, bis er besteht (grün), dann aufräumen" width="360" />

_Quelle: Kristijan Kralj, Wikimedia Commons (https://commons.wikimedia.org/wiki/File:Tdd-abstract.png), CC0, abgerufen am 10.12.2026._

## Aufgabenteilung zwischen Code, KI und Mensch

| Aufgabe | Wer | Warum |
| --- | --- | --- |
| Grenzwert prüfen (Wind ≤ 12 m/s) | Code | eindeutig, jedes Mal gleich, kostenlos |
| Code und Tests schreiben | Agent | schnell, durch Tests kontrolliert |
| Beispiele festlegen, Spec freigeben | Mensch | nur das Fachwissen sagt, was richtig ist |

Im fertigen Missions-Check steckt kein Sprachmodell. Die KI hilft beim Bauen, die Prüfung selbst ist gewöhnlicher Code.

## Typische Fehler

| Symptom | Ursache | Lösung |
| --- | --- | --- |
| `pytest -q` meldet `error` statt `failed` | `mission_check.py` gibt es noch nicht | vor Aufgabe 3 richtig so |
| opencode schreibt Test und Code in einem Schritt | Auftrag war zu offen | `mission_check.py` löschen, Prompt aus Aufgabe 2 wörtlich verwenden |
| `No module named 'yaml'` | Projekt-Umgebung nicht aktiv | `source ~/project/.venv/bin/activate` |
| Ausgabe weicht um ein Zeichen ab, z. B. `14.0` | Regel zur Zahlenausgabe fehlt im Code | in opencode melden: „`python mission_check.py 14 5.8` zeigt 14.0, die Spec verlangt 14. Korrigiere den Code." |

## Fazit

- Wer gute Beispiele schreibt, steuert den Agenten.
- Test zuerst, Tests gesperrt: So lässt sich fremder Code beurteilen, ohne jede Zeile zu verstehen.
- Feste Regeln gehören in Code und Datei.

Die Übung macht aus der Spec einen lauffähigen Missions-Check.

## Übung: Test und Code aus der Spec erzeugen

**Dauer:** ca. 25 Minuten
**Ändert die Kestrel-Projektbasis?** Ja — `test_mission_check.py` und `mission_check.py` entstehen; Lab 3.5 erweitert sie.

### Vorbereitung

opencode aus Lab 3.3 bleibt offen. Öffne ein **zweites Terminal** für die Prüfbefehle:

```bash
cd ~/project              # Projektordner; auf dem eigenen Rechner: Ordner project/ der Kursunterlagen
source .venv/bin/activate
cd missions-check
```

Wiedereinstieg, nur wenn Lab 3.3 fehlt:

```bash
cd ~/project
cp -r examples/m03-missions-check/l03-own-skill missions-check
cd missions-check
```

### Aufgaben

#### Aufgabe 1: Eigene Spec prüfen, gemeinsame Spec übernehmen

Lies die eigene `spec.md` mit vier Fragen: Stimmen die Grenzwerte? Hat jede Eingabe eine Einheit? Steht etwas darin, das niemand verlangt hat? Ist klar, wann es fertig ist?

Lege die eigene Spec danach zur Seite und übernimm die gemeinsame, damit alle mit denselben Beispielen weiterbauen (zweites Terminal):

```bash
mv spec.md spec-eigene.md
cp ../starters/m03-l04-spec.md spec.md
```

Vergleiche beide Dateien im Editor. Zwei Angaben in der gemeinsamen Spec fehlen in der eigenen meistens: der Aufruf im Terminal und der genaue Text jeder Ausgabe.

#### Aufgabe 2: Nur den Test schreiben lassen

Gib in opencode `/new` ein und danach:

```text
Die Spec ist freigegeben. Schreibe nur test_mission_check.py: genau ein Test für jede Zeile der Tabelle Beispiele in spec.md. Schreibe mission_check.py noch nicht.
```

Prüfe im zweiten Terminal:

```bash
pytest -q 2>&1 | tail -1
```

Erwartete Ausgabe (die Zeit variiert):

```text
1 error in 0.11s
```

Rot ist hier richtig: Der Code fehlt noch.

#### Aufgabe 3: Code bauen lassen

Wieder `/new`, danach:

```text
Baue jetzt mission_check.py nach spec.md, bis pytest -q nur passed meldet. Ändere test_mission_check.py nicht. Starte danach python mission_check.py mit jeder Beispielzeile und vergleiche die Ausgabe mit spec.md.
```

Der letzte Satz ist wichtig: Tests rufen nur die Funktion auf. Ob das Programm im Terminal läuft, zeigt erst der Start.

Prüfe im zweiten Terminal:

```bash
pytest -q 2>&1 | tail -1
```

Erwartete Ausgabe:

```text
5 passed in 0.02s
```

#### Aufgabe 4: Missions-Check selbst ausprobieren

```bash
python mission_check.py 6 5.8
python mission_check.py 14 5.8
python mission_check.py 6 7
```

Erwartete Ausgabe:

```text
Erlaubt
Nicht erlaubt: Wind 14 m/s über dem Grenzwert 12 m/s
Nicht erlaubt: Startmasse 7 kg außerhalb 3.8 bis 6.5 kg
```

Ändere danach in `grenzwerte.yaml` den Wert `wind_max_ms` auf `15`, starte `python mission_check.py 14 5.8` erneut und stelle die `12` wieder her.

### Checkpoint

- `pytest -q` meldet `5 passed`.
- Die drei Aufrufe liefern genau die Texte oben.
- Mit `wind_max_ms: 15` ist Wind 14 erlaubt, ohne dass der Code geändert wurde.

### Abschlusskriterien

- `spec.md`, `test_mission_check.py` und `mission_check.py` liegen in `missions-check/`.
- `wind_max_ms` steht wieder auf `12`.

### Erweiterung

Ergänze in der Tabelle in `spec.md` einen eigenen Fall, z. B. eine zu leichte Drohne mit 3 kg, und lass opencode nur den Test dazu schreiben. Ist er sofort grün?

### Fallback

- Kein Netz oder keine Zeit mehr: fertigen Stand kopieren und mit Aufgabe 4 weitermachen:

  ```bash
  cp -r ../examples/m03-missions-check/l04-mini-spec/. .
  ```

## Lösung

### Aufgabe 1: Eigene Spec prüfen, gemeinsame Spec übernehmen

<details>
<summary>Lösung Aufgabe 1</summary>

Gemeinsame Spec: `project/examples/m03-missions-check/l04-mini-spec/spec.md`. Im aufgezeichneten Lauf stimmten die Grenzwerte der eigenen Spec, aber „gibt True oder False zurück" widersprach der eigenen Tabelle mit „Erlaubt" und „Nicht erlaubt". Solche Widersprüche löst ein Agent durch Raten.

</details>

### Aufgabe 2: Nur den Test schreiben lassen

<details>
<summary>Lösung Aufgabe 2</summary>

`test_mission_check.py` hat fünf Funktionen `test_…`, eine je Tabellenzeile. `pytest` bricht mit `error` ab, weil der Import von `mission_check` scheitert.

</details>

### Aufgabe 3: Code bauen lassen

<details>
<summary>Lösung Aufgabe 3</summary>

Referenz: `project/examples/m03-missions-check/l04-mini-spec/mission_check.py`. Der eigene Code darf anders aussehen; entscheidend sind die grünen, unveränderten Tests.

</details>

### Aufgabe 4: Missions-Check selbst ausprobieren

<details>
<summary>Lösung Aufgabe 4</summary>

Der Grenzwert kommt aus `grenzwerte.yaml`. Bleibt die Ablehnung trotz `15` bestehen, steht die Zahl im Code; Auftrag für opencode: „Lies den Grenzwert aus `grenzwerte.yaml` statt ihn in den Code zu schreiben."

</details>

### Erweiterung

<details>
<summary>Lösung Erweiterung</summary>

Ja, der Test ist sofort grün: Die Untergrenze 3,8 kg steht schon in Regel und Code. Erwarteter Text: `Nicht erlaubt: Startmasse 3 kg außerhalb 3.8 bis 6.5 kg`.

</details>
