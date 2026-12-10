# Lab 9.1: Zielarchitektur auf der eigenen Infrastruktur

**Leitfragen:**

<details>
<summary>Welcher Schritt der eigenen Toolchain kostet heute am meisten Zeit?</summary>

Typisch sind Schritte, in denen Menschen Angaben aus Texten abtippen, Grenzwerte in Tabellen nachschlagen oder Doku durchsuchen. Genau dort setzen die Bausteine des Kurses an: Extraktion mit Prüfschichten (Modul 5), RAG (Modul 4), Werkzeuge über MCP (Modul 7).

</details>

<details>
<summary>Welcher Baustein aus den zwei Tagen fehlt im eigenen Haus noch?</summary>

Häufig vorhanden: Modellserver und Chatoberfläche. Häufig fehlend: Datenklassen-Router, Prüfschichten im Code, Golden Set, Release-Gate mit Rollback, Monitoring. Die Toolchain-Karte unten macht die Lücken je Schritt sichtbar.

</details>

- Die Zielarchitektur besteht aus den Bausteinen des Kursprojekts. Im eigenen Haus ändern sich vor allem Adresse, Modellname und gegebenenfalls Schlüssel des Modellservers (`LOCAL_BASE_URL`, `LOCAL_MODEL` in `.env`), nicht der Code.
- Die Hardware hängt an vier Größen: Parameterzahl, Quantisierung, Kontextlänge und Zahl gleichzeitiger Nutzer.

## Begriffe

| Begriff | Bedeutung |
| --- | --- |
| Referenzarchitektur | Bauplan, welche Bausteine ein System hat und wie sie verbunden sind; Vorlage für die eigene Umsetzung. |
| On-Premises (on-prem) | Betrieb auf eigener Hardware im eigenen Rechenzentrum statt bei einem Cloud-Anbieter. |
| Modellserver | Programm, das ein Modell lädt und über eine API anbietet; im Kurs Ollama (Lab 1.1). |
| vLLM | Modellserver für viele gleichzeitige Anfragen auf GPUs; verwaltet den Speicher je Anfrage in kleinen Blöcken (PagedAttention) und bietet dieselbe OpenAI-kompatible API wie Ollama. |
| Open WebUI | Selbst betriebene Chatoberfläche für Modelle aus Ollama oder anderen OpenAI-kompatiblen Servern, mit eingebauter Dokumentsuche. |
| GPU, VRAM | Grafikprozessor und sein Speicher (Lab 2.1); das Modell muss für schnelle Antworten komplett in den VRAM passen. |
| KV-Cache | Zwischenspeicher, in dem der Modellserver je Token des Kontexts Werte aus der Self-Attention (Lab 1.3) aufhebt; wächst mit Kontextlänge und Zahl gleichzeitiger Anfragen. |
| CI (Continuous Integration) | Automatischer Prüflauf bei jeder Änderung, z. B. in GitHub Actions oder GitLab CI; dort läuft das Release-Gate aus Lab 6.2. |

## Referenzarchitektur aus dem Kursprojekt

```mermaid
flowchart TB
    subgraph Zugang
        UI["Open WebUI (Chat)"]
        OC["opencode (Coding-Agent, Lab 3)"]
        TC["Missions-Toolchain (pipeline.py, agent_loop.py)"]
    end
    UI --> R
    OC --> R
    TC --> R
    R{"Router nach Datenklasse (Lab 2.3)"}
    R -- "vertraulich" --> L["Modellserver im Haus: Ollama, bei Last vLLM"]
    R -- "oeffentlich, intern" --> CL["Cloud-API (OpenRouter)"]
    R -- "geheim" --> X["abgelehnt"]
    TC --> MCP["MCP-Server je Datenquelle (Lab 7.2)"]
    OC --> MCP
    MCP --> RAG["RAG: Embedding + Vektor-DB (Lab 4)"]
    MCP --> P["Prüfschicht: Schema, Grenzen, Plausibilität, LLM-Prüfer (Modul 5)"]
    P --> OPS["MLOps: MLflow, Gate in der CI, Rollback, Monitoring (Modul 6)"]
```

