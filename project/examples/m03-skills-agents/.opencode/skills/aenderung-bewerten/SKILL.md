---
name: aenderung-bewerten
description: Bewertet, was eine Servicemitteilung an Grenzwerten, Code und Doku der KX-4 ändert, und listet alle betroffenen Stellen. Immer verwenden, wenn sich ein technischer Wert, ein Bauteil oder eine Vorschrift geändert hat.
---

# Auswirkungen einer Servicemitteilung bewerten

1. Führe mit dem Werkzeug `shell` genau diesen Befehl aus, mit dem Pfad der Mitteilung am Ende:
   `python .opencode/skills/aenderung-bewerten/scripts/fundstellen.py <Pfad>`
2. Die Ausgabe enthält die Mitteilung und eine Tabelle mit sieben Zeilen. Gib alle sieben Zeilen wieder und ersetze nur die Fragezeichen:
   - „laut Mitteilung": der neue Wert aus der Mitteilung. Nennt sie nur einen Unterschied („steigt um 0,2 kg"), schreibe ihn wörtlich dazu.
   - „Einstufung": „ändern" bei einem neuen Wert, „bleibt", wenn die Mitteilung das sagt.
3. Zeilen mit „nicht genannt" und „klären" bleiben genau so. Rechne dafür keinen neuen Wert aus.
4. Öffne keine weiteren Dateien und ändere nichts.

Schreibe unter die Tabelle zu jeder Zeile mit „klären" eine Frage an den Fachverantwortlichen. Letzte Zeile: „Änderungen erst nach Freigabe durch den Fachverantwortlichen."
