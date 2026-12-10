---
doc_id: kx4-handbuch
title: KX-4 Betriebshandbuch
version: "2.0"
data_class: intern
stand: 2026-02-16
---

# KX-4 Betriebshandbuch (Version 2.0)

Dieses Handbuch gilt für alle Vermessungsdrohnen KX-4 der Kestrel Engineering ab Firmware 4.1. Es ersetzt die Version 1.0 vom April 2025. Die Änderungen stehen in Kapitel 8.

## 1 Überblick

Die KX-4 ist ein elektrisch angetriebener Quadrocopter für Vermessung und Inspektion: Geländeaufnahmen mit der Vermessungskamera VK-20, Inspektion von Brücken, Dächern, Windkraftanlagen und Leitungstrassen. Die Drohne fliegt Missionen entlang einer vorab geplanten Route. Geplant werden Missionen mit der Missions-Toolchain von Kestrel; sie prüft die Grenzwerte aus Kapitel 3 und berechnet Flugzeit und Reichweite mit dem Simulationstool (siehe Doku des Simulationstools).

## 2 Technische Daten

| Merkmal | Wert |
| --- | --- |
| Bauart | Quadrocopter, 4 Rotoren mit 18 Zoll Durchmesser |
| Leermasse inklusive Akku | 3,8 kg |
| Maximale Startmasse (MTOM) | 6,5 kg |
| Maximale Nutzlast | 2,7 kg |
| Akku | KX-B360, Lithium-Ionen 6S, 360 Wh Nennenergie |
| Reisegeschwindigkeit | 6 bis 16 m/s, Standard 12 m/s |
| Schutzart | IP54 (spritzwassergeschützt) |
| Funkreichweite | 8 km Sichtverbindung |
| Firmware | 4.1 |

## 3 Grenzwerte

Die Grenzwerte gelten für jede Mission. Die Missions-Toolchain lehnt Missionen außerhalb dieser Werte ab. Die vollständige Tabelle steht im Dokument „KX-4 Grenzwerte".

### 3.1 Startmasse und Nutzlast

Die maximale Startmasse (MTOM) der KX-4 beträgt 6,5 kg. Die Startmasse ist die Masse der flugbereiten Drohne mit Akku und Nutzlast. Sie liegt zwischen der Leermasse von 3,8 kg und 6,5 kg; daraus ergibt sich eine maximale Nutzlast von 2,7 kg. Eine Startmasse über 6,5 kg ist unzulässig, weil die Motorreserve für Böen dann nicht mehr ausreicht.

### 3.2 Wind

Die KX-4 darf bis zu einer Windgeschwindigkeit von 12 m/s eingesetzt werden, Böen eingeschlossen. Maßgeblich ist der Wind in Flughöhe. Zusätzlich muss der Wind deutlich unter der Reisegeschwindigkeit liegen: Erreicht der Gegenwind 75 % der Reisegeschwindigkeit, kommt die Drohne auf der Route kaum noch voran.

### 3.3 Temperatur

Der zulässige Temperaturbereich liegt zwischen −10 °C und +40 °C Außentemperatur. Unter 0 °C gilt Kapitel 5 (Betrieb bei Kälte).

### 3.4 Akku und Ladestand

Eine Mission darf nur mit mindestens 30 % Ladestand beginnen. Bei der Landung müssen mindestens 72 Wh im Akku verbleiben; das entspricht 20 % der Nennenergie von 360 Wh. Erreicht der Ladestand im Flug 20 %, leitet die Drohne automatisch die Rückkehr zum Startpunkt ein (Return to Home).

### 3.5 Flughöhe und Strecke

Die Flughöhe liegt zwischen 10 m und 120 m über Grund. Eine einzelne Mission ist auf 30 km Streckenlänge begrenzt; längere Routen werden in mehrere Missionen geteilt.

## 4 Flugvorbereitung

1. Wetter prüfen: Wind in Flughöhe, Temperatur, Niederschlag.
2. Akku prüfen: Ladestand mindestens 30 %, Ladezyklen unter 300, keine Beschädigung.
3. Propeller auf Risse prüfen.
4. Mission in der Missions-Toolchain planen; die Toolchain prüft Grenzwerte und Reichweite.
5. Missionsfreigabe durch die verantwortliche Person einholen.
6. Kompass kalibrieren, wenn der Startort mehr als 50 km vom letzten Startort entfernt ist.

## 5 Betrieb bei Kälte

Unter 0 °C Außentemperatur sinkt die nutzbare Energie des Akkus um 15 %. Den Akku vor dem Start auf mindestens 15 °C vorwärmen, zum Beispiel in der beheizten Akkutasche. Die Flugzeit fällt entsprechend kürzer aus; die Missions-Toolchain berücksichtigt den Abschlag automatisch.

## 6 Notfallverfahren

- **Niedriger Ladestand:** Bei 20 % Ladestand kehrt die Drohne automatisch zum Startpunkt zurück.
- **Verbindungsverlust:** Nach 10 Sekunden ohne Funkverbindung steigt die Drohne auf 60 m und kehrt zurück.
- **Motorausfall:** Die KX-4 kann mit drei Motoren nicht weiterfliegen; sie leitet eine kontrollierte Notlandung ein.

## 7 Wartung

| Bauteil | Intervall | Maßnahme |
| --- | --- | --- |
| Propeller | alle 50 Flugstunden oder bei Riss | tauschen |
| Motorlager | alle 200 Flugstunden | prüfen, bei Spiel Motor tauschen |
| Akku KX-B360 | nach 300 Ladezyklen | ersetzen |
| Kompass | bei Ortswechsel über 50 km | kalibrieren |
| Firmware | bei jeder Servicemitteilung | aktualisieren |

## 8 Änderungen gegenüber Version 1.0

- Maximale Startmasse von 7,0 kg auf 6,5 kg gesenkt (verstärkte Kamerahalterung, höhere Motorreserve).
- Windgrenze von 15 m/s auf 12 m/s gesenkt (Ergebnis der Flugtests 2026, siehe Testbericht Flugtests).
- Kapitel 5 „Betrieb bei Kälte" neu.