| Baustein | im Kurs | im eigenen Haus (Stand 12/2026) |
| --- | --- | --- |
| Modellserver | Ollama auf CPU mit `granite4:micro`, `gemma3:1b` | Ollama für den Einstieg, vLLM bei vielen gleichzeitigen Nutzern; GPT-OSS, Granite 4, Gemma 3 in voller Größe |
| Oberfläche | opencode, Skripte | zusätzlich Open WebUI für den Chat im Team |
| Router | `router.py`: Datenklasse → Endpunkt | gleiche Regel als zentraler Dienst vor allen Modellen |
| RAG | `ingest.py`, `ask.py`, Chroma | Vektor-DB im Betrieb, z. B. Qdrant oder pgvector (Lab 4.1) |
| Werkzeuge | `kestrel_mcp.py` über stdio | ein MCP-Server je Datenquelle, im Netz über Streamable HTTP mit Anmeldung |
| Prüfschicht | `checks.py`, `judge.py` | unverändert; Grenzwerte aus der Fachabteilung |
| MLOps | MLflow, `release.py`, `rollback.py`, `report.py` | Gate als CI-Schritt, Monitoring mit Alarmschwellen |

<img src="https://raw.githubusercontent.com/open-webui/docs/627dd67fa3eaff6f6dcf6e3aa70344bfe7737113/static/images/demo.png" alt="Open-WebUI-Oberfläche im Dunkelmodus: Seitenleiste mit Chats, Mitte ein Eingabefeld mit Modellauswahl" width="720" />

