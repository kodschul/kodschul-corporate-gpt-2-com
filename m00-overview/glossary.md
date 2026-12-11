# Glossar

[Begriffe](#begriffe) · [Häufige Fragen](#häufige-fragen)

## Begriffe

| Begriff | Bedeutung | Lab |
| --- | --- | --- |
| Agenten-Team | Hauptagent und mehrere Subagenten mit eigener Rolle und eigenen Rechten, z. B. Tester, Entwickler, Prüfer | [3.5](../m03-agentic-coding/l05-agent-team.md) |
| Aktive Parameter | Parameter, die für ein Token tatsächlich rechnen; bei MoE ein Bruchteil der gesamten | [2.1](../m02-models-security/l01-model-landscape.md) |
| Allowlist | Liste des Erlaubten; alles andere wird entfernt oder blockiert | [2.2](../m02-models-security/l02-prompt-injection.md) |
| Anbieter, Betreiber | Anbieter entwickelt ein KI-System und bringt es in Verkehr; Betreiber setzt es in eigener Verantwortung ein | [2.3](../m02-models-security/l03-data-routing.md) |
| API | Programmierschnittstelle: ein Programm schickt eine Anfrage an eine Adresse und bekommt Daten zurück (über HTTP, im Format JSON) | [1.1](../m01-llm-basics/l01-first-call.md) |
| Autonomiestufe | wie viel ein Agent ohne Freigabe tun darf: vorschlagen, nach Freigabe ausführen, selbstständig handeln | [4.3](../m04-rag/l03-design-principles.md) |
| Basismodell | Ausgangsmodell eines Fine-Tunings, hier Gemma 3 270M; nicht verwechseln mit dem lokalen Arbeitsmodell `granite4:micro` | [8.1](../m08-optimization/l01-fine-tuning.md) |
| BM25 | Standardverfahren der Stichwortsuche: bewertet, wie oft seltene Suchwörter in einem Text vorkommen | [4.2](../m04-rag/l02-retrieval.md) |
| Byte Pair Encoding (BPE) | Verfahren, das ein Vokabular aus häufigen Zeichenfolgen baut: oft benachbarte Paare werden schrittweise zu einem neuen Token verschmolzen | [1.2](../m01-llm-basics/l02-tokens-embeddings.md) |
| Chroma | Open-Source-Vektordatenbank für Python (Apache-2.0), speichert im Lab als Ordner `chroma/` | [4.1](../m04-rag/l01-indexing.md) |
| Chunk | Abschnitt der Doku, der als Ganzes eingebettet und als Quelle mitgeschickt wird; das Zerlegen heißt Chunking | [4.1](../m04-rag/l01-indexing.md) |
| CI (Continuous Integration) | Server, der bei jeder Änderung am Code automatisch die Tests startet (z. B. GitHub Actions, GitLab CI) | [5.4](../m05-reliability/l04-regression.md) |
| Cloud-Modell | Modell, das bei einem Anbieter läuft und per API genutzt wird; die Eingaben gehen dorthin. Sagt nichts über die Gewichte: Mistral Small 4 ist Open Weight und läuft im Kurs über OpenRouter in der Cloud | [2.1](../m02-models-security/l01-model-landscape.md) |
| Code Mode | Standard von opencode 2.x für MCP-Werkzeuge: Werkzeuge als `tools.<server>.<tool>(…)`, aufgerufen über erzeugten Code; `codemode: false` setzt jedes Werkzeug direkt auf die Werkzeugliste des Modells | [7.2](../m07-tools-mcp/l02-mcp-server.md) |
| Coding-Agent | Programm, das ein LLM mit Werkzeugen verbindet und Programmieraufgaben in mehreren Schritten selbst erledigt | [3.1](../m03-agentic-coding/l01-opencode-setup.md) |
| Custom Agent | selbst definierte Rolle mit eigenem Auftrag (Systemprompt) und eigenen Rechten, z. B. ein Prüfer, der nur liest | [3.2](../m03-agentic-coding/l02-skills-agents.md) |
| Datenabfluss (Exfiltration) | interne Daten gelangen unbemerkt nach außen, z. B. als Teil einer Internetadresse | [2.2](../m02-models-security/l02-prompt-injection.md) |
| Datenklasse | Einstufung eines Dokuments nach Schutzbedarf; im Kurs `oeffentlich`, `intern`, `vertraulich`, `geheim` | [2.3](../m02-models-security/l03-data-routing.md) |
| deterministisch | gleiche Eingabe, immer dieselbe Ausgabe (Code wie `simulate.py`); LLM-Antworten sind statistisch, deshalb wird eine Quote gemessen | [3.2](../m03-agentic-coding/l02-skills-agents.md) |
| DevOps | Arbeitsweise, in der Entwicklung (Dev) und Betrieb (Ops) Software gemeinsam und weitgehend automatisiert bauen, testen und ausliefern | [6.1](../m06-llmops/l01-tracking.md) |
| Digital Omnibus | Änderungsverordnung VO (EU) 2026/1744, die unter anderem Art. 4 neu fasst und Fristen verschiebt | [2.3](../m02-models-security/l03-data-routing.md) |
| direkte Injection | der Angriffstext kommt von der Person, die den Assistenten bedient („Ignoriere deine Regeln …") | [2.2](../m02-models-security/l02-prompt-injection.md) |
| Drift | Schleichende Veränderung der Eingaben oder des Modells, durch die ein unverändertes System schlechter wird | [6.3](../m06-llmops/l03-monitoring.md) |
| Embedding | Liste fester Länge aus Zahlen (Vektor), die die Bedeutung eines Textes beschreibt; berechnet von einem Embedding-Modell, bei `granite-embedding:278m` 768 Zahlen | [1.2](../m01-llm-basics/l02-tokens-embeddings.md) |
| End-to-End-Test (E2E) | Test des ganzen Systems von der Eingabe bis zur Antwort, mit echtem Modell und Index | [5.4](../m05-reliability/l04-regression.md) |
| Endpunkt | im Kurs ein Name für eine Kombination aus Adresse und Modell, z. B. `local` oder `cloud` | [1.1](../m01-llm-basics/l01-first-call.md) |
| EU AI Act (KI-VO) | EU-Verordnung über künstliche Intelligenz, VO (EU) 2024/1689 | [2.3](../m02-models-security/l03-data-routing.md) |
| Experiment-Tracking | jeden Lauf mit Einstellungen und Ergebnissen festhalten, in MLflow gesammelt je Experiment | [6.1](../m06-llmops/l01-tracking.md) |
| FastAPI | Python-Bibliothek für Web-Services; eine Funktion mit `@app.get("/health")` wird zur Route | [6.2](../m06-llmops/l02-release.md) |
| Feed-Forward-Netz (FFN) | zwei große Matrixmultiplikationen je Token mit einer Knickfunktion dazwischen; speichert gelernte Muster und Fakten | [1.3](../m01-llm-basics/l03-transformer.md) |
| Fester Workflow | Reihenfolge der Schritte steht im Code, das LLM erledigt nur einzelne Schritte; Gegenstück: ein Agent wählt die Schritte selbst | [5.1](../m05-reliability/l01-check-layers.md) |
| Few-Shot | Beispiele aus Anfrage und richtiger Antwort im Prompt mitgeben, ohne zu trainieren; hier per Embedding-Suche aus dem Datensatz geholt (Mini-RAG, Prinzip aus Lab 4.2) | [8.1](../m08-optimization/l01-fine-tuning.md) |
| Fine-Tuning | ein Modell mit eigenen Beispielen nachtrainieren (Modul 8); ändert Verhalten und Stil, liefert aber kein tagesaktuelles Wissen | [4.1](../m04-rag/l01-indexing.md) |
| Geschlossenes Modell | Modell, dessen Gewichte beim Hersteller bleiben; nutzbar nur über dessen API oder Produkte, z. B. GPT-5 mini (OpenAI), Claude Sonnet 5.5 (Anthropic) | [2.1](../m02-models-security/l01-model-landscape.md) |
| Golden Set | feste Liste von Eingaben mit erwartetem Ergebnis und Quelle, von Fachleuten festgelegt | [5.4](../m05-reliability/l04-regression.md) |
| GPU, VRAM | Grafikprozessor und sein Speicher; für schnelle Antworten muss das Modell in den VRAM passen | [2.1](../m02-models-security/l01-model-landscape.md) |
| Halluzination | flüssige, plausible, aber falsche Aussage eines Modells | [1.3](../m01-llm-basics/l03-transformer.md) |
| Harness | Programm um das Sprachmodell herum, das Werkzeuge, Rechte und Ablauf vorgibt, z. B. opencode | [3.5](../m03-agentic-coding/l05-agent-team.md) |
| Host | Das KI-Programm, das Server einbindet und das Modell fragt, z. B. opencode (Lab 3.1) oder Open WebUI | [7.2](../m07-tools-mcp/l02-mcp-server.md) |
| Hugging Face | Plattform, auf der Modelle und Tokenizer zum Herunterladen liegen (wie ein App-Store für Modelle) | [1.2](../m01-llm-basics/l02-tokens-embeddings.md) |
| hybride Suche | Embedding-Suche und klassische Stichwortsuche zusammen; findet auch exakte Kennungen wie `KX4-0123` | [4.2](../m04-rag/l02-retrieval.md) |
| Index | vorbereiteter Suchbestand: alle Abschnitte mit Vektor und Metadaten, fertig zum schnellen Suchen; wie das Stichwortverzeichnis eines Buchs | [4.1](../m04-rag/l01-indexing.md) |
| indirekte Injection | der Angriffstext steckt in Daten, die der Assistent verarbeitet: Dokument, E-Mail, Webseite, Tool-Ergebnis | [2.2](../m02-models-security/l02-prompt-injection.md) |
| JSON-Schema | Beschreibung, welche Felder ein JSON-Objekt hat und welche Typen erlaubt sind, selbst als JSON geschrieben (wie ein Formular mit Pflichtfeldern) | [5.2](../m05-reliability/l02-validation.md) |
| Kennzahl (Metrik) | Messwert zwischen 0 und 1, z. B. Anteil richtiger Antworten im Golden Set | [5.4](../m05-reliability/l04-regression.md) |
| Kontextfenster | höchste Zahl an Tokens, die ein Modell auf einmal sieht: Systemprompt, Verlauf, Dokumente und Antwort zusammen | [1.2](../m01-llm-basics/l02-tokens-embeddings.md) |
| Kosinus-Ähnlichkeit | Maß dafür, wie ähnlich zwei Vektoren in ihrer Richtung sind: 1 = gleiche Richtung, 0 = rechtwinklig (nichts gemeinsam) | [1.2](../m01-llm-basics/l02-tokens-embeddings.md) |
| KV-Cache | Kontextspeicher: Zwischenergebnisse der Self-Attention (Lab 1.3) für jedes Token im Kontext; wächst mit der Kontextlänge | [2.1](../m02-models-security/l01-model-landscape.md) |
| LangChain | Open-Source-Framework für Anwendungen mit Sprachmodellen: fertige Bausteine für Einbetten, Suchen, Prompt-Vorlagen und Modellaufrufe, mit `\|` zu einer Kette verbunden; im Kurs nur als Variante der RAG-Pipeline | [Anhang 4.2](../m04-rag/anhang-langchain.md) |
| Latenz | Zeit von der Anfrage bis zur fertigen Antwort | [2.1](../m02-models-security/l01-model-landscape.md) |
| Lizenz Apache 2.0 | freie Open-Source-Lizenz: Nutzung, Änderung und Weitergabe auch kommerziell, mit Lizenz- und Copyright-Hinweis | [2.1](../m02-models-security/l01-model-landscape.md) |
| LLM als Prüfer (LLM-as-a-Judge) | Ein Sprachmodell bekommt Eingabe und Ergebnis eines anderen Schritts und urteilt nach festen Kriterien, ob das Ergebnis stimmt (wie ein zweiter Prüfer im Vier-Augen-Prinzip) | [5.3](../m05-reliability/l03-llm-judge.md) |
| LLMOps | Teilgebiet von MLOps für Anwendungen mit Sprachmodellen (Prompt, Modellwahl, Index, Kosten je Token) | [6.1](../m06-llmops/l01-tracking.md) |
| LoRA (Low-Rank Adaptation) | Fine-Tuning mit eingefrorenen Originalgewichten und kleinen Zusatzmatrizen (Rang `r`) je Schicht; das Ergebnis ist ein Adapter (ca. 3 MB), nutzbar nur mit dem Basismodell; im Kurs mit der Bibliothek PEFT (Parameter-Efficient Fine-Tuning) | [8.1](../m08-optimization/l01-fine-tuning.md) |
| MCP Inspector | Offizielles Testprogramm für MCP-Server: listet Werkzeuge und ruft sie auf, als Weboberfläche oder per `--cli` im Terminal | [7.2](../m07-tools-mcp/l02-mcp-server.md) |
| MCP (Model Context Protocol) | offener Standard, über den KI-Programme Werkzeuge aus eigenständigen Servern nutzen; wie USB-C für Werkzeuge | [7.2](../m07-tools-mcp/l02-mcp-server.md) |
| Mensch in der Schleife | ein Mensch prüft oder gibt frei, bevor eine Entscheidung wirkt (englisch human in the loop) | [4.3](../m04-rag/l03-design-principles.md) |
| Metadatenfilter | Bedingung auf die Metadaten, die Chroma vor dem Ranking anwendet, z. B. nur `latest: True` | [4.2](../m04-rag/l02-retrieval.md) |
| Mini-Spec | eine Seite, die vor dem Bauen festlegt: Ziel, Eingaben, Regeln, Beispiele, was nicht dazugehört, wann es fertig ist | [3.3](../m03-agentic-coding/l03-own-skill.md) |
| minimale Rechte | ein System bekommt nur die Rechte, die seine Aufgabe braucht (Least Privilege) | [2.2](../m02-models-security/l02-prompt-injection.md) |
| Missions-Toolchain | Kette von Schritten, die aus einer Missionsanfrage in Alltagssprache einen Missionsbericht macht (Datei `pipeline.py`) | [5.1](../m05-reliability/l01-check-layers.md) |
| Mixture of Experts (MoE) | jede Schicht hat viele Teil-Netze (Experten); ein kleiner Verteiler (Router) wählt je Token nur wenige aus | [2.1](../m02-models-security/l01-model-landscape.md) |
| MLflow | Open-Source-Plattform für Experiment-Tracking und Modellverwaltung | [6.1](../m06-llmops/l01-tracking.md) |
| MLOps | DevOps für Systeme mit ML-Modellen: messen, freigeben, betreiben | [6.1](../m06-llmops/l01-tracking.md) |
| Modellserver | Programm, das ein Modell lädt und über eine API anbietet; im Kurs Ollama (Lab 1.1) | [9.1](../m09-roadmap/l01-target-architecture.md) |
| Monitoring | Laufende Messung eines Systems im Betrieb, wie die Instrumente im Cockpit eines Fahrzeugs | [6.3](../m06-llmops/l03-monitoring.md) |
| Ollama | Programm, das Open-Weight-Modelle auf dem eigenen Rechner unter `http://localhost:11434` per API anbietet | [1.1](../m01-llm-basics/l01-first-call.md) |
| On-Premises (on-prem) | Betrieb auf eigener Hardware im eigenen Rechenzentrum statt bei einem Cloud-Anbieter | [9.1](../m09-roadmap/l01-target-architecture.md) |
| Open WebUI | selbst betriebene Chatoberfläche für Ollama und andere OpenAI-kompatible Server, mit Dokumentsuche | [4.1](../m04-rag/l01-indexing.md) |
| Open-Weight-Modell | Modell, dessen Parameter zum Herunterladen freigegeben sind; kann auf eigener Hardware oder bei einem Anbieter in der Cloud laufen. Gegenteil: geschlossenes Modell, dessen Parameter beim Hersteller bleiben (z. B. GPT-5 mini) | [1.1](../m01-llm-basics/l01-first-call.md) |
| OpenAI-kompatible API | Aufbau der Anfrage wie bei OpenAI (`/v1/chat/completions`, Felder `model`, `messages`); von Ollama, vLLM und OpenRouter übernommen | [1.1](../m01-llm-basics/l01-first-call.md) |
| opencode | Open-Source-Coding-Agent für das Terminal (MIT); arbeitet mit vielen Anbietern, auch mit Ollama | [3.1](../m03-agentic-coding/l01-opencode-setup.md) |
| OpenRouter | Cloud-Dienst mit einem Konto und einem Schlüssel für viele Modellanbieter, gleiche API | [1.1](../m01-llm-basics/l01-first-call.md) |
| OWASP | gemeinnützige Stiftung für Anwendungssicherheit; veröffentlicht Top-10-Listen der häufigsten Risiken | [2.2](../m02-models-security/l02-prompt-injection.md) |
| p95 | 95. Perzentil: 95 % der Anfragen sind schneller als dieser Wert; zeigt die langsamen Ausreißer besser als der Durchschnitt | [6.3](../m06-llmops/l03-monitoring.md) |
| Parameter | die gelernten Zahlen (Gewichte) im Modell; „3B" heißt 3 Milliarden Parameter | [1.1](../m01-llm-basics/l01-first-call.md) |
| Plausibilität | passt ein Wert zu anderen Werten und bekannten Zusammenhängen, z. B. Wind unter 75 % der Reisegeschwindigkeit | [5.1](../m05-reliability/l01-check-layers.md) |
| Plausibilitätsregel | prüft, ob Werte zusammenpassen, auch wenn jeder einzelne erlaubt ist | [3.5](../m03-agentic-coding/l05-agent-team.md) |
| Prompt | gesamter Text, den das Modell als Eingabe bekommt | [1.1](../m01-llm-basics/l01-first-call.md) |
| Prompt Injection | Angriff, bei dem Text in einer Eingabe das Modell zu anderen als den vorgesehenen Handlungen bringt | [2.2](../m02-models-security/l02-prompt-injection.md) |
| Prüfschicht | Eine Kontrolle zwischen zwei Schritten, die fehlerhafte Daten aufhält; mehrere Schichten hintereinander fangen mehr als eine allein | [5.1](../m05-reliability/l01-check-layers.md) |
| Pydantic | Python-Bibliothek, die Daten gegen eine Klassenbeschreibung mit Feldern und Grenzen prüft | [5.2](../m05-reliability/l02-validation.md) |
| pytest | Python-Testwerkzeug: führt in Dateien `test_*.py` jede Funktion `test_…` aus und meldet `passed` oder `failed` | [2.3](../m02-models-security/l03-data-routing.md) |
| PyTorch, `transformers` | Python-Bibliotheken: PyTorch (`torch`) rechnet mit großen Zahlenfeldern, `transformers` lädt Modelle von Hugging Face | [1.3](../m01-llm-basics/l03-transformer.md) |
| Quantisierung | Parameter mit weniger Bits speichern, z. B. 4 statt 16 Bit (Formate FP16 → Q4_K_M): viermal kleiner, etwas ungenauer | [2.1](../m02-models-security/l01-model-landscape.md) |
| Quellentreue | Jede Aussage einer Antwort steht in der Quelle; Gegenteil: eine erfundene Zusatzbehauptung | [5.3](../m05-reliability/l03-llm-judge.md) |
| RACI | Verantwortungsmatrix: je Aufgabe, wer durchführt (Responsible), wer verantwortet (Accountable), wer gefragt wird (Consulted), wer informiert wird (Informed) | [9.2](../m09-roadmap/l02-pilot.md) |
| RAG | Retrieval-Augmented Generation: erst passende Textstellen suchen, dann mit ihnen als Quelle antworten | [4.1](../m04-rag/l01-indexing.md) |
| Reasoning-Modell | erzeugt vor der Antwort Zwischenschritte (Denk-Tokens), abgerechnet als Ausgabe-Tokens | [1.3](../m01-llm-basics/l03-transformer.md) |
| Regressionstest | Test, der nach jeder Änderung erneut läuft und Rückschritte meldet; die Sammlung heißt Regressions-Suite | [5.4](../m05-reliability/l04-regression.md) |
| Release-Gate (Qualitäts-Gate) | automatische Prüfung, die bestehen muss, bevor eine Version live geht; hier: Golden Set über den Schwellen | [6.2](../m06-llmops/l02-release.md) |
| Reranking | zweiter Durchgang: ein genaueres Modell liest Frage und Chunk zusammen und sortiert die Kandidaten neu | [4.2](../m04-rag/l02-retrieval.md) |
| Retrieval | Abruf: die zur Frage passenden Chunks aus dem Index holen | [4.2](../m04-rag/l02-retrieval.md) |
| Rollback | Rückkehr zur vorigen freigegebenen Version | [6.2](../m06-llmops/l02-release.md) |
| Router | Funktion, die zu einer Eingabe das Ziel wählt, hier `route(data_class)` → `"cloud"` oder `"local"` | [2.3](../m02-models-security/l03-data-routing.md) |
| Sampling | Ziehen des nächsten Tokens gemäß den Wahrscheinlichkeiten, wie Würfeln mit gezinkten Würfeln | [1.3](../m01-llm-basics/l03-transformer.md) |
| Schadensradius | was im schlimmsten Fall betroffen ist, wenn ein Schritt schiefgeht (Dateien, Systeme, Daten, Menschen) | [4.3](../m04-rag/l03-design-principles.md) |
| Self-Attention | Rechenschritt, in dem jedes Token die vorherigen Tokens gewichtet und deren Information übernimmt | [1.3](../m01-llm-basics/l03-transformer.md) |
| Server (MCP-Server) | Eigenes Programm, das Werkzeuge anbietet und ausführt; hier `kestrel_mcp.py` | [7.2](../m07-tools-mcp/l02-mcp-server.md) |
| Skill | wiederverwendbare Anleitung als Datei `SKILL.md`, die der Agent nur lädt, wenn sie zur Aufgabe passt; wie ein Merkblatt im Ordner, das man erst bei Bedarf aufschlägt | [3.2](../m03-agentic-coding/l02-skills-agents.md) |
| Sprachmodell (LLM) | Large Language Model: Programm, das Text fortsetzt; im Kern eine Rechenvorschrift mit Milliarden gelernter Zahlen | [1.1](../m01-llm-basics/l01-first-call.md) |
| stdio | Transportweg, bei dem der Host den MCP-Server als Kindprozess startet und über Ein- und Ausgabe spricht; kein Netzwerk | [7.2](../m07-tools-mcp/l02-mcp-server.md) |
| Streamable HTTP | Transportweg, bei dem der MCP-Server dauerhaft unter einer URL läuft, z. B. `http://localhost:8000/mcp` | [7.2](../m07-tools-mcp/l02-mcp-server.md) |
| Strukturierte Ausgabe | Modell liefert nur JSON in vorgegebener Form; die API erzwingt das beim Erzeugen | [5.2](../m05-reliability/l02-validation.md) |
| Subagent | Agent, den der Hauptagent für eine Teilaufgabe startet; er arbeitet in einer eigenen Sitzung mit frischem Kontext und liefert nur sein Ergebnis zurück | [3.2](../m03-agentic-coding/l02-skills-agents.md) |
| Systemprompt | fester Teil des Prompts mit Rolle und Regeln („Du bist KestrelGPT …"); steht vor der Frage | [1.1](../m01-llm-basics/l01-first-call.md) |
| TDD | Test-Driven Development: erst den Test schreiben, dann den Code, der ihn erfüllt; Zyklus rot (Test scheitert), grün (Test besteht), refaktorieren (aufräumen) | [3.2](../m03-agentic-coding/l02-skills-agents.md) |
| Temperatur | Zahl von 0 bis etwa 2: 0 = möglichst gleiche Antworten, 1 = mehr Abwechslung (Mechanismus in Lab 1.3) | [1.1](../m01-llm-basics/l01-first-call.md) |
| Token | Textstück, mit dem ein Modell rechnet, meist ein Wortteil; „Startmasse" zerfällt bei GPT-OSS in drei Tokens `Start · mas · se` (Lab 1.2) | [1.1](../m01-llm-basics/l01-first-call.md) |
| Tokenizer | Programmteil, der Text in Tokens zerlegt und jedem Token eine Nummer (Token-ID) gibt; gehört fest zu einem Modell | [1.2](../m01-llm-basics/l02-tokens-embeddings.md) |
| Tool Calling (auch Function Calling) | Modell liefert statt Text einen Werkzeugaufruf (Name und Argumente als JSON); der eigene Code führt ihn aus. Werkzeug (Tool) = Funktion, die ein Programm dem Modell anbietet | [7.1](../m07-tools-mcp/l01-tool-calling.md) |
| Tool Poisoning | versteckte Anweisungen in den Werkzeugbeschreibungen eines fremden MCP-Servers (Form der Prompt Injection) | [7.2](../m07-tools-mcp/l02-mcp-server.md) |
| Top-k | die k Treffer mit der höchsten Ähnlichkeit; im Kurs k = 4 | [4.2](../m04-rag/l02-retrieval.md) |
| Top-p | zieht nur aus den wahrscheinlichsten Tokens, die zusammen p (z. B. 90 %) ausmachen | [1.3](../m01-llm-basics/l03-transformer.md) |
| Transformer | Bauplan fast aller heutigen Sprachmodelle (2017): ein Stapel gleich gebauter Schichten | [1.3](../m01-llm-basics/l03-transformer.md) |
| TUI | Terminal User Interface: Bedienoberfläche im Terminal mit Eingabezeile und Statuszeile, ohne Fenster | [3.1](../m03-agentic-coding/l01-opencode-setup.md) |
| Überanpassung (Overfitting) | Das Modell lernt die Trainingsbeispiele auswendig statt das Muster; erkennbar an Fehlern bei neuen Fällen | [8.1](../m08-optimization/l01-fine-tuning.md) |
| Unit-Test | Test einer einzelnen Funktion mit festen Eingaben und genau einem erwarteten Ergebnis | [3.2](../m03-agentic-coding/l02-skills-agents.md) |
| uvicorn | Webserver, der eine FastAPI-Anwendung startet und auf einem Port lauscht | [6.2](../m06-llmops/l02-release.md) |
| Vektordatenbank | Datenbank, die Vektoren mit Text und Metadaten speichert und zu einem Suchvektor schnell die ähnlichsten findet | [4.1](../m04-rag/l01-indexing.md) |
| Verlust (Loss) | Zahl, die misst, wie weit die Ausgabe des Modells von der erwarteten Antwort entfernt ist; Training senkt sie Schritt für Schritt | [8.1](../m08-optimization/l01-fine-tuning.md) |
| vLLM | Open-Source-Server für Sprachmodelle auf Servern mit Grafikkarten (GPU), gleiche API unter Port 8000 | [1.1](../m01-llm-basics/l01-first-call.md) |

## Häufige Fragen

| Frage | Antwort | Mehr in |
| --- | --- | --- |
| Läuft alles auch ohne Internet? | Lokale Modelle über Ollama ja. Für Cloud-Schritte gibt es `LLM_MODE=replay` mit aufgezeichneten Antworten (ab Lab 2.1). | [Setup](../00-setup-and-installation.md) |
| Warum sind die Cloud-Antworten anders als im Handout? | Die Cloud-Ausgaben in den Handouts sind aufgezeichnete Beispiele (gekennzeichnet), keine Live-Messung. Dazu wählen Sprachmodelle das nächste Token mit Zufall; Wortlaut variiert je Lauf und Modell. Zahlen aus Code (Simulation, Grenzwerte, Chunks) bleiben gleich. | [Lab 1.3](../m01-llm-basics/l03-transformer.md) |
| Dürfen echte Firmendaten in die Übungen? | Nein. Der Kurs nutzt nur die erfundenen Kestrel-Daten. Welche Klasse wohin darf, regelt der Router. | [Lab 2.3](../m02-models-security/l03-data-routing.md) |
| Wie wechselt ein Skript von der Cloud zum eigenen Ollama-Server? | `endpoint` in `config.yaml` auf `local` setzen bzw. `LOCAL_BASE_URL` und `LOCAL_MODEL` in `.env` ändern; der Code bleibt gleich. | [Lab 1.1](../m01-llm-basics/l01-first-call.md) |
| Ein Lab hängt fest – wie geht es weiter? | Die fehlende Datei aus `project/examples/<modul>/` kopieren (Tabelle in `project/README.md`) oder den ganzen Stand des Vormoduls. | [Projekt](../project/README.md) |
| Wird eine GPU gebraucht? | Nein. Die Kursmodelle laufen auf CPU; große Modelle (GPT-OSS 120B, Gemma 3 27B) laufen in der Cloud. Hardware für den eigenen Betrieb: Lab 9.1. | [Lab 9.1](../m09-roadmap/l01-target-architecture.md) |
| Wann RAG, wann Fine-Tuning? | Wissen, das sich ändert und eine Quelle braucht: RAG. Format, Kürzel, feste Ausgabeform: Fine-Tuning. Zuerst immer Prompt und RAG messen. | [Lab 8.1](../m08-optimization/l01-fine-tuning.md) |
| Was prüft Code, was die KI? | Was sich eindeutig als Regel schreiben lässt (Schema, Grenzen, Physik), prüft Code. Widersprüche und Quellentreue prüft ein LLM-Prüfer. | [Lab 5.1](../m05-reliability/l01-check-layers.md) |
| Darf der Coding-Agent ohne Rückfrage Dateien ändern? | Nur, wenn die Rechte es erlauben. opencode 2.x erlaubt standardmäßig alles; der Kurs setzt `edit` und `shell` auf `ask`. | [Lab 3.1](../m03-agentic-coding/l01-opencode-setup.md) |
| Woran fällt auf, dass ein Assistent schlechter geworden ist? | Am Golden Set vor jedem Release (Lab 5.4, 6.2) und an Kennzahlen im Betrieb wie der Ablehnungsquote (Lab 6.3). | [Lab 6.3](../m06-llmops/l03-monitoring.md) |
