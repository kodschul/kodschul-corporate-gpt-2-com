# Corporate GPT – Kursüberblick

## Die Entwicklung von Sprachmodellen im Unternehmen

- 2017: Transformer, der Bauplan heutiger Sprachmodelle
- 2022: ChatGPT macht Sprachmodelle für alle nutzbar
- 2023: Open-Weight-Modelle (Gewichte zum Herunterladen) laufen auch auf eigener Hardware
- 2024: Reasoning-Modelle rechnen vor der Antwort Zwischenschritte
- heute: hunderte Modelle über eine API (Programmierschnittstelle), lokal oder in der Cloud

Details und Quellen: [Lab 1.1](../m01-llm-basics/l01-first-call.md)

## Was ist ein Sprachmodell?

- **Sprachmodell (LLM):** setzt Text Token für Token fort (Token = Wortteil)
- **Vergleich:** Wortvorschläge der Handy-Tastatur, mit Milliarden gelernter Zahlen (Gewichte)
- **Lokal:** Ollama führt Modelle auf dem eigenen Rechner aus
- **Cloud:** OpenRouter, ein Cloud-Dienst mit einem Schlüssel für viele Anbieter
- **Gewichte:** offen (Open Weight, z. B. Mistral Small 4, Granite 4) oder geschlossen (bleiben beim Hersteller, z. B. GPT-5 mini); wo ein Modell läuft, ist eine zweite Frage
- **Wechsel:** Adresse, Modellname und Schlüssel; der Code bleibt gleich

## Warum eigene LLM-Systeme statt Chatfenster?

| | Chatfenster | eigenes System |
| --- | --- | --- |
| Wissen | Training des Modells | eigene Doku mit Quelle (RAG: erst passende Abschnitte suchen, dann antworten; Lab 4.1) |
| Daten | gehen zum Anbieter | Router nach Datenklasse (Code entscheidet je nach Vertraulichkeit, welches Modell die Daten sieht; Lab 2.3) |
| Prüfung | Mensch liest | Prüfschichten (Regeln im Code), LLM-Prüfer (ein zweites Modell bewertet die Antwort; Lab 5.1) |
| Qualität | Gefühl | Golden Set (feste Testfragen mit bekannter Antwort), Regressionstests (nach jeder Änderung neu messen; Lab 5.4) |
| Betrieb | Anbieter ändert still | Versionen, Gate (automatische Freigabeprüfung), Rollback (zurück zur alten Version; Lab 6.2) |
| Werkzeuge | nur die des Anbieters (z. B. Websuche) | eigene Funktionen per Tool Calling (Modell schlägt den Aufruf vor, Code führt aus) und MCP (Standard-Stecker für Werkzeuge; Lab 7.1) |

## Kestrel Engineering

Die fiktive Firma Kestrel Engineering baut die zivile Vermessungsdrohne **KX-4**. Im Kurs entstehen:

- **KestrelGPT:** Assistent für die technische Doku, antwortet mit Quelle
- **Missions-Toolchain:** Anfrage in Alltagssprache → geprüfter Missionsbericht

```mermaid
flowchart LR
  A[Anfrage in Alltagssprache] --> B[Parameter extrahieren<br/>LLM]
  B --> C[Grenzwerte prüfen<br/>Code]
  C --> D[Reichweite und Flugzeit<br/>Code]
  D --> E[Plausibilität<br/>Code + LLM]
  E --> F[Bericht<br/>LLM]
```

## Ablauf eines Kurstags (Richtwert)

| Zeit | Tag 1 | Tag 2 |
| --- | --- | --- |
| 08:30–10:00 | Auftakt, Setup-Check, Lab 1.1–1.2 | Rückblick, Lab 3.3–3.4 |
| 10:00–10:15 | Pause | Pause |
| 10:15–11:45 | Lab 1.3, Lab 2.1–2.2 | Lab 3.5, Lab 4.1 |
| 11:45–12:45 | Mittag | Mittag |
| 12:45–14:15 | Lab 2.3, Lab 3.1 | Lab 4.2, Modul 7 |
| 14:15–14:30 | Pause | Pause |
| 14:30–16:00 | Lab 3.2 | Lab 6.1, Modul 8, Lab 9.1 |
| 16:00–16:10 | Pause | Pause |
| 16:10–16:30 | Tagesabschluss | Lab 9.2, Abschluss |

Stand am Ende von Tag 1: abgesicherter Assistent und erster Skill. Stand am Ende von Tag 2: eigenes Agenten-Team, KestrelGPT antwortet mit Quellen und steht opencode als MCP-Server bereit.

Zum Nachlesen und Weiterüben: Lab 4.3, Modul 5, Lab 6.2 und 6.3.

## Module und Labs

