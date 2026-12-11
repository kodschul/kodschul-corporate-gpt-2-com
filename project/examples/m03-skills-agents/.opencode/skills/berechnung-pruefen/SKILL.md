---
name: berechnung-pruefen
description: Prüft Berechnungscode des Simulationstools gegen Referenzwerte und physikalische Zusammenhänge. Immer verwenden, wenn simulate.py oder eine andere Rechenfunktion neu geschrieben, geändert oder angezweifelt wird.
---

# Berechnung des Energiebedarfs prüfen

1. Führe mit dem Werkzeug `shell` genau diesen Befehl aus. Heißt das Modul nicht `simulate`, ersetze den Namen am Ende:
   `python .opencode/skills/berechnung-pruefen/scripts/vergleiche.py simulate`
2. Die Ausgabe enthält alles Nötige: Vergleich mit den Referenzwerten und bei Fehlern die Formeln aus der Doku und den Code mit Zeilennummern. Zitiere nur daraus. Rechne nichts im Kopf nach.
3. Gibt es Zeilen mit FALSCH, suche das Muster: Welche Eingabe ist in allen falschen Zeilen größer als 0 und in allen richtigen Zeilen gleich 0?
4. Vergleiche die Formel zu dieser Eingabe Zeichen für Zeichen mit der Codezeile: Faktor, Hochzahl, Vorzeichen.
5. Ändere nichts, weder Code noch Referenzwerte noch Toleranz.

Antworte mit genau diesen Punkten:
- **Vergleich:** Anzahl richtiger und falscher Zeilen, größte Abweichung in Wh
- **Muster:** die gemeinsame Eingabe der falschen Zeilen
- **Formel:** Nummer und Wortlaut aus der Doku
- **Code:** Datei:Zeile und Wortlaut
- **Korrektur:** die geänderte Codezeile

Sind alle Zeilen ok, genügt der Vergleich. Letzte Zeile: „Berechnung in Ordnung" oder „Berechnung fehlerhaft".