_Quelle: Open WebUI Docs (https://docs.openwebui.com/), Repository open-webui/docs, abgerufen am 10.12.2026._

- Open WebUI (Version 0.14.0, 07.12.2026) steht unter einer eigenen Lizenz: BSD-3 (freizügige Open-Source-Lizenz) plus Pflicht, das Branding zu behalten, ab mehr als 50 Nutzern in 30 Tagen (seit v0.6.6, 04/2025). Installation per `pip` nur mit Python 3.11 oder 3.12.
- MCP-Server bindet Open WebUI direkt nur über Streamable HTTP an; Server mit stdio wie `kestrel_mcp.py` brauchen den Proxy `mcpo` (übersetzt sie in eine Web-API).

_Quellen: https://docs.openwebui.com/license; https://docs.openwebui.com/getting-started/quick-start/; https://docs.openwebui.com/features/extensibility/mcp; abgerufen am 10.12.2026._

## Modellserver und Hardware

| | Ollama | vLLM |
| --- | --- | --- |
| Lizenz, Version (12/2026) | MIT, 0.40.21 | Apache 2.0, 0.35.0 |
| Stärke | ein Befehl, läuft auf CPU, Mac und GPU | hoher Durchsatz bei vielen gleichzeitigen Anfragen; laut Paper 2–4× gegenüber früheren Servern |
| Parallelität | Standard: 1 Anfrage je Modell gleichzeitig (`OLLAMA_NUM_PARALLEL`), weitere warten | für viele parallele Anfragen gebaut |
| LoRA-Adapter | nicht mehr direkt (Lab 8.1) | mehrere Adapter je Basismodell (`--enable-lora`) |
| API | OpenAI-kompatibel, Port 11434 | OpenAI-kompatibel |

<img src="https://thumb.wikimedia.org/wikipedia/commons/thumb/2/28/Ollama-running-llama3-in-linux.png/960px-Ollama-running-llama3-in-linux.png" alt="Terminal unter Linux: ollama run llama3 mit einer Antwort in Listenform" width="560" />

_Quelle: Wikimedia Commons, „Ollama-running-llama3-in-linux" (https://commons.wikimedia.org/wiki/File:Ollama-running-llama3-in-linux.png), MGeog2022, CC BY 4.0, abgerufen am 10.12.2026._

Faustregel für den Speicher: **Parameter × Bytes je Parameter** (16 Bit: 2, 8 Bit: 1, 4 Bit: ca. 0,6) **+ ca. 20 %** **+ KV-Cache**.

| Modell | Download in Ollama (4 Bit bzw. Original) | Angabe des Herstellers bzw. Rechnung |
| --- | --- | --- |
| Granite 4 Micro (3B) | 2,1 GB | KV-Cache 0,31 GiB bei 4096 Tokens, 10 GiB bei 128 000 Tokens |
| Granite 4 H-Small (32 Mrd. Parameter, davon 9 Mrd. je Token aktiv) | 19 GB (`granite4:small-h`) | größtes Granite-4-Modell; Mischung aus Mamba- und Attention-Schichten mit Experten (Lab 2.1), Kontext bis 1 Mio. Tokens |
| Granite 4.1 8B (dichte Nachfolgegeneration von IBM, 29.04.2026; Granite 4.2 8B von 25.08.2026 hat dieselbe Download-Größe) | 5,3 GB | KV-Cache 1,25 GiB je Nutzer bei 8192 Tokens |
| Gemma 3 12B / 27B | 8,2 GB / 17 GB (16 Bit: 24 GB / 55 GB) | 27B in 4 Bit mit Aufschlag ca. 20 GB |
| GPT-OSS 20B | 14 GB | „only requires 16GB" (OpenAI) |
| GPT-OSS 120B | 65 GB | „run within 80GB of memory" (OpenAI), eine 80-GB-GPU |

Beispielrechnung (eigene Rechnung nach den Quellen unten): Granite 4.1 8B für 10 gleichzeitige Nutzer mit je 8192 Tokens Kontext braucht 5,3 GB Gewichte + ca. 20 % + 10 × 1,25 GiB KV-Cache ≈ 20 GB, also eine GPU mit 24 GB. GiB (Gibibyte, 1024³ Byte) ist rund 7 % größer als GB (10⁹ Byte); für diese Faustregel lassen sich beide gleich behandeln.

<img src="https://thumb.wikimedia.org/wikipedia/commons/thumb/4/45/Nvidia_DGX-B200-HGX.jpg/960px-Nvidia_DGX-B200-HGX.jpg" alt="Foto einer NVIDIA-HGX-B200-Platine mit acht großen GPU-Kühlkörpern" width="480" />

_Quelle: Wikimedia Commons, „Nvidia DGX-B200-HGX" (https://commons.wikimedia.org/wiki/File:Nvidia_DGX-B200-HGX.jpg), Pokiiri, CC BY-SA 4.0, abgerufen am 10.12.2026. Server-Platine mit acht Rechenzentrums-GPUs; das obere Ende der Skala._

_Quellen: Ollama FAQ (https://docs.ollama.com/faq); Ollama-Bibliothek (https://ollama.com/library/gpt-oss, https://ollama.com/library/granite4/tags, https://ollama.com/library/granite4.1, https://ollama.com/library/granite4.2/tags, https://ollama.com/library/gemma3); IBM Granite 4.1 (https://research.ibm.com/blog/granite-4-1-ai-foundation-models) und 4.2 (https://research.ibm.com/blog/introducing-granite-4-2); vLLM-Paper (https://arxiv.org/abs/2309.06180) und Repository (https://github.com/vllm-project/vllm); OpenAI, „Introducing gpt-oss" (https://openai.com/index/introducing-gpt-oss/); Hugging Face Accelerate Model Size Estimator (https://huggingface.co/docs/accelerate/usage_guides/model_size_estimator); NVIDIA, „Mastering LLM Techniques: Inference Optimization" (https://developer.nvidia.com/blog/mastering-llm-techniques-inference-optimization/); abgerufen am 10.12.2026._

## Übertragung auf vorhandene Bausteine

| Typischer Stand | bleibt | fehlt oft, Baustein aus dem Kurs |
| --- | --- | --- |
| lokale Modelle über Ollama | als Modellserver für vertrauliche Daten | Router nach Datenklasse (Lab 2.3), Golden Set je Modellwechsel (Lab 5.4) |
| Open WebUI als Chat | als Oberfläche für das Team | Regeln für Datenklassen, Quellenanzeige (Lab 4.3) |
| erstes RAG-System | Dokumente, Vektor-DB | Chunking an Überschriften, Metadatenfilter, „Steht nicht in der Doku" (Lab 4.1, 4.2) |
| erste MCP-Versuche | Server-Idee | Grenzen im Server, nur lesende Werkzeuge, Inspector-Tests (Lab 7.2) |
| Skripte und Simulationswerkzeuge | Rechenkern als fester Code | Unit-Tests mit Referenzwerten (Lab 3.2), Prüfschichten (Lab 5.2) |
| – | – | Release-Gate, Rollback, Monitoring (Modul 6) |

## Fazit

- Zielarchitektur = Kursprojekt mit anderem `LOCAL_BASE_URL` und `LOCAL_MODEL`; Router, Prüfschichten und Gate bleiben gleich.
- Ollama für den Einstieg, vLLM bei vielen gleichzeitigen Nutzern; Speicherbedarf aus Gewichten plus KV-Cache je Nutzer rechnen.
- Die Toolchain-Karte entscheidet je Schritt: fest, Agent oder Mensch, lokal oder Cloud, welche Prüfschicht.

## Toolchain-Karte zum Ausfüllen

Je Schritt eine Zeile; Spalten wie in den Labs entschieden: fest / Agent / Mensch (Lab 7.1), lokal / Cloud nach Datenklasse (Lab 2.3), Prüfschicht 1–5 (Lab 5.1).

### Kestrel-Missions-Toolchain

| Nr | Schritt | Eingabe → Ausgabe | fest / Agent / Mensch | lokal / Cloud | Datenklasse | Prüfschicht | Baustein |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Anfrage verstehen | Text → 7 Parameter | LLM-Schritt im festen Workflow | Cloud (Kurs), lokal mit angepasstem Modell (Lab 8.1) | intern | 1 Schema | `checks.py` |
| 2 | Grenzwerte prüfen | Parameter → Fehlerliste | fest | lokal | intern | 2 Grenzen | `check_limits` |
| 3 | Doku nachschlagen bei Sonderfall | Frage → Abschnitte mit Quelle | Agent | lokal | bis intern | 4 Semantik (Quellentreue) | `search_docs`, MCP |
| 4 | Flugzeit und Reichweite rechnen | Parameter → Minuten, km | fest | lokal | intern | 3 Plausibilität | `simulate_range` |
| 5 | Ergebnis prüfen | Text + Zahlen → Urteil | Code + LLM-Prüfer | lokal | intern | 3 und 4 | `checks.py`, `judge.py` |
| 6 | Bericht schreiben | Ergebnis → zwei Sätze | LLM-Schritt | Cloud oder lokal | intern | 4 | `pipeline.py` |
| 7 | Mission freigeben | Bericht → ja / nein | Mensch | – | – | 5 Freigabe | Freigabeprozess |

### Toolchain des eigenen Teams

Vorlage zum Ausfüllen für das eigene Team.

| Nr | Schritt | Eingabe → Ausgabe | fest / Agent / Mensch | lokal / Cloud | Datenklasse | Prüfschicht | Baustein |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | | | | | | | |
| 2 | | | | | | | |
| 3 | | | | | | | |
| 4 | | | | | | | |
| 5 | | | | | | | |
| 6 | | | | | | | |
| 7 | | | | | | | |

Regeln für das Ausfüllen:

- Eindeutig definierbar (Grenzwert, Formel, Einheit) → fest im Code.
- Eingaben sehr verschieden, Schritte nicht vorhersehbar → Agent, mit Werkzeug-Protokoll und `max_steps`.
- Sicherheitsrelevante Entscheidung → Mensch.
- Datenklasse „vertraulich" → nur lokales Modell; „geheim" → kein Modell.
- Jeder LLM-Schritt bekommt mindestens eine Prüfschicht im Code dahinter.
