
## Erweiterung: Reisegeschwindigkeit

- Neue dritte Eingabe: Reisegeschwindigkeit in m/s. Aufruf: `python mission_check.py 10 5.8 16`. Fehlt der dritte Wert im Aufruf, gilt der Standardwert 12. Funktion: `check_mission(wind_ms, startmasse_kg, reise_ms=12)`.
- Neue Regel: Der Wind muss kleiner sein als 75 % der Reisegeschwindigkeit. Der Wert 0.75 steht als `wind_anteil_max` in `grenzwerte.yaml`.
- Reihenfolge: 1. Wind über 12 m/s, 2. Startmasse, 3. neue Regel. Die ersten zwei Prüfungen bleiben unverändert, die neue Regel kommt als letzte Prüfung dazu. Gemeldet wird nur die erste Verletzung.

| Wind (m/s) | Startmasse (kg) | Reisegeschwindigkeit (m/s) | Ausgabe |
| --- | --- | --- | --- |
| 10.0 | 5.8 | 16.0 | Erlaubt |
| 10.0 | 5.8 | 12.0 | Nicht erlaubt: Wind 10 m/s zu stark für 12 m/s Reisegeschwindigkeit |
| 9.0 | 5.8 | 12.0 | Nicht erlaubt: Wind 9 m/s zu stark für 12 m/s Reisegeschwindigkeit |
