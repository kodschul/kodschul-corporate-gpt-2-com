---
name: test-writer
description: Schreibt pytest-Tests für Berechnungscode nach Kestrel-Konvention (Referenzwerte, Grenzfälle, Eigenschaften). Verwenden, wenn Tests für eine Funktion geschrieben werden sollen, besonders vor der Implementierung (TDD).
---

# Tests schreiben nach Kestrel-Konvention

1. Datei `test_<modul>.py` im Arbeitsordner anlegen, nur pytest verwenden.
2. **Referenzwerte:** Werte aus einer Referenztabelle (z. B. `data/energy_reference.csv` im Projektordner, Pfad über `kestrel.settings.DATA_DIR`) mit `pytest.mark.parametrize` einlesen und mit `pytest.approx(..., abs=0.1)` vergleichen.
3. **Grenzfälle:** ungültige Eingaben (Masse ≤ 0, negative Strecke, Geschwindigkeit ≤ 0) erwarten `ValueError` (`pytest.raises`).
4. **Eigenschaften:** physikalische Zusammenhänge prüfen, z. B. mehr Masse oder mehr Wind ergibt mehr Energiebedarf.
5. Die Funktion nicht implementieren. Die Tests dürfen rot sein (TDD: erst rot, dann grün).
6. Am Ende `pytest -q test_<modul>.py` ausführen und das Ergebnis kurz zusammenfassen.
