# Lab 4.1: RAG-Prinzip und Indexierung

**Leitfragen:**

<details>
<summary>Wie wird heute eine Angabe in einem 200-seitigen Handbuch gefunden?</summary>

Über Inhaltsverzeichnis, Stichwortsuche oder Erfahrung: erst die richtige Stelle finden, dann dort lesen. RAG macht dasselbe automatisch, bevor das Sprachmodell antwortet.

</details>

<details>
<summary>Warum nicht einfach das ganze Handbuch in jede Frage kopieren?</summary>

Das Kontextfenster (Lab 1.2) ist begrenzt, jedes Token kostet bei jeder Frage, und in sehr langen Eingaben übersehen Modelle Stellen in der Mitte. Besser sind wenige passende Abschnitte.

</details>

<details>
<summary>Was geht verloren, wenn man eine Tabelle mitten in einer Zeile trennt?</summary>

Der Zusammenhang: Ein Teil enthält die Spaltenköpfe, der andere die Werte ohne Bedeutung. Deshalb zerlegt die Pipeline an Überschriften und lässt Tabellen ganz.

</details>

- Ein Sprachmodell kennt die interne Doku nicht. RAG sucht zuerst die passenden Abschnitte und gibt sie dem Modell als Quellen mit.
- Indexieren heißt: laden → zerlegen → einbetten → speichern. Das passiert einmal vorab, nicht bei jeder Frage.
- Wo die Pipeline schneidet und welche Metadaten jeder Abschnitt trägt, entscheidet später über die Qualität der Antwort.

## Begriffe

| Begriff | Bedeutung |
| --- | --- |
| RAG | Retrieval-Augmented Generation: Antwort erzeugen (Generation), ergänzt (augmented) um vorher gesuchte Textstellen (Retrieval = Abruf); wie eine Prüfung mit erlaubtem Nachschlagewerk |
| Index | vorbereiteter Suchbestand: alle Abschnitte mit Vektor und Metadaten, fertig zum schnellen Suchen; wie das Stichwortverzeichnis eines Buchs |
| Chunk | ein Abschnitt der Doku, so groß, dass er als Ganzes eingebettet und als Quelle mitgeschickt wird |
| Chunking | das Zerlegen der Dokumente in Chunks |
| Überlappung | gemeinsamer Text am Ende eines Chunks und Anfang des nächsten, damit an der Schnittstelle nichts verloren geht |
| Metadaten | Angaben über einen Chunk statt seines Inhalts: Quelle, Version, Datenklasse, Abschnitt |
| Embedding-Modell | Modell, das einen Text in einen Vektor (Liste von Zahlen) übersetzt; ähnliche Bedeutung ergibt nahe Vektoren (Lab 1.2) |
| Vektordatenbank | Datenbank, die Vektoren mit Text und Metadaten speichert und zu einem Suchvektor schnell die ähnlichsten findet |
| Chroma | Open-Source-Vektordatenbank für Python (Apache-2.0), speichert im Lab als Ordner `chroma/` |
| Sammlung (collection) | benannter Bereich in Chroma, vergleichbar mit einer Tabelle; im Kurs `kestrel` |
| Fine-Tuning | ein Modell mit eigenen Beispielen nachtrainieren (Modul 8); ändert Verhalten und Stil, liefert aber kein tagesaktuelles Wissen |

## RAG-Pipeline für die Kestrel-Doku

Ohne Doku antwortet ein Modell aus seinem Training. Gemessen am 10.12.2026 mit `hello_llm.py` aus Lab 1.1 und dem lokalen Modell `granite4:micro`: „Die maximale Startmasse der KX-4 Vermessungsdrohne beträgt 5 kg." Laut Handbuch 2.0 sind es 6,5 kg. Das Modell hat die KX-4 nie gesehen und erfindet einen plausiblen Wert (Halluzination, Lab 1.3).

Drei Wege, dem Modell das Wissen zu geben:

