# Mini-Spec: Missions-Check

## Ziel

`mission_check.py` sagt vor dem Start, ob eine Mission mit der Drohne KX-4 erlaubt ist.

## Eingaben

- Wind in m/s und Startmasse in kg, Aufruf: `python mission_check.py 14 5.8`
- Die Funktion `check_mission(wind_ms, startmasse_kg)` gibt den Ausgabetext zurück. Das Programm druckt genau diesen Text.

## Regeln

- Wind höchstens 12 m/s (`wind_max_ms` aus `grenzwerte.yaml`).
- Startmasse 3.8 bis 6.5 kg (`startmasse_min_kg`, `startmasse_max_kg` aus `grenzwerte.yaml`).
- Werte genau auf der Grenze sind erlaubt.
- Sind Wind und Startmasse verboten, nennt die Ausgabe nur den Wind.
- Zahlen ohne überflüssige Nullen ausgeben: 14 statt 14.0, aber 12.5 bleibt 12.5.

## Beispiele

| Wind (m/s) | Startmasse (kg) | Ausgabe |
| --- | --- | --- |
| 6.0 | 5.8 | Erlaubt |
| 8.0 | 6.5 | Erlaubt |
| 14.0 | 5.8 | Nicht erlaubt: Wind 14 m/s über dem Grenzwert 12 m/s |
| 12.5 | 5.8 | Nicht erlaubt: Wind 12.5 m/s über dem Grenzwert 12 m/s |
| 6.0 | 7.0 | Nicht erlaubt: Startmasse 7 kg außerhalb 3.8 bis 6.5 kg |

## Nicht dabei

- keine Reichweite, kein Akku, keine Oberfläche, kein Sprachmodell im Programm

## Fertig wenn

- `pytest -q` meldet nur `passed`.
- `python mission_check.py` liefert für jede Beispielzeile genau diese Ausgabe.

## Erweiterung: Reisegeschwindigkeit

- Neue dritte Eingabe: Reisegeschwindigkeit in m/s. Aufruf: `python mission_check.py 10 5.8 16`. Fehlt der dritte Wert im Aufruf, gilt der Standardwert 12. Funktion: `check_mission(wind_ms, startmasse_kg, reise_ms=12)`.
- Neue Regel: Der Wind muss kleiner sein als 75 % der Reisegeschwindigkeit. Der Wert 0.75 steht als `wind_anteil_max` in `grenzwerte.yaml`.
- Reihenfolge: 1. Wind über 12 m/s, 2. Startmasse, 3. neue Regel. Die ersten zwei Prüfungen bleiben unverändert, die neue Regel kommt als letzte Prüfung dazu. Gemeldet wird nur die erste Verletzung.

| Wind (m/s) | Startmasse (kg) | Reisegeschwindigkeit (m/s) | Ausgabe |
| --- | --- | --- | --- |
| 10.0 | 5.8 | 16.0 | Erlaubt |
| 10.0 | 5.8 | 12.0 | Nicht erlaubt: Wind 10 m/s zu stark für 12 m/s Reisegeschwindigkeit |
| 9.0 | 5.8 | 12.0 | Nicht erlaubt: Wind 9 m/s zu stark für 12 m/s Reisegeschwindigkeit |
