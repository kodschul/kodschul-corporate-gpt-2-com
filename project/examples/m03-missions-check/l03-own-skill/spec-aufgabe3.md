# spec.md

## Ziel
Prüfen, ob eine Drohnenmission mit der Vermessungsdrohne KX-4 erlaubt ist.

## Eingaben
- Windgeschwindigkeit: in m/s
- Startmasse der Drohne: in kg

## Regeln
- Die Grenzwerte für Wind und Startmasse werden aus `grenzwerte.yaml` gelesen.
- Eine Mission ist erlaubt, wenn:
  - Windgeschwindigkeit <= max_Wind
  - Startmasse <= max_Startmasse
- Die Grenzwerte sind harte Limits (keine Toleranzen).

## Beispiele

| Wind (m/s) | Startmasse (kg) | Ergebnis |
|-------------|------------------|----------|
| 10.0        | 12.0             | Erlaubt  |
| 12.5        | 10.0             | Erlaubt  |
| 13.0        | 10.0             | Verboten |
| 10.0        | 12.5             | Verboten |

## Nicht dabei
- Echtzeit-Daten oder externe APIs
- Benutzerinteraktion oder Logging
- Behandlung von Dateifehlern (Datei existiert immer)
- Rundung oder Formatierung der Ausgabe

## Fertig wenn
- `mission_check.py` existiert
- `grenzwerte.yaml` existiert
- Tests in `test_mission_check.py` bestehen
- `pytest -q` erfolgreich läuft
