---
doc_id: testbericht-flugtests
title: Testbericht Flugtests 2026
version: "1.0"
data_class: vertraulich
stand: 2026-01-30
---

# Testbericht Flugtests 2026

Flugtests mit der KX-4 auf dem Testgelände von Kestrel Engineering im Januar 2026. Ziel: Abgleich des Simulationstools mit gemessenen Flugzeiten und Prüfung der Windgrenze.

## Messreihe Flugzeit

Alle Flüge mit Akku 100 %, Reisegeschwindigkeit 12 m/s, Landung bei 72 Wh Restenergie.

| Test | Startmasse | Wind | Temperatur | Flugzeit gemessen | Flugzeit simuliert | Abweichung |
| --- | --- | --- | --- | --- | --- | --- |
| FT-01 | 3,8 kg | 1 m/s | 6 °C | 42,1 min | 43,0 min | 2,1 % |
| FT-02 | 5,0 kg | 2 m/s | 4 °C | 27,9 min | 28,2 min | 1,1 % |
| FT-03 | 5,8 kg | 6 m/s | 5 °C | 19,1 min | 20,0 min | 4,7 % |
| FT-04 | 6,5 kg | 8 m/s | 3 °C | 14,3 min | 15,4 min | 7,7 % |
| FT-05 | 5,0 kg | 0 m/s | −4 °C | 23,1 min | 23,3 min | 0,9 % |

## Ergebnis Simulation

Die Simulation weicht höchstens 7,7 % von den Messwerten ab (FT-04). Bei hoher Startmasse und Wind überschätzt das Modell die Flugzeit leicht. Für die Missionsplanung ist die Reserve von 72 Wh ausreichend.

## Messreihe Wind

| Test | Wind | Positionsabweichung im Schwebeflug | Bewertung |
| --- | --- | --- | --- |
| WT-01 | 8 m/s | 0,4 m | stabil |
| WT-02 | 11 m/s | 0,9 m | stabil |
| WT-03 | 13 m/s | 2,6 m | instabil, Kamerabilder unscharf |
| WT-04 | 15 m/s | 4,8 m | instabil |

## Empfehlung

Die Windgrenze wird von 15 m/s auf 12 m/s gesenkt. Über 12 m/s hält die KX-4 ihre Position nicht mehr ausreichend genau, die Vermessungsdaten sind dann unbrauchbar. Umgesetzt im Betriebshandbuch Version 2.0.
