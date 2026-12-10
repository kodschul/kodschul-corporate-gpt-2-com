# Lab 9.2: Rollen, Pilot-Use-Case und nächste Schritte

**Leitfragen:**

<details>
<summary>Was müsste ein Pilot in drei Monaten zeigen, damit das Team weitermacht?</summary>

Einen gemessenen Nutzen mit Zahl, nicht einen Eindruck: z. B. Bearbeitungszeit je Vorgang vorher und nachher, Anteil richtiger Ergebnisse auf einem eigenen Golden Set (Lab 5.4) über einer vorher festgelegten Schwelle, und dass das Team das Werkzeug tatsächlich nutzt.

</details>

<details>
<summary>Wer im Haus muss zustimmen, bevor ein KI-Werkzeug mit echten Daten arbeitet?</summary>

Mindestens die Verantwortlichen für die Daten (Datenklasse und Zweck, Lab 2.3), IT-Betrieb und IT-Sicherheit (wo das Modell läuft, wer zugreift) und die Fachverantwortung für das Ergebnis. Wo ein Betriebsrat besteht, bestimmt er mit bei der „Einführung und Anwendung von technischen Einrichtungen, die dazu bestimmt sind, das Verhalten oder die Leistung der Arbeitnehmer zu überwachen" (§ 87 Abs. 1 Nr. 6 BetrVG, https://www.gesetze-im-internet.de/betrvg/__87.html, abgerufen am 10.12.2026); bei personenbezogenen Daten kommt der Datenschutzbeauftragte dazu. Welche Stellen darüber hinaus zustimmen, regelt jedes Unternehmen selbst.

</details>

- Ein Pilot ist ein kleiner, gemessener Versuch mit klarem Ende: ein Anwendungsfall, unkritische Daten zuerst, Erfolgskriterium vor dem Start, Entscheidung nach 90 Tagen.
- Rollen gibt es auch im kleinen Team: Jemand verantwortet das Fachergebnis, jemand baut, jemand betreibt, jemand gibt Daten frei, jemand prüft.

## Begriffe

| Begriff | Bedeutung |
| --- | --- |
| Pilot | Zeitlich begrenzter Echtbetrieb eines Anwendungsfalls mit wenigen Nutzern, an dessen Ende eine Entscheidung steht: ausrollen, ändern oder stoppen. |
| Use Case (Anwendungsfall) | Eine konkrete Aufgabe, die das KI-System übernimmt, z. B. „Missionsanfrage in geprüfte Parameter übersetzen". |
| Erfolgskriterium | Messbare Bedingung, ab der der Pilot als erfolgreich gilt, vorab festgelegt, z. B. `parameter_exakt` ≥ 0,80 und Zeit je Vorgang halbiert. |
| KPI (Key Performance Indicator) | Kennzahl, an der Fortschritt gemessen wird, z. B. Latenz, Fehlerquote, Nutzungsrate. |
| Plattform-Team | Team, das gemeinsame Dienste (Modellserver, Router, Monitoring) für andere Teams bereitstellt, damit diese sich auf ihre Fachaufgabe konzentrieren. |
| Fachteam (stream-aligned team) | Team, das für eine fachliche Aufgabe von Anfang bis Ende zuständig ist, z. B. Simulation oder Flugplanung. |
| RACI | Verantwortungsmatrix: je Aufgabe, wer durchführt (Responsible), wer verantwortet (Accountable), wer gefragt wird (Consulted), wer informiert wird (Informed). |

## Rollen und Teamstruktur

| Rolle | Aufgabe | im Kurs gesehen bei |
| --- | --- | --- |
| Fachverantwortung | definiert Aufgabe, Grenzwerte, Erfolgskriterium; gibt Ergebnisse frei | Grenzwerttabelle, Missionsfreigabe (Schicht 5, Lab 5.1) |
| Entwicklung | baut Pipeline, RAG, MCP-Server, Prüfschichten; arbeitet mit dem Coding-Agenten | Module 3, 4, 5, 7 |
| Plattform und Betrieb | Modellserver, Router, Release-Gate, Rollback, Monitoring | Lab 2.3, Modul 6, Lab 9.1 |
| Datenfreigabe | ordnet Dokumente Datenklassen zu, gibt Daten für Index und Prompts frei | `DATA_POLICY.md` (Lab 2.3) |
| Prüfung und Qualität | pflegt Golden Set, Schwellen, Prüfer-Kriterien; prüft Agentenänderungen | Lab 3.2 (Reviewer), Lab 5.3, Lab 5.4 |