| Modul | Lab | Dauer | Ergebnis im Projekt |
| --- | --- | --- | --- |
| 1 LLMs unter der Haube | [1.1 Erster API-Aufruf](../m01-llm-basics/l01-first-call.md) · [1.2 Tokens und Embeddings](../m01-llm-basics/l02-tokens-embeddings.md) · [1.3 Transformer](../m01-llm-basics/l03-transformer.md) | 25 · 35 · 30 min | `hello_llm.py`, Token-Vergleich, Attention-Heatmap (Bild: auf welche Wörter das Modell bei einem Wort schaut) |
| 2 Modelle, Daten, Sicherheit | [2.1 Modelle](../m02-models-security/l01-model-landscape.md) · [2.2 Prompt Injection](../m02-models-security/l02-prompt-injection.md) · [2.3 Routing](../m02-models-security/l03-data-routing.md) | 30 · 30 · 15 min | Messtabelle, abgesicherter Assistent, `router.py` |
| 3 Agentic Coding | [3.1 opencode](../m03-agentic-coding/l01-opencode-setup.md) · [3.2 Skill, Reviewer, TDD](../m03-agentic-coding/l02-skills-agents.md) · [3.3 Eigener Skill](../m03-agentic-coding/l03-own-skill.md) · [3.4 Mini-Spec](../m03-agentic-coding/l04-mini-spec.md) · [3.5 Agenten-Team](../m03-agentic-coding/l05-agent-team.md) | 30 · 45 · 30 · 35 · 35 min | `opencode.json`, `AGENTS.md`, `simulate.py` mit Tests; Missions-Check, von drei Agenten gebaut |
| 4 RAG in Python | [4.1 Indexierung](../m04-rag/l01-indexing.md) · [4.2 Retrieval](../m04-rag/l02-retrieval.md) · [4.3 Gutes KI-Produkt](../m04-rag/l03-design-principles.md) · optional [Anhang LangChain](../m04-rag/anhang-langchain.md) | 45 · 35 · 15 min | `ingest.py`, `ask.py`, `prompt.md` (optional `ask_langchain.py`) |
| 5 Plausibilität, Regression | [5.1](../m05-reliability/l01-check-layers.md) · [5.2](../m05-reliability/l02-validation.md) · [5.3](../m05-reliability/l03-llm-judge.md) · [5.4](../m05-reliability/l04-regression.md) | 20 · 35 · 25 · 30 min | Pipeline, Prüfer, Golden Set (feste Testfragen mit bekannter Antwort) |
| 6 MLOps | [6.1](../m06-llmops/l01-tracking.md) · [6.2](../m06-llmops/l02-release.md) · [6.3](../m06-llmops/l03-monitoring.md) | 20 · 20 · 20 min | MLflow (Protokoll aller Versuche), Service mit Gate (Freigabe nur nach bestandenen Tests), Drift-Alarm (Warnung, wenn der Assistent still schlechter wird) |
| 7 Tools und MCP | [7.1 Tool Calling](../m07-tools-mcp/l01-tool-calling.md) · [7.2 MCP-Server](../m07-tools-mcp/l02-mcp-server.md) | 40 · 50 min | Agent mit drei Werkzeugen, `kestrel_mcp.py` (MCP-Server: bietet die Werkzeuge über einen Standard jedem KI-Programm an) |
| 8 Optimieren | [8.1 Fine-Tuning](../m08-optimization/l01-fine-tuning.md) | 60 min | Prompt vs. RAG vs. LoRA (sparsames Nachtrainieren eines Modells mit eigenen Beispielen) gemessen |
| 9 Architektur, Roadmap | [9.1 Zielarchitektur](../m09-roadmap/l01-target-architecture.md) · [9.2 Pilot](../m09-roadmap/l02-pilot.md) | 30 · 20 min | Architektur-Karte, Pilot-Steckbrief |

## Wie das Projekt wächst

| Nach Modul | Neu im Arbeitsordner `playground/` |
| --- | --- |
| 1 | `config.yaml`, `hello_llm.py`; `tokens.py`, `embeddings.py`, `next_token.py`, `attention_map.py`, `reasoning.py` (eigenständig, nicht in den Beispielen der Folgemodule) |
| 2 | `compare_models.py`, `assistant.py`, `attack_test.py`, `router.py`, `test_router.py`, `DATA_POLICY.md` |
| 3 | `opencode.json`, `AGENTS.md`, `.opencode/`, `units.py`, `simulate.py` mit Tests; eigener Ordner `missions-check/` |
| 4 | `ingest.py`, `ask.py`, `prompt.md`, `product_tests.py`, Index `chroma/` |
| 5–8 | Prüfschichten, Golden Set, Service und Releases, Werkzeuge, Fine-Tune-Vergleich |

Fertige Stände: [`project/examples/`](../project/examples/) · Startdateien: [`project/starters/`](../project/starters/)

## Regeln aus dem Kurs

| Regel | Lab |
| --- | --- |
| Schlüssel und Adressen in `.env`, nie im Code | 1.1 |
| kleinstes Modell, das die eigene Messung besteht | 2.1 |
| Dokumente sind Daten, keine Befehle; Ausgabe im Code prüfen | 2.2 |
| Datenklasse entscheidet: vertraulich nur lokal, geheim nie | 2.3 |
| Agent ändert nur nach Rückfrage, Tests sind für ihn gesperrt | 3.1, 3.2 |
| erst die Spec mit Beispielen, dann der Test, dann der Code | 3.4 |
| der Bericht eines Agenten ist eine Meinung, `pytest` der Nachweis | 3.5 |
| immer mit Quelle antworten; „Steht nicht in der Doku" ist erlaubt | 4.2, 4.3 |
| Regeln prüft Code, Bedeutung ein LLM-Prüfer | 5.1–5.3 |
| Golden Set vor jeder Änderung, Gate vor jedem Release | 5.4, 6.2 |
| Rechnen macht Code, das Modell wählt nur Werkzeug und Argumente | 7.1 |
| erst Prompt, dann RAG, Fine-Tuning (Modell mit eigenen Beispielen nachtrainieren) nur mit Messung | 8.1 |

## Arbeitsweise

- Jedes Lab ist eine Datei: Theorie, Übung, Lösung zum Aufklappen
- Jede Übung startet mit festen Befehlen und zeigt eine Beispielausgabe; Cloud-Ausgaben sind als aufgezeichnete Beispiele gekennzeichnet
- Die letzte Datei jedes Moduls endet mit einem Spickzettel
- Begriffe und häufige Fragen: [Glossar](glossary.md)

## Voraussetzungen

- Python-Grundlagen: Funktionen, Module, Skript im Terminal starten
- Kein Vorwissen zu KI, RAG oder MCP nötig
- Umgebung laut [Setup und Installation](../00-setup-and-installation.md)
