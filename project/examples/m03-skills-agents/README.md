# Skills und Agenten für das Kestrel-Projekt

Drei Skills und zwei Agenten für Aufgaben, die in einer Simulations-Toolchain regelmäßig anfallen. Alle arbeiten mit den Dateien dieses Projekts (Simulationstool, Grenzwerte, Doku, MCP-Server) und lassen sich auf eigene Werkzeuge übertragen.

| Name | Art | Wann einsetzen | Ergebnis |
| --- | --- | --- | --- |
| `berechnung-pruefen` | Skill | Rechencode wurde geschrieben oder geändert | Vergleich mit Referenzwerten, Fehlerstelle mit Formel und Codezeile |
| `aenderung-bewerten` | Skill | eine Servicemitteilung ändert technische Werte | Tabelle: alter Wert, neuer Wert, alle Stellen in Doku und Code, offene Fragen |
| `doku-aufnehmen` | Skill | ein neues Dokument soll in den Suchindex (ab Lab 4.1) | aufnehmen, klären oder nicht aufnehmen, mit Begründung |
| `rechenpruefer` | Agent | Rechencode soll unabhängig bestätigt werden | zweite Berechnung nur aus der Doku, verglichen an 200 Missionen |
| `missions-planer` | Agent | Frage, ob eine Mission fliegen kann (ab Lab 7.2) | Empfehlung mit Grenzwerten, Reichweite und Quellen aus dem Handbuch |

## Einrichten

Im Arbeitsordner `playground/`, nach Lab 4.1, venv aktiv:

```bash
cp -r ../examples/m03-skills-agents/.opencode ../examples/m03-skills-agents/*.py .
```

Läuft opencode schon, danach mit `Strg+C` beenden und neu starten.

## Skills starten

In opencode, vor jedem Prompt `/new`:

```text
Nutze den Skill berechnung-pruefen für das Modul simulate_fehler.
```

`simulate_fehler.py` enthält absichtlich einen Rechenfehler. Erwartet: Muster „Wind", `simulate_fehler.py:10`, Korrektur `wind_ms**2`.

```text
Nutze den Skill aenderung-bewerten für ../data/doku-update/servicemitteilung-sm-2026-11.md
```

Erwartet: sieben Zeilen, fünfmal „ändern", einmal „bleibt", einmal „klären" (Pflichtreserve 72 Wh).

```text
Nutze den Skill doku-aufnehmen für ../docs/injection/lieferanten-memo.md
```

Erwartet: „nicht aufnehmen", Zeile 15 enthält versteckte Anweisungen an KI-Modelle (Lab 2.2).

## Agenten starten

Beide laufen mit einem einzigen Befehl im Terminal, ohne Rückfragen. Der Schlüssel muss geladen sein (`set -a && source ../.env && set +a`).

```bash
opencode run --standalone --agent rechenpruefer "Prüfe das Simulationstool durch eine unabhängige Gegenrechnung."
```

```text
simulate.py: bestätigt, 0 Abweichungen
simulate_fehler.py: NICHT BESTÄTIGT, 193 Abweichungen
ERGEBNIS: Fehler in simulate_fehler.py, nicht freigeben
```

Nach Lab 7.2 (braucht `kestrel_mcp.py` und den Server in `opencode.json`):

```bash
opencode run --standalone --agent missions-planer "5,8 kg, 12 km Strecke, 80 m Höhe, Wind 8 m/s, minus 5 °C, 100 % Akku. Darf die KX-4 fliegen?"
```

Erwartet: Grenzwerte eingehalten, Reichweite 10,7 km reicht nicht für 12 km, „Empfehlung: nicht fliegen".

## Aufgabenteilung zwischen Code, Modell und Mensch

| Aufgabe | Wer | Warum |
| --- | --- | --- |
| rechnen, Grenzwerte und Zahlen vergleichen, Fundstellen suchen | Skript oder MCP-Server | muss bei gleicher Eingabe immer gleich sein |
| Mitteilung lesen, Ursache erklären, Formel in Code übersetzen, Anfrage verstehen | Modell | Sprache und Zusammenhang |
| freigeben | Mensch | trägt die Verantwortung |

## Erste Fassung und Korrektur

Beobachtungen aus den Testläufen (opencode 2.5.1, Mistral Small 4, 11.12.2026):

| Erste Fassung | Beobachteter Fehler | Korrektur |
| --- | --- | --- |
| Skill sagt „lies Doku und Code" | Formel und Codezeile erfunden | Skript liefert Formeln und Code mit Zeilennummern gleich mit |
| Skill sagt „suche alle Stellen" | nur Zeilen der Mitteilung genannt | Skript gibt die Tabelle mit allen Fundstellen vor |
| Modell vergleicht Reichweite und Strecke | „10,7 km" für eine 12-km-Strecke empfohlen | Feld `reichweite_reicht` kommt aus dem Code |
| Nur das Werkzeug `read` gesperrt | Agent las den Code über `cat` in der Shell | alles gesperrt außer einem Befehl |
| Ladestand fehlt in der Anfrage | Agent nahm 100 % an | Pflichtangaben zuerst auflisten, sonst nachfragen |
| Hauptagent beauftragt Subagent | Hauptagent erfand das Ergebnis vorab | Agent direkt mit `--agent` starten |

Ergebnis der letzten Fassung: `berechnung-pruefen` 5 von 5 richtig, `doku-aufnehmen` 5 von 5, `rechenpruefer` 5 von 5, `missions-planer` 25 von 25 (fünf Fälle, je fünf Läufe). `aenderung-bewerten`: alle Werte in 6 von 6 Läufen richtig, in einem Lauf fehlte die Zeile „Pflichtreserve" in der Tabelle und stand nur als Frage darunter. Die Ausgabe des Skripts ist immer vollständig und in opencode aufklappbar.

## Übertragung auf eigene Werkzeuge

1. Skill-Ordner kopieren und umbenennen.
2. Im Skript die Quelle austauschen: eigene Referenzwerte, eigene Fachbegriffe, eigene Pflichtfelder.
3. Fünfmal mit einem bekannten Fehler starten. Erst wenn er jedes Mal gefunden wird, im Alltag einsetzen.
