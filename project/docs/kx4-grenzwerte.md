---
doc_id: kx4-grenzwerte
title: KX-4 Grenzwerte (Tool-Limits der Missions-Toolchain)
version: "2.0"
data_class: intern
stand: 2026-02-16
---

# KX-4 Grenzwerte

Diese Tabelle ist die verbindliche Quelle der Tool-Limits in der Missions-Toolchain. Sie entspricht dem Betriebshandbuch Version 2.0, Kapitel 3. Die Datei `data/limits.yaml` enthält dieselben Werte maschinenlesbar; ein Test prüft, dass beide übereinstimmen.

## Grenzwerte je Missionsparameter

| Parameter | Feld | Minimum | Maximum | Einheit |
| --- | --- | --- | --- | --- |
| Startmasse | takeoff_mass_kg | 3.8 | 6.5 | kg |
| Streckenlänge | route_length_km | 0.5 | 30 | km |
| Flughöhe über Grund | altitude_m | 10 | 120 | m |
| Windgeschwindigkeit | wind_ms | 0 | 12 | m/s |
| Außentemperatur | temperature_c | -10 | 40 | °C |
| Ladestand beim Start | battery_soc_pct | 30 | 100 | % |
| Reisegeschwindigkeit | cruise_speed_ms | 6 | 16 | m/s |

## Plausibilitätsregeln

| Regel | Wert | Begründung |
| --- | --- | --- |
| Wind im Verhältnis zur Reisegeschwindigkeit | Wind unter 75 % der Reisegeschwindigkeit | sonst kommt die Drohne gegen den Wind kaum voran |
| Energiereserve bei der Landung | mindestens 72 Wh | 20 % der Nennenergie von 360 Wh |
| Reichweite | berechnete Reichweite mindestens so groß wie die Streckenlänge | sonst ist die Mission nicht durchführbar |

## Standardwerte

Fehlt in einer Missionsanfrage die Reisegeschwindigkeit, gilt der Standardwert 12 m/s. Alle anderen Parameter sind Pflichtangaben; fehlt einer, wird die Mission nicht geplant, sondern nachgefragt.
