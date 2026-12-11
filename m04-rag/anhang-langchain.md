# Anhang zu Lab 4.2: RAG-Pipeline mit LangChain

Lab 4.1 und 4.2 bauen die RAG-Pipeline (erst in der Doku suchen, dann mit Quellen antworten) bewusst ohne Framework: jeder Schritt steht sichtbar in `ingest.py` und `ask.py`. Dieser Anhang zeigt dieselbe Pipeline mit LangChain, dem verbreitetsten Python-Framework dafür. Index, Filter, Systemprompt und Router bleiben gleich; nur die Bausteine kommen aus der Bibliothek.

- LangChain ersetzt keinen Schritt der Pipeline, es verpackt die Schritte in fertige Bausteine mit einheitlicher Schnittstelle.
- Wer die Schritte aus Lab 4.1 und 4.2 kennt, liest jedes LangChain-RAG-Beispiel als dieselbe Kette: einbetten → suchen → Prompt füllen → Modell fragen.
- Beide Varianten liefern auf demselben Index dieselben Quellen; gemessen am 10.12.2026 mit `granite-embedding:278m` (live) und im Replay-Modus.

## Begriffe

| Begriff | Bedeutung |
| --- | --- |
| Framework | Bibliothek, die einen festen Aufbau vorgibt und fertige Bausteine liefert; eigener Code füllt nur die Lücken (wie ein Baukasten mit Steckverbindungen) |
| LangChain | Open-Source-Framework (MIT-Lizenz) für Anwendungen mit Sprachmodellen; erste Version 25.10.2022, Version 1.0 am 17.10.2025, im Kurs 1.9.3 (`langchain-core`), Stand 12/2026 ([PyPI](https://pypi.org/project/langchain/), [Doku](https://docs.langchain.com/)) |
| Integrationspaket | eigenes Paket je angebundenem Dienst: `langchain-openai` (alle OpenAI-kompatiblen Adressen wie Ollama und OpenRouter), `langchain-chroma` (Vektor-Datenbank Chroma aus Lab 4.1) |
| `Document` | LangChain-Objekt für einen Treffer: Text in `page_content`, Kopfdaten in `metadata` |
| Vector Store | LangChain-Hülle um eine Vektor-Datenbank; `similarity_search()` bettet die Frage ein und holt die ähnlichsten Chunks |
| `ChatPromptTemplate` | Prompt-Vorlage mit Platzhaltern wie `{sources}` und `{question}` |
| Kette (Chain) | Bausteine, mit `|` verbunden: die Ausgabe des einen ist die Eingabe des nächsten; `chain.invoke({...})` startet sie (LCEL = LangChain Expression Language) |

## Dieselbe Pipeline in zwei Varianten

| Schritt | eigener Code (`ask.py`, Lab 4.2) | LangChain (`ask_langchain.py`) |
| --- | --- | --- |
| Frage einbetten | `embed([question])` aus `kestrel.llm` | `OpenAIEmbeddings(model=…, base_url=…)` |
| ähnlichste Chunks holen | `collection.query(…, where=where)`, dann sortieren | `store.similarity_search(question, k=4, filter=where)` |
| Filter Datenklasse und Version | Chroma-`where`-Filter | derselbe `where`-Filter |
| Prompt mit nummerierten Quellen | f-String | `ChatPromptTemplate` mit Platzhaltern |
| Router (Lab 2.3) | `route(strictest)` | `route(strictest)`, unverändert |
| Modell fragen | `chat(messages, endpoint)` | `prompt \| ChatOpenAI(…)`, dann `invoke` |
| Datenschutz OpenRouter | `kestrel.llm` setzt `data_collection: deny` | `extra_body={"provider": {"data_collection": "deny"}}` am Modell |

Der Kern von `ask_langchain.py` (vollständig in `project/examples/m04-rag/ask_langchain.py`, 62 Zeilen):

```python
embeddings = OpenAIEmbeddings(model=env("EMBED_MODEL"), base_url=env("LOCAL_BASE_URL"),
                              api_key="ollama", check_embedding_ctx_length=False)   # Text direkt an Ollama
store = Chroma(collection_name="kestrel", persist_directory="chroma", embedding_function=embeddings)
prompt = ChatPromptTemplate.from_messages([("system", SYSTEM), ("user", "Quellen:\n{sources}\n\nFrage: {question}")])

hits = store.similarity_search(question, k=top_k, filter=where)   # Retriever-Schritt
chain = prompt | llm(endpoint)                                    # Prompt-Vorlage -> Modell
reply = chain.invoke({"sources": sources, "question": question})
```

`check_embedding_ctx_length=False` ist nötig: Ohne die Einstellung zerlegt `OpenAIEmbeddings` den Text vorab mit dem Tokenizer von OpenAI und schickt Token-Nummern statt Text; Ollama antwortet dann mit `Error code: 400 - invalid input type`.

## Wann Framework, wann eigener Code

| | eigener Code | LangChain |
| --- | --- | --- |
| Zeilen für diese Pipeline | `ask.py`: 51 Zeilen, nur `openai` und `chromadb` | `ask_langchain.py`: 62 Zeilen, plus 3 LangChain-Pakete und 9 weitere Abhängigkeiten |
| Nachvollziehen und Fehlersuche | jeder Schritt im eigenen Code sichtbar | Schritte stecken in den Bausteinen; Fehlermeldungen kommen aus der Bibliothek |
| Wechsel der Vektor-Datenbank | eigener Code je Datenbank | anderes Integrationspaket, gleiche Schnittstelle `similarity_search()` |
| fertige Bausteine | keine | Text-Splitter, Dokument-Lader (PDF, Word, Web), Reranking, Agenten, Anbindung an Beobachtungswerkzeuge |
| Versionen | stabil, wenige Abhängigkeiten | schnelle Releases (1.0 im Oktober 2025, 1.5 im November 2026); Versionen festschreiben |

Faustregel: Zum Verstehen und für kleine, geprüfte Pipelines reicht eigener Code. LangChain lohnt sich, wenn viele Datenquellen, Formate oder Datenbanken angebunden werden und die fertigen Bausteine Arbeit sparen. Die Prüfschichten, Tests und Messungen aus Modul 5 und 6 braucht jede Variante gleich.

## Typische Fehler

| Symptom | Ursache | Lösung |
| --- | --- | --- |
| `ModuleNotFoundError: No module named 'langchain_chroma'` | Pakete nicht installiert | im Projektordner `pip install -r requirements.txt` |
| `openai.APIConnectionError: Connection error.` mit `LLM_MODE=replay` | Replay-Server läuft nicht | zuerst `python -m kestrel.replay.server &` |
| andere oder unpassende Quellen als `ask.py` | Index in einem anderen Modus gebaut als die Frage (live vs. Replay) | Index im selben Modus neu bauen: `python ingest.py` bzw. `LLM_MODE=replay python ingest.py` |
| `openai.BadRequestError: Error code: 400 - invalid input type` beim Einbetten | `check_embedding_ctx_length=False` fehlt | Einstellung wie im Beispiel setzen |

## Übung: Dieselbe Frage mit LangChain

**Dauer:** ca. 10 Minuten (optional, nach Lab 4.2)

**Ändert die Kestrel-Projektbasis?** Nein — `ask_langchain.py` kommt als zusätzliche Datei dazu; `ask.py` bleibt die Grundlage der weiteren Labs.

### Vorbereitung

Im Terminal aus dem Vor-Lab weiterarbeiten (Ordner `playground/`, venv aktiv). In einem neuen Terminal zuerst:

```bash
cd ~/project              # Projektordner; auf dem eigenen Rechner: Ordner project/ der Kursunterlagen
source .venv/bin/activate
cd playground
```

Der Index `chroma/` aus Lab 4.1 muss im Arbeitsordner liegen. Beispiel holen:

```bash
cp ../examples/m04-rag/ask_langchain.py .
```

Ohne Key laufen alle Schritte im Replay-Modus. Dafür einmal den Index im Replay neu bauen und den Replay-Server im Hintergrund starten:

```bash
LLM_MODE=replay python ingest.py
python -m kestrel.replay.server &
```

### Aufgaben

#### Aufgabe 1: Startmasse-Frage mit beiden Varianten stellen

Stelle die Standardfrage mit beiden Skripten (ohne Key jeweils mit `LLM_MODE=replay` davor) und vergleiche die Quellenlisten:

```bash
python ask.py
python ask_langchain.py
```

Erwartete Ausgabe von `ask_langchain.py` (Beispiel; Antwort aufgezeichnet, Wortlaut und Werte variieren je Modell und Lauf):

```text
Die maximale Startmasse (MTOM) der KX-4 beträgt 6,5 kg. Sie liegt zwischen der Leermasse von 3,8 kg und 6,5 kg; daraus ergibt sich eine maximale Nutzlast von 2,7 kg [1].

Quellen (cloud, 1.4 s, LangChain):
[1] kx4-handbuch v2.0 – 3.1 Startmasse und Nutzlast
[2] kx4-handbuch v2.0 – 2 Technische Daten
[3] kx4-produktblatt v2.0 – Auf einen Blick
[4] kx4-produktblatt v2.0 – KX-4: Vermessungsdrohne für Gelände und Bauwerke
```

#### Aufgabe 2: Vertrauliche Frage stellen

Stelle die Frage aus Lab 4.2, Aufgabe 2, und lies in der Klammer unter der Antwort ab, welcher Endpunkt geantwortet hat:

```bash
python ask_langchain.py "Welche Drohnen wurden im Wartungsbericht September geprüft?"
```

Erwartete Ausgabe (live mit `granite4:micro` über Ollama, 10.12.2026; Wortlaut und Sekunden variieren):

```text
Die Drohnen, die im Wartungsbericht September 2026 geprüft wurden, sind:

1. KX4-0117
2. KX4-0123

[1]

Quellen (local, 20.19 s, LangChain):
[1] wartungsbericht-2026-09 v1.0 – Geprüfte Drohnen
[2] wartungsbericht-2026-09 v1.0 – Wartungsbericht September 2026
[3] wartungsbericht-2026-09 v1.0 – Kapazitätstest der Akkus
[4] wartungsbericht-2026-09 v1.0 – Freigabe
```

#### Aufgabe 3: Weniger Quellen holen

Ändere in `ask_langchain.py` in der Zeile `def answer(question: str, top_k: int = 4)` den Wert `4` in `2` und stelle die Standardfrage erneut:

```bash
python ask_langchain.py
```

Erwartete Ausgabe (Beispiel; Antwort aufgezeichnet):

```text
Die maximale Startmasse (MTOM) der KX-4 beträgt 6,5 kg. Sie liegt zwischen der Leermasse von 3,8 kg und 6,5 kg; daraus ergibt sich eine maximale Nutzlast von 2,7 kg [1].

Quellen (cloud, 1.36 s, LangChain):
[1] kx4-handbuch v2.0 – 3.1 Startmasse und Nutzlast
[2] kx4-handbuch v2.0 – 2 Technische Daten
```

### Checkpoint

- Beide Skripte nennen für die Startmasse-Frage dieselben vier Quellen in derselben Reihenfolge.
- Die vertrauliche Frage läuft über `local`.
- Mit `top_k: int = 2` erscheinen zwei Quellen.

## Lösung

<details>
<summary>Lösung Aufgabe 1</summary>

Beide Varianten liefern dieselben Quellen, weil sie denselben Index, dasselbe Embedding-Modell und denselben Filter `{"latest": True}` nutzen. Live (Ollama, 10.12.2026) holen beide ebenfalls dieselben vier Chunks: `kx4-handbuch v2.0 – 3.1 Startmasse und Nutzlast`, `kx4-grenzwerte v2.0 – Grenzwerte je Missionsparameter`, `kx4-produktblatt v2.0 – Auf einen Blick`, `kx4-handbuch v2.0 – 2 Technische Daten`. LangChain ändert also nicht, was gefunden wird, nur wie der Code aussieht.

</details>

<details>
<summary>Lösung Aufgabe 2</summary>

Die Treffer stammen aus dem Wartungsbericht mit Datenklasse `vertraulich`. `route("vertraulich")` ergibt `local`; `ask_langchain.py` baut deshalb das Chatmodell mit der Ollama-Adresse. Der Router aus Lab 2.3 funktioniert mit LangChain unverändert, weil die Entscheidung im eigenen Code vor dem Modellaufruf fällt.

</details>

<details>
<summary>Lösung Aufgabe 3</summary>

```python
def answer(question: str, top_k: int = 2) -> dict:
```

`k=top_k` geht an `similarity_search()`; das Modell bekommt nur noch die zwei ähnlichsten Chunks. Weniger Quellen sparen Tokens, erhöhen aber das Risiko, dass die passende Stelle fehlt (Lab 4.2, Typische RAG-Fehler). Danach den Wert wieder auf `4` setzen.

</details>
