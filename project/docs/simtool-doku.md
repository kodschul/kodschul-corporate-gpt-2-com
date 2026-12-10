---
doc_id: simtool-doku
title: Simulationstool KX-4 – Reichweiten- und Flugzeitmodell
version: "1.3"
data_class: intern
stand: 2026-03-02
---

# Simulationstool KX-4: Reichweiten- und Flugzeitmodell

Das Simulationstool berechnet für eine geplante Mission den Leistungsbedarf, die Flugzeit, die Reichweite und den Energiebedarf der KX-4. Es ist bewusst einfach gehalten: Die Ergebnisse weichen laut Testbericht Flugtests höchstens 8 % von gemessenen Werten ab. Die Missions-Toolchain ruft das Tool nach der Grenzwertprüfung auf.

## Eingaben

| Eingabe | Feld | Einheit |
| --- | --- | --- |
| Startmasse | takeoff_mass_kg | kg |
| Streckenlänge | route_length_km | km |
| Windgeschwindigkeit | wind_ms | m/s |
| Außentemperatur | temperature_c | °C |
| Ladestand beim Start | battery_soc_pct | % |
| Reisegeschwindigkeit | cruise_speed_ms | m/s, Standard 12 |

## Konstanten

| Konstante | Wert | Bedeutung |
| --- | --- | --- |
| K_LEISTUNG | 54 W/kg^1,5 | Schwebeleistung je kg^1,5 Startmasse |
| C_WIND | 0,004 s²/m² | Mehrbedarf durch Wind, quadratisch |
| AKKU_WH | 360 Wh | Nennenergie Akku KX-B360 |
| RESERVE_WH | 72 Wh | Pflichtreserve bei der Landung (20 %) |
| KAELTE_FAKTOR | 0,85 | nutzbare Energie unter 0 °C |
| START_LANDUNG_WH | 4 Wh | Energie für Start, Steigflug und Landung |

## Formeln

1. **Leistungsbedarf:** P = K_LEISTUNG × m^1,5 × (1 + C_WIND × v_wind²) in W. Die Schwebeleistung eines Multikopters wächst mit der Masse hoch 1,5; Wind erhöht den Bedarf quadratisch.
2. **Nutzbare Energie:** E_nutz = AKKU_WH × Ladestand/100 × (KAELTE_FAKTOR, falls Temperatur unter 0 °C) − RESERVE_WH in Wh.
3. **Flugzeit:** t = E_nutz / P in Stunden, Ausgabe in Minuten.
4. **Reichweite:** R = t × Reisegeschwindigkeit, Ausgabe in km (t in s × v in m/s / 1000).
5. **Energiebedarf einer Mission:** E_mission = P × (Streckenlänge / Reisegeschwindigkeit) + START_LANDUNG_WH in Wh, Flugdauer in Stunden.

## Rechenbeispiel (von Hand)

Startmasse 5,0 kg, kein Wind, Strecke 10 km, Reisegeschwindigkeit 12 m/s:

- m^1,5 = 5,0 × √5,0 = 5,0 × 2,2361 = 11,180
- P = 54 × 11,180 × (1 + 0) = 603,7 W
- Flugdauer der Strecke = 10 000 m / 12 m/s = 833,3 s = 0,23148 h
- E_mission = 603,7 W × 0,23148 h + 4 Wh = 139,8 Wh + 4 Wh = **143,8 Wh**

## Referenzlauf

Der Referenzlauf beschreibt den günstigsten zulässigen Fall: Leermasse 3,8 kg, kein Wind, 20 °C, Akku 100 %, 12 m/s. Ergebnis: P = 400,0 W, Flugzeit 43,2 min, Reichweite 31,1 km. Kein zulässiger Missionslauf darf länger fliegen als der Referenzlauf; ein solches Ergebnis deutet auf einen Fehler in Eingabe oder Rechnung hin.

## Gültigkeitsbereich

Das Modell gilt nur innerhalb der Grenzwerte aus dem Dokument „KX-4 Grenzwerte". Außerhalb liefert es Zahlen ohne Aussagekraft, zum Beispiel negative Flugzeiten bei negativer Masse. Das Tool selbst prüft die Eingaben nicht; die Prüfung ist Aufgabe der Missions-Toolchain.
