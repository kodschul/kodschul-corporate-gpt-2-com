# Missionsprüfung für Drohnenmissionen mit der KX-4

## Ziel
Ein Python-Programm, das prüft, ob eine geplante Drohnenmission mit der Vermessungsdrohne KX-4 erlaubt ist.

## Eingabedaten
Das Programm erhält folgende Parameter als Eingabe:

- `mission_id`: Eindeutige Identifikationsnummer der Mission (String)
- `mission_type`: Typ der Mission (z.B. "Vermessung", "Luftbild", "Inspektion")
- `max_flight_altitude`: Maximale geplante Flughöhe in Metern (Integer)
- `distance_to_airport`: Entfernung zum nächsten Flughafen in Kilometern (Integer)
- `flight_duration`: Geplante Flugdauer in Minuten (Integer)
- `payload_weight`: Gewicht der Nutzlast in Gramm (Integer)
- `flight_area`: Art des Fluggebiets (z.B. "Stadt", "Land", "Wasser", "Industrie")
- `night_flight`: Boolean, ob Nachtflug geplant ist

## Regeln für erlaubte Missionen

Die Mission ist erlaubt, wenn ALLE folgenden Bedingungen erfüllt sind:

### 1. Flughöhe
- `max_flight_altitude` <= 120 Meter

### 2. Entfernung zum Flughafen
- `distance_to_airport` >= 5 Kilometer

### 3. Flugdauer
- `flight_duration` <= 30 Minuten

### 4. Nutzlast
- `payload_weight` <= 500 Gramm

### 5. Fluggebiet
- Bei `flight_area` = "Stadt": Nur erlaubt, wenn `max_flight_altitude` <= 50 Meter
- Bei `flight_area` = "Industrie": Nur erlaubt, wenn `night_flight` = False
- Bei `flight_area` = "Wasser": Immer erlaubt
- Bei `flight_area` = "Land": Immer erlaubt

### 6. Nachtflug
- `night_flight` = False

## Grenzwerte
Die Grenzwerte werden aus der Datei `grenzwerte.yaml` gelesen und dürfen nicht als harte Werte im Code definiert werden.

## Ausgabedaten
Das Programm gibt ein Dictionary mit folgenden Feldern zurück:

```python
{
    "mission_id": str,
    "allowed": bool,
    "reason": str  # Nur bei nicht erlaubter Mission: Begründung, warum die Mission nicht erlaubt ist
}
```

## Beispielausgaben

### Erlaubte Mission
```python
{
    "mission_id": "M-2024-001",
    "allowed": True,
    "reason": None
}
```

### Nicht erlaubte Mission
```python
{
    "mission_id": "M-2024-002",
    "allowed": False,
    "reason": "Flugdauer von 45 Minuten überschreitet das Limit von 30 Minuten"
}
```

## Fehlerbehandlung
- Bei ungültigen Eingabedaten (z.B. negative Werte) soll eine ValueError-Ausnahme mit einer aussagekräftigen Fehlermeldung geworfen werden.
- Die Fehlermeldung soll den ungültigen Parameter und den ungültigen Wert enthalten.

## Abhängigkeiten
- Python 3.12
- PyYAML (für das Lesen der Grenzwerte aus `grenzwerte.yaml`)
- pytest (für die Tests)

## Dateistruktur
Alle Dateien liegen direkt im Projektverzeichnis:
- `spec.md` (diese Datei)
- `grenzwerte.yaml` (Grenzwerte für die Prüfung)
- `mission_check.py` (Hauptprogramm)
- `test_mission_check.py` (Tests)

## Testfälle
Die Testfälle in `test_mission_check.py` müssen alle Regeln abdecken und sind nur zu ändern, wenn der Auftrag es ausdrücklich verlangt.
