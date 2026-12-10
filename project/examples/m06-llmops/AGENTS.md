# KestrelGPT – Arbeitsordner

Assistent und Missions-Toolchain für die Vermessungsdrohne KX-4 (Kursprojekt, nur Dummy-Daten).

## Befehle

- Skripte starten: `python <skript>.py` (in diesem Ordner, venv aktiv)
- Tests: `pytest -q`
- Konfiguration: `config.yaml` (Endpunkt, Temperatur), Adressen und Key in `../.env`

## Code-Regeln

- Python 3.12, Typ-Hinweise bei allen Funktionen, kurze deutsche Kommentare.
- Modelle nur über `kestrel.llm.chat()` ansprechen, nie direkt mit Adresse oder Key.
- Kleine Änderungen, eine Aufgabe pro Schritt; neue Funktionen bekommen einen Test in `test_<modul>.py`.

## Datenregel

- `DATA_POLICY.md` beachten: „vertraulich" nur an `local`, „geheim" an kein Modell (`router.route`).
- Keine echten Firmendaten, keine Keys in Dateien; `.env` nie lesen oder ausgeben.

## Tests (TDD)

- Tests in `test_*.py` sind für den Agenten gesperrt: nie ändern, abschwächen oder löschen, nur nach ausdrücklicher Anweisung schreiben.
- Ist ein Test rot, wird der Code angepasst, nicht der Test.
