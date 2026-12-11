# spec.md

## Ziel
Prüfen, ob eine Mission mit der Vermessungsdrohne KX-4 erlaubt ist.

## Eingaben
- Windgeschwindigkeit: in m/s
- Startmasse: in kg

## Regeln
- Windgeschwindigkeit darf maximal 12 m/s betragen (aus grenzwerte.yaml)
- Startmasse muss zwischen 3,8 kg und 6,5 kg liegen (aus grenzwerte.yaml)

## Beispiele

| Windgeschwindigkeit (m/s) | Startmasse (kg) | Ausgabe |
|---------------------------|-----------------|---------|
| 10 | 5.0 | Erlaubt |
| 12 | 5.0 | Erlaubt |
| 13 | 5.0 | Nicht erlaubt |
| 10 | 3.5 | Nicht erlaubt |
| 10 | 7.0 | Nicht erlaubt |

## Nicht dabei
- Andere Eingaben oder Grenzwerte
- Benutzerinteraktion oder Logging
- Hardware-Tests oder Sensoren

## Fertig wenn
- `mission_check.py` existiert
- `grenzwerte.yaml` wird eingelesen
- Die Funktion `mission_erlaubt(wind_geschwindigkeit, startmasse)` gibt True oder False zurück
- Alle Tests in `test_mission_check.py` bestehen