| Weg | Was passiert | Grenze |
| --- | --- | --- |
| ganze Doku in jede Frage | alle Dokumente stehen im Prompt | Kontextfenster begrenzt; lokal entscheidet die eingestellte Größe (`OLLAMA_CONTEXT_LENGTH` bzw. `num_ctx`, Lab 1.2), wie viel ankommt; die kleine Kestrel-Doku hat schon ca. 3 800 Tokens (Schätzung 1 Token ≈ 4 Zeichen), ein Handbuch mit 200 Seiten ein Vielfaches; Kosten bei jeder Frage; Stellen in der Mitte langer Eingaben werden schlechter genutzt (Liu et al., „Lost in the Middle", arXiv:2307.03172, 06.07.2023) |
| Fine-Tuning | Modell lernt aus Beispielen | teuer, bei jeder Doku-Änderung neu, keine Quellenangabe |
| RAG | passende Abschnitte suchen, nur diese mitschicken | Antwort nur so gut wie die Suche |

Die Idee stammt aus Lewis et al., „Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks" (arXiv:2005.11401, 22.05.2020; arXiv ist ein öffentlicher Server für Fachartikel; angenommen auf der KI-Fachkonferenz NeurIPS 2020). Eine RAG-Pipeline hat zwei Phasen; dieses Lab baut die erste, Lab 4.2 die zweite:

```mermaid
flowchart LR
  subgraph Indexieren["Indexieren (einmal, ingest.py)"]
    A[laden: docs/*.md] --> B[zerlegen: Chunks]
    B --> C[einbetten: Vektoren]
    C --> D[speichern: Chroma]
  end
  subgraph Fragen["Fragen (je Frage, ask.py)"]
    E[Frage einbetten] --> F[ähnlichste Chunks holen]
    F --> G[Prompt mit Quellen]
    G --> H[Antwort mit Quellenangabe]
  end
  D --> F
```

<img src="https://thumb.wikimedia.org/wikipedia/commons/thumb/1/14/RAG_diagram.svg/960px-RAG_diagram.svg.png" alt="RAG-Schema: Dokumente werden eingebettet und in einer Vektordatenbank gespeichert; die Nutzerfrage wird eingebettet, verglichen, die passenden Chunks ergänzen die Frage an das LLM" width="640" />

_Quelle: Turtlecrown, Wikimedia Commons (https://commons.wikimedia.org/wiki/File:RAG_diagram.svg), CC BY-SA 4.0, abgerufen am 10.12.2026._

## Chunking und Metadaten

Die Chunk-Größe folgt aus dem Embedding-Modell: `granite-embedding:278m` liest höchstens 512 Tokens je Text, der Rest würde abgeschnitten. Die Pipeline nimmt deshalb höchstens 400 Tokens je Chunk; gezählt wird grob mit 1 Token ≈ 4 Zeichen.

| Zerlegung | Vorgehen | Folge in der Kestrel-Doku |
| --- | --- | --- |
| feste Zeichenzahl | alle n Zeichen schneiden | trennt Sätze und Tabellenzeilen |
| Absätze | an Leerzeilen trennen (Starter) | 70 Chunks; Absätze stehen ohne ihre Überschrift da |
| Überschriften | vor jeder `##`- und `###`-Zeile trennen, zu lange Abschnitte zusätzlich an Leerzeilen | 59 Chunks; jeder Chunk beginnt mit seiner Überschrift, Tabellen bleiben ganz (sie haben keine Leerzeilen) |

Die Werte sind Startwerte zum Messen: Eine Studie von Chroma (Smith & Troynikov, 03.07.2024, https://www.trychroma.com/research/evaluating-chunking) fand mit ca. 200 Tokens und wenig oder keiner Überlappung gute Werte und rät, Standardwerte nicht blind zu übernehmen, sondern zu messen. Die Kestrel-Pipeline nutzt keine Überlappung, weil Überschriften die Grenzen sauber setzen.

Zusätzlich stellt `ingest.py` jedem Chunk Titel und Version voran („KX-4 Betriebshandbuch (Version 2.0)"). Anthropic hat gemessen, dass solcher Kontext vor jedem Chunk die Fehlschläge der Suche um 35 % senkt (Herstellermessung, „Contextual Retrieval", 19.09.2024, https://www.anthropic.com/news/contextual-retrieval).

Metadaten je Chunk (aus den Kopfdaten der Markdown-Dateien in `docs/`):

| Feld | Beispiel | Wozu |
| --- | --- | --- |
| `doc_id` | `kx4-handbuch` | Quelle in der Antwort |
| `title` | `KX-4 Betriebshandbuch` | lesbare Quellenangabe |
| `version` | `2.0` | Versionen unterscheiden |
| `data_class` | `intern` | Router aus Lab 2.3: welche Klasse darf an welches Modell |
| `section` | `3.1 Startmasse und Nutzlast` | Abschnitt in der Quellenangabe |
| `latest` | `True` | nur die neueste Version suchen (Lab 4.2) |

Dokumente der Klasse `geheim` (hier `kx5-konzeptstudie`) kommen laut `DATA_POLICY.md` in keinen Index: Was im Index steht, kann in einer Antwort landen.

## Embedding-Modell und Vektordatenbank

Die Vektoren rechnet `embed()` aus `kestrel.llm` (dieselbe Rechnung wie `embeddings.py` in Lab 1.2) mit `granite-embedding:278m` über das lokale Ollama, 768 Zahlen je Chunk. Lokal, weil auch vertrauliche Wartungsberichte im Index liegen und ein Embedding den ganzen Text an das Modell schickt (Lab 2.3: Embeddings sind ein Ort, an dem Daten landen).

| Vektordatenbank | Betrieb | Lizenz, Stand |
| --- | --- | --- |
| Chroma (im Lab) | Python-Paket, speichert in einem Ordner, kein Server nötig | Apache-2.0, `chromadb` 1.5.9 (05.05.2026) |
| Qdrant | eigener Server, für große Bestände | Apache-2.0, `qdrant-client` 1.20.0 (22.10.2026, [GitHub](https://github.com/qdrant/qdrant)) |
| pgvector | Erweiterung für die verbreitete Datenbank PostgreSQL: Vektoren neben vorhandenen Tabellen | PostgreSQL License, Version 1.0.0 seit 08.12.2026 ([GitHub](https://github.com/pgvector/pgvector)) |

_Versionen abgerufen am 10.12.2026._

Die vier Zeilen Chroma in `ingest.py`: `chromadb.PersistentClient(path="chroma")` öffnet die Datenbank im Ordner `chroma/` (https://docs.trychroma.com/docs/run-chroma/clients). `create_collection("kestrel", metadata={"hnsw:space": "cosine"})` legt die Sammlung an; HNSW ist das Suchverfahren für schnelle Nachbarsuche, `cosine` misst Ähnlichkeit als Kosinus wie in Lab 1.2. `collection.add(ids=…, documents=…, metadatas=…, embeddings=…)` speichert je Chunk Kennung, Text, Metadaten und Vektor. Die Sammlung wird bei jedem Lauf gelöscht und neu gebaut, damit keine alten Chunks übrig bleiben.

<img src="../assets/images/m04/ingest-ausgabe.png" alt="Terminal: python ingest.py überspringt kx5-konzeptstudie, speichert 10 Dokumente als 59 Chunks und zeigt drei Beispiel-Chunks mit Dokument, Version und Datenklasse" width="640" />

_Quelle: eigene Aufnahme, Kestrel-Projekt, 10.12.2026._

Fertige Produkte stellen dieselben Stellschrauben als Formular bereit, z. B. Open WebUI (Open-Source-Chatoberfläche für Ollama und andere Modelle) mit Chunk-Größe, Überlappung und Zerlegung an Markdown-Überschriften:

<img src="https://raw.githubusercontent.com/open-webui/docs/627dd67fa3eaff6f6dcf6e3aa70344bfe7737113/static/images/admin/admin-documents.png" alt="Open WebUI, Einstellungen Documents: Text Splitter, Markdown Header Text Splitter eingeschaltet, Chunk Size 1024, Chunk Overlap 100, Embedding-Modell" width="640" />

_Quelle: Open-WebUI-Dokumentation (https://docs.openwebui.com/features/chat-conversations/rag/), abgerufen am 10.12.2026._

## Typische Fehler

| Symptom | Ursache | Lösung |
| --- | --- | --- |
| `ingest.py` bricht bei `embed` mit einem Verbindungsfehler ab | Ollama läuft nicht | `ollama serve` bzw. Dienst starten, `ollama list` prüfen |
| Fehlermeldung „model not found" oder auffällig schlechte Treffer | Embedding-Modell fehlt oder falscher Tag (Teil des Modellnamens nach dem Doppelpunkt, z. B. `:278m`); `granite-embedding:latest` ist ein anderes, englisches 30M-Modell | `ollama pull granite-embedding:278m`, Tag immer mitschreiben |
| weiter 70 Chunks nach Aufgabe 2 | regulärer Ausdruck (Suchmuster, Lab 2.2) nicht eingesetzt oder Datei nicht gespeichert | Zeile `sections = …` prüfen, erneut `python ingest.py` |
| `ModuleNotFoundError: chromadb` | venv nicht aktiv | im Projektordner `source .venv/bin/activate` |

## Fazit

- RAG gibt dem Modell zur Frage passende Abschnitte der eigenen Doku; Halluzinationen zu internen Fakten werden so prüfbar.
- Indexieren: laden, an Überschriften zerlegen (≤ 400 Tokens), lokal einbetten, mit Metadaten in Chroma speichern.
- Metadaten (Version, Datenklasse, Abschnitt) sind die Grundlage für Filter und Quellenangaben.

Die Übung baut den Index der Kestrel-Doku mit `ingest.py`.

## Übung: Index der Kestrel-Doku bauen

**Dauer:** ca. 30 Minuten: Aufgabe 1–3 ca. 15 Minuten, danach die zwei Erweiterungen
**Ändert die Kestrel-Projektbasis?** Ja — `ingest.py` und der Index `chroma/`; Lab 4.2 sucht darin.

### Vorbereitung

Befehle und Prompts zum Kopieren: [`project/starters/PROMPTS.md`](../project/starters/PROMPTS.md).

Gearbeitet wird wieder im Ordner `playground/`. opencode aus Lab 3.5 mit `Strg+C` beenden. Im Terminal:

```bash
cd ~/project              # Projektordner; auf dem eigenen Rechner: Ordner project/ der Kursunterlagen
source .venv/bin/activate
cd playground
```

Gemeinsamen Stand herstellen; die erste Zeile sichert vorher die eigenen Dateien:

```bash
cp -r ../playground ../playground-tag1
cp -r ../examples/m03-agentic-coding/. .
```

Kopiere den Starter und baue den ersten Index:

```bash
cp ../starters/m04-l01-ingest.py ingest.py
python ingest.py
```

Erwartete Ausgabe (Beispiel; die Einbettung läuft lokal und dauert einige Sekunden):

```text
übersprungen (geheim): kx5-konzeptstudie
10 Dokumente, 70 Chunks (max. 400 Tokens) in chroma/ gespeichert

--- Chunk 0: kx4-grenzwerte v2.0 (intern)
KX-4 Grenzwerte (Tool-Limits der Missions-Toolchain) (Version 2.0)
# KX-4 Grenzwerte

Diese Tabelle ist die verbindliche Quelle der Tool-Limits in der Missions-Toolchain. Sie entspricht dem Betriebsha …

--- Chunk 35: kx4-handbuch v2.0 (intern)
KX-4 Betriebshandbuch (Version 2.0)
Der zulässige Temperaturbereich liegt zwischen −10 °C und +40 °C Außentemperatur. Unter 0 °C gilt Kapitel 5 (Betrieb bei Kälte). …

--- Chunk 69: wartungsbericht-2026-09 v1.0 (vertraulich)
Wartungsbericht September 2026 (Version 1.0)
# Wartungsbericht September 2026

Quartalswartung der Flotte mit Kapazitätstest der Akkus. Prüfer: Werkstattteam Flugbetrieb.

## Geprüfte Drohnen

| Serie …
```

„10 Dokumente" zählt alle geladenen Dateien, auch die übersprungene geheime. Chunk 35 ist ein Absatz ohne Überschrift: Die Suche erfährt nicht, aus welchem Kapitel er stammt.

### Aufgaben

#### Aufgabe 1: Handbuchfrage ohne Kontext stellen

Stelle die Frage an das Modell aus Lab 1.1, ohne Doku:

```bash
python hello_llm.py "Wie hoch ist die maximale Startmasse der KX-4?"
```

Erwartete Ausgabe (Beispiel mit `endpoint: local`, variiert je Modell):

```text
Endpunkt: local · Modell: granite4:micro · Temperatur: 0.2
Die maximale Startmasse der KX-4 Vermessungsdrohne beträgt 5 kg.
Tokens: 68 Eingabe + 25 Ausgabe · 10.8 s
```

`config.yaml` steht seit Lab 1.1 auf `endpoint: cloud`; dann lautet die erste Zeile `Endpunkt: cloud · Modell: mistralai/mistral-small-2603 · Temperatur: 0.2`, und das Cloud-Modell nennt einen eigenen, ebenso unbelegten Wert. Ohne Netz: Replay-Server wie im Fallback von Lab 1.1 (der antwortet auf diese Frage nur mit dem Replay-Hinweis) oder kurz `endpoint: local` setzen.

Vergleiche den Wert mit Abschnitt 3.1 in `../docs/kx4-handbuch-v2.md` und prüfe, ob die Antwort eine Quelle nennt.

#### Aufgabe 2: An Überschriften zerlegen

Ersetze in `ingest.py` in der Funktion `chunk` die Zeile mit `TODO(Aufgabe 2)` so, dass `sections` den Text vor jeder Überschrift `##` oder `###` trennt; der passende reguläre Ausdruck (Suchmuster für Text, Python-Modul `re`) steht im Kommentar daneben.

Mit opencode (im Ordner `playground/` gestartet, vorher `/new`):

```text
Schließe in ingest.py nur die Lücke TODO(Aufgabe 2): Trenne den Text vor jeder Überschrift ## oder ###, wie im Kommentar beschrieben. Ändere sonst nichts.
```

Starte danach den Index neu:

```bash
python ingest.py
```

Erwartete Ausgabe (Beispiel):

```text
übersprungen (geheim): kx5-konzeptstudie
10 Dokumente, 59 Chunks (max. 400 Tokens) in chroma/ gespeichert

--- Chunk 0: kx4-grenzwerte v2.0 (intern)
KX-4 Grenzwerte (Tool-Limits der Missions-Toolchain) (Version 2.0)
# KX-4 Grenzwerte

Diese Tabelle ist die verbindliche Quelle der Tool-Limits in der Missions-Toolchain. Sie entspricht dem Betriebsha …

--- Chunk 29: kx4-produktblatt v2.0 (oeffentlich)
KX-4 Produktblatt (Version 2.0)
# KX-4: Vermessungsdrohne für Gelände und Bauwerke

Die KX-4 von Kestrel Engineering vermisst Baufelder, Steinbrüche und Deiche und inspiziert Brücken, Dächer und Windk …

--- Chunk 58: wartungsbericht-2026-09 v1.0 (vertraulich)
Wartungsbericht September 2026 (Version 1.0)
## Freigabe

Beide Drohnen sind flugfähig und freigegeben. …
```

#### Aufgabe 3: Chunks mit Metadaten im Index ansehen

Lies zwei Chunks direkt aus Chroma: Abschnitt 3.1 aus Handbuch 1.0 (`c8`) und 2.0 (`c19`):

```bash
python -c "import chromadb; c = chromadb.PersistentClient(path='chroma').get_collection('kestrel'); print(c.count()); [print(m) for m in c.get(ids=['c8', 'c19'])['metadatas']]"
```

Erwartete Ausgabe (Beispiel; die Reihenfolge der Felder kann abweichen):

```text
59
{'latest': False, 'data_class': 'intern', 'version': '1.0', 'doc_id': 'kx4-handbuch', 'title': 'KX-4 Betriebshandbuch', 'section': '3.1 Maximale Startmasse'}
{'title': 'KX-4 Betriebshandbuch', 'version': '2.0', 'doc_id': 'kx4-handbuch', 'section': '3.1 Startmasse und Nutzlast', 'data_class': 'intern', 'latest': True}
```

Beide Versionen des Handbuchs liegen im Index; nur `latest` unterscheidet sie.

### Checkpoint

- Der Starter meldet 70 Chunks, nach Aufgabe 2 meldet `ingest.py` 59 Chunks.
- Der mittlere Beispiel-Chunk enthält nach Aufgabe 2 direkt nach der Titelzeile eine Überschrift (`#`).
- `kx5-konzeptstudie` steht als „übersprungen (geheim)" in der Ausgabe.
- Chroma liefert für `c8` und `c19` dieselbe `doc_id`, aber `version` 1.0 und 2.0.

### Abschlusskriterien

- `ingest.py` zerlegt an Überschriften; der Ordner `chroma/` enthält die Sammlung `kestrel` mit 59 Chunks.

### Erweiterung

Wer mit Aufgabe 1–3 fertig ist, macht beide Erweiterungen.

1. Baue den Index mit höchstens 100 Tokens je Chunk und vergleiche die Anzahl; stelle danach die 400 wieder her, weil Lab 4.2 mit diesem Index arbeitet:

   ```bash
   python ingest.py 100
   python ingest.py
   ```

2. Zähle die Chunks je Dokument im Index (`collections.Counter` zählt gleiche Werte):

   ```bash
   python -c "import chromadb, collections; c = chromadb.PersistentClient(path='chroma').get_collection('kestrel'); [print(n, d) for d, n in sorted(collections.Counter(m['doc_id'] for m in c.get()['metadatas']).items())]"
   ```

   Erwartete Ausgabe:

   ```text
   4 kx4-grenzwerte
   25 kx4-handbuch
   3 kx4-produktblatt
   7 simtool-doku
   5 testbericht-flugtests
   5 wartungsbericht-2026-03
   5 wartungsbericht-2026-06
   5 wartungsbericht-2026-09
   ```

### Fallback

- Aufgabe 1 ohne Netz und ohne Ollama: Replay-Server wie im Fallback von Lab 1.1.
- Ollama nicht erreichbar: `LLM_MODE=replay python ingest.py` rechnet Ersatz-Vektoren ohne Modell; Chunk-Zahlen und Ausgabe bleiben gleich, die Suche in Lab 4.2 ist dann nur im Replay sinnvoll.
- Aufgabe 2 gelingt nicht: `cp ../examples/m04-rag/ingest.py . && python ingest.py`.

## Lösung

### Aufgabe 1: Handbuchfrage ohne Kontext stellen

<details>
<summary>Lösung Aufgabe 1</summary>

Das Handbuch 2.0, Abschnitt 3.1, nennt 6,5 kg; das lokale Modell antwortete am 10.12.2026 mit 5 kg und ohne Quelle. Ein Cloud-Modell antwortet anders, kennt die erfundene KX-4 aber ebenso wenig. Ohne Quelle lässt sich keine dieser Antworten prüfen.

</details>

### Aufgabe 2: An Überschriften zerlegen

<details>
<summary>Lösung Aufgabe 2</summary>

```python
def chunk(text: str, max_tokens: int) -> list[str]:
    """Text an Überschriften (## und ###) zerlegen; zu lange Abschnitte an Leerzeilen teilen."""
    sections = re.split(r"\n(?=#{2,3} )", text)  # vor jeder Überschrift trennen
    chunks = []
    for section in sections:
        if len(section) / 4 <= max_tokens:  # grobe Schätzung: 1 Token ≈ 4 Zeichen
            chunks.append(section.strip())
        else:
            chunks.extend(p.strip() for p in section.split("\n\n") if p.strip())  # Tabellen bleiben ganz
    return chunks
```

`(?=#{2,3} )` ist ein Vorausblick: getrennt wird am Zeilenumbruch vor `## ` oder `### `, die Überschrift selbst bleibt am Anfang des neuen Chunks. Aus 70 werden 59 Chunks, weil Überschrift und Absätze eines Abschnitts jetzt zusammen bleiben.

</details>

### Aufgabe 3: Chunks mit Metadaten im Index ansehen

<details>
<summary>Lösung Aufgabe 3</summary>

`c.count()` liefert 59, `c.get(ids=…)` die gespeicherten Metadaten. Handbuch 1.0 (`latest: False`) und 2.0 (`latest: True`) beantworten dieselbe Frage mit 7,0 kg und 6,5 kg. Ohne Filter auf `latest` kann die Suche den veralteten Abschnitt liefern; genau das zeigt Lab 4.2.

</details>

### Erweiterung

<details>
<summary>Lösung Erweiterung</summary>

```text
$ python ingest.py 100
übersprungen (geheim): kx5-konzeptstudie
10 Dokumente, 68 Chunks (max. 100 Tokens) in chroma/ gespeichert
```

Mit 100 Tokens werden längere Abschnitte an Leerzeilen geteilt (68 statt 59 Chunks); mit 200 Tokens bleibt es bei 59, weil kein Abschnitt der Kestrel-Doku länger ist. Kleinere Chunks treffen genauer, verlieren aber Zusammenhang; `python ingest.py` stellt den Index mit 400 Tokens wieder her.

Zur Zählung: Die 59 Chunks verteilen sich auf acht Dokumente. Das Handbuch hat die meisten (25), weil beide Versionen 1.0 und 2.0 im Index liegen; genau diese Doppelung filtert Lab 4.2. Die geheime Konzeptstudie fehlt, und das Lieferanten-Memo aus Lab 2.2 liegt im Unterordner `docs/injection/`, den `ingest.py` nicht liest.

</details>