<img src="https://thumb.wikimedia.org/wikipedia/commons/thumb/8/88/RACI_Matrix.png/500px-RACI_Matrix.png" alt="RACI-Matrix: Rollen in Spalten, Aufgaben in Zeilen, Zellen mit R, A, C oder I" width="500" />

_Quelle: Wikimedia Commons, „RACI Matrix" (https://commons.wikimedia.org/wiki/File:RACI_Matrix.png), David Morris, CC BY-SA 3.0, abgerufen am 10.12.2026._

Teamstrukturen in Anlehnung an „Team Topologies" (Matthew Skelton, Manuel Pais, 2019):

| Struktur | Wie | passt, wenn |
| --- | --- | --- |
| zentrales KI-Plattform-Team | stellt Modellserver, Router, MCP-Server-Vorlagen, Gate und Monitoring als internen Dienst bereit | mehrere Fachteams wollen KI nutzen; Betrieb und Datenschutz sollen einheitlich sein |
| Fachteams mit KI-Verantwortlichen | je Fachteam eine Person, die Use Cases, Golden Set und Prüfschichten verantwortet | Fachwissen steckt in den Teams; Anwendungsfälle sind sehr verschieden |
| Kombination | Plattform-Team liefert den Unterbau, Fachteams bauen darauf ihre Anwendungsfälle | Regelfall ab dem zweiten produktiven Anwendungsfall |

Martin Fowler fasst den Nutzen einer Plattform so: „the primary benefit of a platform is to reduce the cognitive load on stream-aligned teams" (kognitive Last = was ein Fachteam neben seiner Aufgabe zusätzlich im Kopf behalten muss).

