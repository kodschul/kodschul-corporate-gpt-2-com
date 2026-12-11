<div align="center">

<img src="assets/kodschul-logo.png" alt="Kodschul" width="220" />

# Corporate GPT

2-Tage-Workshop · Python, Ollama, OpenRouter · Deutsch

**Eigene LLM-Assistenten bauen, prüfen und betreiben – lokal und in der Cloud**

</div>

---

[Worum es geht](#worum-es-geht) · [Start](#start) · [Tag 1](#tag-1) · [Tag 2](#tag-2) · [Hilfe](#hilfe)

## Worum es geht

- Ein Chatfenster beantwortet Fragen; im Unternehmen braucht es eigene Doku als Quelle, Prüfungen, Datenregeln und Betrieb.
- Gebaut wird ein durchgängiges Python-Projekt: der Assistent KestrelGPT mit RAG (erst in der Doku suchen, dann mit Quelle antworten) und eine Missions-Toolchain.
- Prüfen und Betreiben: Prüfschichten (Code prüft jede Antwort), LLM als Prüfer, Regressionstests (feste Testfragen nach jeder Änderung), Release mit Qualitäts-Gate (Freigabe nur nach bestandenen Tests), Monitoring, Werkzeuge über MCP (offener Standard, über den KI-Programme Werkzeuge aufrufen).
- Ergebnis: ein geprüfter, versionierter Assistent, der lokal und in der Cloud läuft, und ein Plan für den eigenen Pilot.

| | |
| --- | --- |
| **Für** | Ingenieur:innen und Entwickler:innen mit Python, vom Skript bis zur Softwarearchitektur |
| **Vorkenntnisse** | Python-Grundlagen (Funktionen, Module, Skript starten); kein KI-Vorwissen |
| **Werkzeuge** | Python 3.12, Ollama (lokale Modelle), OpenRouter (Cloud-Modelle), opencode (Coding-Agent), Chroma (Vektor-Datenbank für die Suche), MLflow (Protokoll der Versuche), FastAPI (Web-Service), MCP-SDK (eigene Werkzeug-Server) |
| **Szenario** | Kestrel Engineering, fiktiver Hersteller der zivilen Vermessungsdrohne KX-4; Assistent KestrelGPT und eine Missions-Toolchain |
| **Material** | 9 Module mit 26 Labs, ein durchgängiges Python-Projekt mit Startdateien und fertigen Ständen |

## Start

1. Umgebung prüfen: [Setup und Installation](00-setup-and-installation.md)
2. Ziel und Tagesablauf lesen: [Kursüberblick](m00-overview/overview.md)
3. Mit [Lab 1.1](m01-llm-basics/l01-first-call.md) beginnen, im Terminal im Projektordner ([`project/`](project/README.md)):

```bash
cd ~/project              # Projektordner; auf dem eigenen Rechner: Ordner project/ der Kursunterlagen
source .venv/bin/activate
cd playground
```

## Tag 1

| Modul | Kernthemen | Ergebnis |
| --- | --- | --- |
| 1 [LLMs unter der Haube](m01-llm-basics/l01-first-call.md) | erster API-Aufruf, Tokens, Embeddings, Transformer, Reasoning | `hello_llm.py` lokal und in der Cloud, Attention-Heatmap |
| 2 [Modelle, Daten und Sicherheit](m02-models-security/l01-model-landscape.md) | Modellvergleich, Prompt Injection, Datenklassen, EU AI Act | Messtabelle, abgesicherter Assistent, Router mit Tests |
| 3 [Agentic Coding mit opencode](m03-agentic-coding/l01-opencode-setup.md) | Rechte, `AGENTS.md`, Skill, Reviewer, TDD | Energierechnung testgetrieben gebaut |

## Tag 2

| Modul | Kernthemen | Ergebnis |
| --- | --- | --- |
| 3 [Agentic Coding: Skill, Spec, Team](m03-agentic-coding/l03-own-skill.md) | eigener Skill, Mini-Spec, Agenten-Team | Missions-Check, gebaut und geprüft von drei Agenten |
| 4 [RAG in Python](m04-rag/l01-indexing.md) | Indexierung, Retrieval mit Quellen; optional [dieselbe Pipeline mit LangChain](m04-rag/anhang-langchain.md) | KestrelGPT antwortet mit Quellen |
| 7 [Tools und MCP](m07-tools-mcp/l01-tool-calling.md) | Tool Calling, eigener MCP-Server | das eigene RAG als Werkzeug in opencode |
| 6 [Experiment-Tracking](m06-llmops/l01-tracking.md) | Golden Set, Kennzahlen in MLflow | zwei Modelle im Vergleich |
| 8 [Optimieren mit Fine-Tuning](m08-optimization/l01-fine-tuning.md) | Prompt vs. RAG vs. LoRA | Variantenvergleich mit Messwerten |
| 9 [Architektur und Roadmap](m09-roadmap/l01-target-architecture.md) | Zielarchitektur, Pilot und Rollen | Architektur-Karte, Pilot-Steckbrief |

- **Alle Prompts und Befehle für Tag 2 zum Kopieren:** [`project/starters/PROMPTS.md`](project/starters/PROMPTS.md).
- **Zum Nachlesen und Weiterüben:** [Gutes KI-Produkt](m04-rag/l03-design-principles.md), [Plausibilität und Regressionstests](m05-reliability/l01-check-layers.md) (Modul 5), [Release](m06-llmops/l02-release.md) und [Monitoring](m06-llmops/l03-monitoring.md).
- Jedes Lab ist eine Seite: Leitfragen, Theorie, Übung und Lösung zum Aufklappen.
- Die letzte Lab-Datei jedes Moduls endet mit dem Spickzettel des Moduls.
- Alle Labs mit Dauer: [Kursüberblick](m00-overview/overview.md#module-und-labs).

## Hilfe

- **Beim Missions-Check aufholen** (Lab 3.3–3.5): fertige Stände und der Weg dorthin in [`project/examples/m03-missions-check/`](project/examples/m03-missions-check/README.md).
- **Skills und Agenten für das Simulationstool:** Berechnung prüfen, Servicemitteilung bewerten, Dokument prüfen, Mission planen, mit Prompts und Ergebnissen in [`project/examples/m03-skills-agents/`](project/examples/m03-skills-agents/README.md).
- **Projektstand wiederherstellen:** im Ordner `playground/` den fertigen Stand des Vormoduls kopieren, ab Modul 5 danach den Suchindex neu bauen:

  ```bash
  cp -r ../examples/<vormodul>/. .
  python ingest.py
  ```

  Startdateien und Wiedereinstieg je Lab: [`project/README.md`](project/README.md).
- **Lösungen vergleichen:** Abschnitt `Lösung` am Ende jedes Labs, fertige Stände in [`project/examples/`](project/examples/).
- **Ohne Netz oder Schlüssel:** `LLM_MODE=replay python <skript>.py` (ab Lab 2.1; Lab 1.x: Replay-Server, siehe [Lab 1.1](m01-llm-basics/l01-first-call.md)).
- **Nachschlagen:** [Glossar und häufige Fragen](m00-overview/glossary.md)

---

<div align="center">

<sub>© Nextise GmbH · <a href="https://www.kodschul.com">kodschul.com</a> · Kompetenz aufbauen – von der sicheren KI-Anwendung bis zur modernen IT-Basis</sub>

</div>