_Quellen: Team Topologies, Key Concepts (https://teamtopologies.com/key-concepts); Martin Fowler, „Team Topologies" (https://martinfowler.com/bliki/TeamTopologies.html), 25.07.2023; abgerufen am 10.12.2026._

## Pilot wählen, messen, entscheiden

| Kriterium für einen guten Pilot | Prüffrage |
| --- | --- |
| klarer Nutzen | Welche Zeit, welche Fehler, welche Kosten spart er, in Zahlen? |
| unkritische Daten zuerst | Reichen Daten der Klasse „oeffentlich" oder „intern"? |
| messbar | Gibt es 15–50 Fälle mit bekanntem richtigem Ergebnis für ein Golden Set? |
| in 90 Tagen machbar | Reichen die Bausteine aus dem Kurs, ohne neue Plattform? |
| begrenzter Schaden | Prüft ein Mensch das Ergebnis, bevor etwas Folgen hat? |

Kennzahlen nach den fünf Kategorien von Google Cloud („Measuring gen AI success", 25.11.2024), mit Kestrel-Beispiel:

| Kategorie | Kestrel-Beispiel | gemessen mit |
| --- | --- | --- |
| Modellqualität | `parameter_exakt`, `antwort_korrekt` | `eval_golden.py` (Lab 5.4) |
| Systemqualität | Latenz, Fehlerquote, Quote „Steht nicht in der Doku" | `report.py` (Lab 6.3) |
| Betrieb | Bearbeitungszeit je Missionsanfrage | Zeitmessung vorher und nachher |
| Nutzung | Anfragen je Woche, Anteil der Planer:innen, die es nutzen | Service-Log |
| Geschäftswert | eingesparte Stunden, vermiedene Fehlplanungen | Hochrechnung aus Betrieb und Nutzung |

_Quelle: Google Cloud, „Measuring gen AI success: A deep dive into the KPIs you need" (https://cloud.google.com/transform/gen-ai-kpis-measuring-ai-success-deep-dive), 25.11.2024, abgerufen am 10.12.2026._

Der Pilot folgt dem PDCA-Zyklus (Plan, Do, Check, Act: planen, umsetzen, messen, entscheiden):

<img src="https://thumb.wikimedia.org/wikipedia/commons/thumb/7/7a/PDCA_Cycle.svg/960px-PDCA_Cycle.svg.png" alt="PDCA-Zyklus: vier Pfeile Plan, Do, Check, Act im Kreis" width="360" />

_Quelle: Wikimedia Commons, „PDCA Cycle" (https://commons.wikimedia.org/wiki/File:PDCA_Cycle.svg), Karn G. Bulsuk, CC BY 4.0, abgerufen am 10.12.2026._

| Woche | Schritt | Ergebnis |
| --- | --- | --- |
| 1–2 | Pilot wählen, Erfolgskriterium und Schwellen festlegen, Daten freigeben lassen | Pilot-Steckbrief, Datenklasse geklärt |
| 2–3 | Golden Set anlegen | 15–50 Fälle mit erwartetem Ergebnis und Quelle |
| 3–8 | Prototyp aus den Kursbausteinen bauen | Pipeline mit Prüfschichten, Gate, Monitoring |
| 9–11 | mit echten Nutzern messen | Kennzahlen je Woche |
| 12 | entscheiden | ausrollen, ändern oder stoppen |

## Fazit

- Rollen festlegen, bevor gebaut wird; im kleinen Team darf eine Person mehrere Rollen haben, aber nie Bauen und Freigeben zugleich.
- Ein Pilot hat ein Erfolgskriterium mit Zahl, ein Golden Set und ein Ende nach 90 Tagen.
- Die Kennzahlen dafür liefern die Skripte aus dem Kurs: `eval_golden.py`, `report.py`, MLflow.

## Rollenliste zum Ausfüllen

| Rolle | Aufgabe im Pilot | Person im Team |
| --- | --- | --- |
| Fachverantwortung | Erfolgskriterium festlegen, Ergebnis freigeben | |
| Entwicklung | Prototyp bauen | |
| Plattform und Betrieb | Modellserver, Gate, Monitoring | |
| Datenfreigabe | Datenklassen festlegen, Daten freigeben | |
| Prüfung und Qualität | Golden Set und Schwellen pflegen | |

## Pilot-Steckbrief zum Ausfüllen

Links das Kestrel-Beispiel, rechts die Vorlage zum Ausfüllen für das eigene Team:

| Feld | Beispiel Kestrel | Pilot des eigenen Teams |
| --- | --- | --- |
| Use Case | Missionsanfragen in geprüfte Parameter übersetzen und Flugzeit berechnen | |
| Schritt aus der Toolchain-Karte (Lab 9.1) | Schritte 1, 2, 4 | |
| Nutzen heute messbar an | Bearbeitungszeit je Anfrage, Tippfehler in Parametern | |
| Datenklasse | intern (keine Wartungsberichte) | |
| Modell und Ort | Cloud für den Prototyp, danach angepasstes kleines Modell lokal (Lab 8.1) | |
| Golden Set | 6 Extraktionsfälle E1–E6, Ausbau auf 30 | |
| Erfolgskriterium | `parameter_exakt` ≥ 0,80, Bearbeitungszeit halbiert, 4 von 5 Planer:innen nutzen es | |
| Menschliche Freigabe | Missionsfreigabe bleibt bei der verantwortlichen Person | |
| Risiken | Kürzel, die im Datensatz fehlen; unklare Formulierungen wie „gut 7 km" | |
| Entscheidung am Ende | nach 90 Tagen: ausrollen, ändern oder stoppen | |

## Nächste Schritte zum Ausfüllen

| Nr | Schritt | wer | bis wann |
| --- | --- | --- | --- |
| 1 | | | |
| 2 | | | |
| 3 | | | |

Im Kestrel-Beispiel: (1) Fachverantwortung legt Schwelle und 30 Golden-Set-Fälle fest; (2) Datenfreigabe bestätigt Klasse „intern" für Missionsanfragen; (3) Entwicklung baut den Prototyp aus `pipeline.py`, `checks.py` und `release.py`.

## Spickzettel Modul 9

| Frage | Antwort |
| --- | --- |
| Speicherbedarf eines Modells | Parameter × Bytes je Parameter (16 Bit: 2, 8 Bit: 1, 4 Bit: ca. 0,6) + ca. 20 % + KV-Cache je Nutzer (Lab 9.1) |
| Modellserver | Ollama für den Einstieg, vLLM bei vielen gleichzeitigen Nutzern |
| Zielarchitektur im eigenen Haus | Kursprojekt mit eigenem `LOCAL_BASE_URL` und `LOCAL_MODEL`; Router, Prüfschichten, Gate und Monitoring bleiben |
| Schritt der Toolchain einordnen | eindeutig definierbar → fest im Code; sehr verschiedene Eingaben → Agent mit Werkzeug-Protokoll; sicherheitsrelevant → Mensch |
| guter Pilot | klarer Nutzen in Zahlen, unkritische Daten zuerst, Golden Set mit 15–50 Fällen, in 90 Tagen machbar, Mensch prüft vor Folgen |
| Pilot-Ablauf (12 Wochen) | Woche 1–2 wählen und Kriterium festlegen → 2–3 Golden Set → 3–8 Prototyp → 9–11 mit Nutzern messen → 12 entscheiden |
| Zustimmung vor echten Daten | Datenverantwortliche, IT-Betrieb und IT-Sicherheit, Fachverantwortung; Betriebsrat (§ 87 Abs. 1 Nr. 6 BetrVG), Datenschutzbeauftragte bei personenbezogenen Daten |
