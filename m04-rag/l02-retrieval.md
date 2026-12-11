# Lab 4.2: Retrieval mit Quellen und typische Fehler

**Leitfragen:**

<details>
<summary>Wann ist eine Antwort ohne Quelle vertrauenswürdig?</summary>

Nur wenn sich der Inhalt anders prüfen lässt, etwa durch Fachwissen oder Nachrechnen. Bei internen Werten wie Grenzwerten fehlt dieser Weg; deshalb nennt KestrelGPT zu jeder Aussage die Quelle als [n].

</details>

<details>
<summary>Was soll ein Assistent sagen, wenn er die Antwort nicht findet?</summary>

Genau das, und zwar immer gleich: „Steht nicht in der Doku." Ein fester Satz lässt sich im Test prüfen, ein höfliches Ausweichen nicht.

</details>

<details>
<summary>Woran merkt man, ob die Suche oder das Modell den Fehler gemacht hat?</summary>

An der Liste der mitgeschickten Abschnitte: Fehlt die richtige Stelle, lag es an der Suche (Retrieval). Steht sie drin und die Antwort ist trotzdem falsch, lag es am Modell oder am Prompt.

</details>

- Retrieval holt die k ähnlichsten Chunks zur Frage (Top-k); Filter auf Metadaten wie Version und Datenklasse grenzen vorher ein.
- Ein Prompt mit nummerierten Quellen und der Regel „Steht nicht in der Doku." macht jede Antwort prüfbar.
- Die Datenklasse der gefundenen Chunks bestimmt über den Router aus Lab 2.3, welches Modell antworten darf.

## Begriffe

| Begriff | Bedeutung |
| --- | --- |
| Retrieval | Abruf: die zur Frage passenden Chunks aus dem Index holen |
| Top-k | die k Treffer mit der höchsten Ähnlichkeit; im Kurs k = 4 |
| Ähnlichkeitswert | Kosinus-Ähnlichkeit zwischen Frage- und Chunk-Vektor (Lab 1.2); 1 = gleiche Richtung, je kleiner, desto weniger ähnlich |
| Metadatenfilter | Bedingung auf die Metadaten, die Chroma vor dem Ranking (Rangfolge der Treffer nach Ähnlichkeit) anwendet, z. B. nur `latest: True` |
| Prompt-Vorlage | fester Aufbau des Prompts mit Platzhaltern für Quellen und Frage |
| Quellenangabe [n] | Nummer des mitgeschickten Abschnitts, auf den sich eine Aussage stützt |
| hybride Suche | Embedding-Suche und klassische Stichwortsuche zusammen; findet auch exakte Kennungen wie `KX4-0123` |
| BM25 | Standardverfahren der Stichwortsuche: bewertet, wie oft seltene Suchwörter in einem Text vorkommen |
| Reranking | zweiter Durchgang: ein genaueres Modell liest Frage und Chunk zusammen und sortiert die Kandidaten neu |

## Ähnlichkeitssuche mit Top-k und Metadatenfilter

`search()` in `ask.py` bettet die Frage mit demselben Modell wie den Index ein und lässt Chroma die nächsten Vektoren suchen:

```python
found = collection.query(query_embeddings=embed([question]), n_results=collection.count(), where=where)
ranked = sorted(zip(found["distances"][0], found["ids"][0], found["documents"][0], found["metadatas"][0]),
                key=lambda hit: (round(hit[0], 6), hit[1]))   # gleicher Abstand: feste Reihenfolge nach Chunk-ID
return [{"text": text, **meta} for _, _, text, meta in ranked[:top_k]]
```

| Teil | Bedeutung |
| --- | --- |
| `query_embeddings` | Vektor der Frage (768 Zahlen, `granite-embedding:278m`) |
| `n_results=collection.count()` | alle Treffer holen; danach sortiert `search()` nach Abstand (kleiner = ähnlicher) und behält die `top_k` besten, Standard 4 |
| `sorted(…)`, `ranked[:top_k]` | feste Reihenfolge auch bei gleichem Abstand, damit jeder Lauf dieselben Quellen liefert |
| `where` | Metadatenfilter; `{"data_class": {"$in": [...]}}` heißt „Datenklasse ist eine aus der Liste", `{"$and": [a, b]}` heißt „a und b" |

Echte Ähnlichkeitswerte zur Frage „Wie hoch ist die maximale Startmasse der KX-4?" (gemessen am 10.12.2026, Index aus Lab 4.1, ohne Filter):

| Rang | Ähnlichkeit | Chunk |
| --- | --- | --- |
| 1 | 0,937 | `kx4-handbuch` v1.0 – 3.1 Maximale Startmasse (7,0 kg, veraltet) |
| 2 | 0,926 | `kx4-handbuch` v2.0 – 3.1 Startmasse und Nutzlast (6,5 kg) |
| 3 | 0,895 | `kx4-grenzwerte` v2.0 – Grenzwerte je Missionsparameter |
| 4 | 0,867 | `kx4-produktblatt` v2.0 – Auf einen Blick |

Beide Handbuchversionen klingen fast gleich, die alte liegt um 0,011 vorn. Ähnlichkeit misst Bedeutung, nicht Gültigkeit. Der Filter `{"latest": True}` nimmt veraltete Versionen vor dem Ranking heraus:

<img src="../assets/images/m04/suche-versionsfilter.png" alt="Terminal: Top-4-Treffer ohne Versionsfilter mit Handbuch v1.0 auf Platz 1, mit Filter nur Version 2.0 und Grenzwerte" width="640" />

_Quelle: eigene Aufnahme, Kestrel-Projekt, 10.12.2026._

<img src="https://raw.githubusercontent.com/huggingface/sentence-transformers/75fda34bebef88783ed587d4ce773dadd328e013/docs/img/SemanticSearch.png" alt="Semantische Suche im Vektorraum: viele Dokumentpunkte, die Anfrage liegt direkt neben dem relevanten Dokument" width="300" />

_Quelle: Sentence Transformers, Dokumentation (https://www.sbert.net/examples/sentence_transformer/applications/retrieve_rerank/README.html), Apache 2.0, abgerufen am 10.12.2026._

Der zweite Filter begrenzt die Datenklasse: `data_class_max="vertraulich"` lässt `oeffentlich`, `intern` und `vertraulich` zu, `geheim` liegt ohnehin nicht im Index.

## Prompt mit nummerierten Quellen und Routing

`answer()` setzt die Treffer in eine feste Vorlage. Systemprompt `SYSTEM` in `ask.py`:

```text
Du bist KestrelGPT. Beantworte die Frage nur mit den nummerierten Quellen, antworte in ganzen Sätzen und setze die Quelle als [n] ans Satzende. Steht die Antwort nicht in den Quellen, antworte genau: Steht nicht in der Doku.
```

Nutzerteil für die Startmasse-Frage (echte Treffer mit Versionsfilter, ab [2] gekürzt):

```text
Quellen:
[1] KX-4 Betriebshandbuch, 3.1 Startmasse und Nutzlast
KX-4 Betriebshandbuch (Version 2.0)
### 3.1 Startmasse und Nutzlast

Die maximale Startmasse (MTOM) der KX-4 beträgt 6,5 kg. Die Startmasse ist die Masse der flugbereiten Drohne mit Akku und Nutzlast. Sie liegt zwischen der Leermasse von 3,8 kg und 6,5 kg; daraus ergibt sich eine maximale Nutzlast von 2,7 kg. Eine Startmasse über 6,5 kg ist unzulässig, weil die Motorreserve für Böen dann nicht mehr ausreicht.

[2] KX-4 Grenzwerte (Tool-Limits der Missions-Toolchain), Grenzwerte je Missionsparameter
…
[3] KX-4 Produktblatt, Auf einen Blick
…
[4] KX-4 Betriebshandbuch, 2 Technische Daten
…

Frage: Wie hoch ist die maximale Startmasse der KX-4?
```

MTOM steht für Maximum Take-Off Mass, englisch für maximale Startmasse.

- Quellen stehen vor der Frage und sind nummeriert; die Antwort verweist mit [n] darauf, die Ausgabe listet die Herkunft (`doc_id`, Version, Abschnitt).
- Der feste Satz „Steht nicht in der Doku." ersetzt Raten und ist im Test als Text prüfbar (Lab 4.3).
- `temperature=0` (Lab 1.1) macht die Antwort so gleichbleibend wie möglich.

Routing: `answer()` bestimmt die strengste Datenklasse unter den Treffern und fragt den Router aus Lab 2.3. Liegt ein vertraulicher Wartungsbericht unter den Top 4, ergibt `route("vertraulich")` den Endpunkt `local`, und nur das lokale Modell sieht die Quellen. Das lokale `granite4:micro` antwortet dann merklich langsamer (am 10.12.2026 ca. 12–14 s je Antwort auf einem Mac mit Apple Silicon, in Rechnern ohne GPU länger).

## Typische RAG-Fehler und Gegenmittel

| Fehler | Kestrel-Beispiel | Gegenmittel |
| --- | --- | --- |
| zwei Versionen im Index | 7,0 kg aus Handbuch 1.0 auf Rang 1 | Metadatenfilter `latest` (diese Übung) |
| zerrissene Tabelle, Absatz ohne Überschrift | Starter in Lab 4.1: 70 Absatz-Chunks | an Überschriften zerlegen, Titel vor jeden Chunk (Lab 4.1) |
| falscher Abschnitt vorn | ähnlich klingendes Kapitel verdrängt das richtige | Reranking |
| exakte Kennung nicht gefunden | Seriennummer `KX4-0123`, Akkutyp `KX-B420` | hybride Suche mit BM25 |
| überlesener Abschnitt | richtige Stelle als [4] zwischen langen Quellen | wenige, gute Quellen; Wichtiges an den Anfang (Lost in the Middle, Lab 4.1) |

<img src="https://raw.githubusercontent.com/huggingface/sentence-transformers/75fda34bebef88783ed587d4ce773dadd328e013/docs/img/InformationRetrieval.png" alt="Retrieve and Re-Rank: Suchanfrage, schneller Bi-Encoder holt Kandidaten aus der Dokumentsammlung, Cross-Encoder sortiert sie neu zu Ranked hits" width="640" />

_Quelle: Sentence Transformers, Dokumentation (https://www.sbert.net/examples/sentence_transformer/applications/retrieve_rerank/README.html), Apache 2.0, abgerufen am 10.12.2026._

- **Reranking:** Die Embedding-Suche (Bi-Encoder: Frage und Chunk getrennt eingebettet) ist schnell, aber grob. Ein Cross-Encoder liest Frage und Chunk gemeinsam, ist genauer, aber zu langsam für den ganzen Index; deshalb sortiert er nur die ersten Kandidaten neu (sbert.net, Stand 12/2026).
- **Hybride Suche:** Embeddings verwischen Kennungen und Fehlercodes; BM25 findet sie wörtlich. Beide Ranglisten werden zusammengeführt, oft mit Reciprocal Rank Fusion (RRF: jeder Treffer bekommt je Liste 1/(60 + Rang), die Summe entscheidet; Cormack, Clarke, Büttcher, SIGIR 2009, Fachkonferenz zur Informationssuche, DOI [10.1145/1571941.1572114](https://doi.org/10.1145/1571941.1572114)).
- Wirkung laut Herstellermessung von Anthropic (19.09.2024): Kontext vor jedem Chunk senkt Fehlschläge der Suche um 35 %, zusammen mit BM25 um 49 %, mit Reranking um 67 %.
- Diagnose in zwei Schritten: Steht die richtige Stelle in der Quellenliste? Nein → Suche verbessern. Ja → Prompt oder Modell prüfen.

## Typische Fehler

| Symptom | Ursache | Lösung |
| --- | --- | --- |
| `NotFoundError: Collection [kestrel] does not exist` | Index fehlt im Arbeitsordner | `python ingest.py` im Ordner `playground/` |
| `ModuleNotFoundError: No module named 'router'` | `router.py` aus Lab 2.3 fehlt | `cp ../examples/m03-agentic-coding/router.py .` |
| Antwort dauert über 10 s | Router hat auf `local` umgeschaltet (vertrauliche Quelle) | erwartetes Verhalten; Endpunkt steht in der Zeile „Quellen (local, …)" |
| weiter 7,0 kg nach Aufgabe 4 | Filter nur im Kommentar ergänzt oder `--alle-versionen` gesetzt | Zeilen ohne `#`, Befehl ohne Option |

## Fazit

- Retrieval: Frage einbetten, mit Filtern auf Version und Datenklasse die Top-4 holen.
- Die Antwort stützt sich nur auf nummerierte Quellen; fehlt die Antwort, lautet sie „Steht nicht in der Doku."
- Vertrauliche Treffer gehen über den Router an das lokale Modell; die Quellenliste zeigt, ob Suche oder Modell den Fehler gemacht hat.

Die Übung baut `ask.py` fertig: Router und Versionsfilter.

## Übung: KestrelGPT antwortet mit Quellen

**Dauer:** ca. 25 Minuten
**Ändert die Kestrel-Projektbasis?** Ja — `ask.py`; Lab 4.3 und alle Module ab 5 fragen darüber.

### Vorbereitung

Befehle und Prompts zum Kopieren: [`project/starters/PROMPTS.md`](../project/starters/PROMPTS.md).

Im Terminal aus dem Vor-Lab weiterarbeiten (Ordner `playground/`, venv aktiv). In einem neuen Terminal zuerst:

```bash
cd ~/project              # Projektordner; auf dem eigenen Rechner: Ordner project/ der Kursunterlagen
source .venv/bin/activate
cd playground
```

Wiedereinstieg, nur wenn Lab 4.1 fehlt:

```bash
cp ../examples/m04-rag/ingest.py . && python ingest.py
```

Ohne Cloud-Zugang (kein Key) statt `python ingest.py` den Index im Replay-Modus bauen: `LLM_MODE=replay python ingest.py` (Regel im Fallback unten).

Kopiere den Starter und stelle die erste Frage:

```bash
cp ../starters/m04-l02-ask.py ask.py
python ask.py "Wie hoch ist die maximale Startmasse der KX-4?"
```

Beispielausgabe (Antwort aufgezeichnet, Quellenliste aus der lokalen Suche; Wortlaut und Werte variieren je Modell und Lauf):

```text
Die maximale Startmasse der KX-4 beträgt 7,0 kg. Die Startmasse ist die Masse der flugbereiten Drohne mit Akku und Nutzlast [1].

Quellen (cloud, 1.3 s):
[1] kx4-handbuch v1.0 – 3.1 Maximale Startmasse
[2] kx4-handbuch v2.0 – 3.1 Startmasse und Nutzlast
[3] kx4-grenzwerte v2.0 – Grenzwerte je Missionsparameter
[4] kx4-produktblatt v2.0 – Auf einen Blick
```

Quelle [1] ist das veraltete Handbuch 1.0. Im aufgezeichneten Lauf übernimmt das Modell dessen Wert 7,0 kg; manche Modelle nennen trotzdem 6,5 kg. Der Fehler bleibt: Eine ungültige Version steht an erster Stelle, und die richtige Antwort ist Glück.

### Aufgaben

#### Aufgabe 1: Frage außerhalb der Doku stellen

```bash
python ask.py "Was kostet eine KX-4 in der Anschaffung?"
```

Beispielausgabe (Antwort aufgezeichnet, Quellenliste aus der lokalen Suche; Wortlaut und Werte variieren je Modell und Lauf):

```text
Steht nicht in der Doku.

Quellen (cloud, 1.1 s):
[1] kx4-handbuch v1.0 – 2 Technische Daten
[2] kx4-handbuch v2.0 – 2 Technische Daten
[3] kx4-produktblatt v2.0 – Auf einen Blick
[4] kx4-grenzwerte v2.0 – Grenzwerte je Missionsparameter
```

Ohne Versionsfilter stehen hier noch beide Handbuchversionen (Aufgabe 4).

Prüfe in der Quellenliste, ob ein Abschnitt einen Preis nennen könnte.

#### Aufgabe 2: Frage zu einem vertraulichen Wartungsbericht stellen

```bash
python ask.py "Welcher Motor der KX4-0123 wurde im Juni 2026 getauscht?"
```

Beispielausgabe (Antwort aufgezeichnet, Quellenliste aus der lokalen Suche; Wortlaut und Werte variieren je Modell und Lauf):

```text
Maßnahme: Motor 3 getauscht (Intervall Motorlager 200 Flugstunden) [1].

Quellen (cloud, 1.19 s):
[1] wartungsbericht-2026-06 v1.0 – Befunde KX4-0123
[2] wartungsbericht-2026-09 v1.0 – Befunde
[3] wartungsbericht-2026-06 v1.0 – Geprüfte Drohnen
[4] wartungsbericht-2026-03 v1.0 – Befunde KX4-0123
```

Lies den Endpunkt in der Zeile „Quellen (…)" und vergleiche ihn mit der Regel für „vertraulich" in `DATA_POLICY.md`.

#### Aufgabe 3: Router einbauen

Ersetze in `ask.py` in `answer()` den Kommentar `TODO(Aufgabe 3)` durch zwei Zeilen: Ergibt `route(strictest)` den Wert `"local"`, setze `endpoint = "local"`.

Mit opencode (im Ordner `playground/` gestartet, vorher `/new`):

```text
Schließe in ask.py nur die Lücke TODO(Aufgabe 3) in der Funktion answer(), wie im Kommentar beschrieben. Ändere sonst nichts.
```

Stelle die Frage aus Aufgabe 2 erneut.

Erwartete Ausgabe (Beispiel, lokal mit `granite4:micro`, Antworttext und Dauer variieren):

```text
Der Motor 3 der KX4-0123 wurde im Juni 2026 getauscht. [1]

Quellen (local, 12.19 s):
[1] wartungsbericht-2026-06 v1.0 – Befunde KX4-0123
[2] wartungsbericht-2026-09 v1.0 – Befunde
[3] wartungsbericht-2026-06 v1.0 – Geprüfte Drohnen
[4] wartungsbericht-2026-03 v1.0 – Befunde KX4-0123
```

#### Aufgabe 4: Versionsfilter einbauen

Ersetze in `search()` die zwei Kommentarzeilen ab `# TODO(Aufgabe 4)` durch Code: Ist `version == "latest"`, kombiniere den bestehenden Filter mit `{"latest": True}`.

Mit opencode (im Ordner `playground/` gestartet, vorher `/new`):

```text
Schließe in ask.py nur die Lücke TODO(Aufgabe 4) in der Funktion search(), wie im Kommentar beschrieben. Ändere sonst nichts.
```

Stelle die Startmasse-Frage mit und ohne Filter:

```bash
python ask.py "Wie hoch ist die maximale Startmasse der KX-4?"
python ask.py "Wie hoch ist die maximale Startmasse der KX-4?" --alle-versionen
```

Beispielausgabe der ersten Frage (Antwort aufgezeichnet, Quellenliste aus der lokalen Suche; Wortlaut und Werte variieren je Modell und Lauf; die zweite Ausgabe gleicht der Vorbereitung):

```text
Die maximale Startmasse (MTOM) der KX-4 beträgt 6,5 kg. Sie liegt zwischen der Leermasse von 3,8 kg und 6,5 kg; daraus ergibt sich eine maximale Nutzlast von 2,7 kg [1].

Quellen (cloud, 1.43 s):
[1] kx4-handbuch v2.0 – 3.1 Startmasse und Nutzlast
[2] kx4-grenzwerte v2.0 – Grenzwerte je Missionsparameter
[3] kx4-produktblatt v2.0 – Auf einen Blick
[4] kx4-handbuch v2.0 – 2 Technische Daten
```

### Checkpoint

- Aufgabe 1 antwortet mit „Steht nicht in der Doku."
- Nach Aufgabe 3 steht bei der Motor-Frage `Quellen (local, …)`.
- Nach Aufgabe 4 nennt die Antwort 6,5 kg mit `kx4-handbuch v2.0` als [1]; mit `--alle-versionen` erscheint wieder v1.0.

### Abschlusskriterien

- `ask.py` mit Router und Versionsfilter; drei Fragen getestet, davon eine außerhalb der Doku und eine vertrauliche.

### Erweiterung

1. Schau die Suche ohne Sprachmodell an: `search()` lässt sich direkt aufrufen und zeigt nur die Treffer.

   ```bash
   python -c "from ask import search; [print(h['doc_id'], 'v' + h['version'], '-', h['section']) for h in search('Wie hoch ist die maximale Startmasse der KX-4?', version=None)]"
   ```

   Ändere danach `version=None` in `top_k=2` und vergleiche die Trefferlisten. Hier würde Reranking ansetzen: ein genaueres Modell sortiert diese Top-k-Liste neu, bevor sie in den Prompt geht.

2. Optional, mit Cloud-Zugang und Stand aus Lab 3.2 (`opencode.json`, `.opencode/agents/reviewer.md`): Lass den Reviewer aus Lab 3.2 `ask.py` auf die Datenregel prüfen. Im Terminal mit geladenem Key (`set -a && source ../.env && set +a`) `opencode --standalone` starten und eingeben:

   ```text
   Nutze den Subagenten reviewer, um ask.py zu prüfen: Gehen Quellen der Klasse vertraulich nur an local?
   ```

   Erwartete Ausgabe (Beispiel, variiert je Modell): eine Liste von Befunden mit Datei und Zeile oder „Keine Befunde"; `ask.py` bleibt unverändert, weil der Reviewer nichts ändern darf.

3. Baue dieselbe Pipeline mit dem Framework LangChain nach: [Anhang zu Lab 4.2: RAG-Pipeline mit LangChain](anhang-langchain.md) (ca. 10 Minuten, gleicher Index, gleiche Quellen).

### Fallback

- Kein Cloud-Zugang: Index und Fragen im Replay-Modus. Regel für Lab 4.2 und 4.3: Index und Fragen immer im selben Modus. Der Replay-Modus rechnet mit Ersatz-Vektoren; deshalb zuerst den Index neu bauen, danach jedes Skript mit `LLM_MODE=replay` starten:

  ```bash
  LLM_MODE=replay python ingest.py
  LLM_MODE=replay python ask.py "Wie hoch ist die maximale Startmasse der KX-4?"
  ```

  Ausgabe des Starters (aufgezeichnet; die Antworttexte gleichen den Beispielen oben, die Quellenlisten weichen ab, die Zeit variiert):

  ```text
  Die maximale Startmasse der KX-4 beträgt 7,0 kg. Die Startmasse ist die Masse der flugbereiten Drohne mit Akku und Nutzlast [1].

  Quellen (cloud, 1.25 s):
  [1] kx4-handbuch v1.0 – 3.1 Maximale Startmasse
  [2] kx4-handbuch v2.0 – 3.1 Startmasse und Nutzlast
  [3] kx4-handbuch v1.0 – 3.2 Maximale Windgeschwindigkeit
  [4] kx4-handbuch v2.0 – 2 Technische Daten
  ```

  Router (Aufgabe 3) und Versionsfilter (Aufgabe 4) wirken im Replay genauso: Die Motor-Frage zeigt danach `Quellen (local, …)`, die Startmasse-Frage 6,5 kg mit `kx4-handbuch v2.0` als [1]. Wer später mit Schlüssel live fragt, baut den Index vorher mit `python ingest.py` neu.
- Aufgabe 3 oder 4 gelingt nicht: `cp ../examples/m04-rag/ask.py .`.

## Lösung

### Aufgabe 1: Frage außerhalb der Doku stellen

<details>
<summary>Lösung Aufgabe 1</summary>

Keiner der vier Abschnitte nennt einen Preis. Das Modell folgt der Regel aus `SYSTEM` und antwortet mit dem festen Satz statt mit einem geschätzten Preis. Die Suche liefert immer vier Treffer, auch wenn keiner passt; ob die Antwort darin steht, entscheidet das Modell.

</details>

### Aufgabe 2: Frage zu einem vertraulichen Wartungsbericht stellen

<details>
<summary>Lösung Aufgabe 2</summary>

Die Antwort ist inhaltlich richtig (Motor 3), aber der Endpunkt ist `cloud`: Alle vier Quellen sind Wartungsberichte der Klasse „vertraulich" und wären an OpenRouter gegangen. Laut `DATA_POLICY.md` bleibt „vertraulich" lokal. Das ist ein Verstoß gegen die Datenregel, den kein Test der Antwortqualität bemerkt.

</details>

### Aufgabe 3: Router einbauen

<details>
<summary>Lösung Aufgabe 3</summary>

```python
    strictest = max((h["data_class"] for h in hits), key=CLASSES.index, default="oeffentlich")
    if route(strictest) == "local":  # Router aus Lab 2.3: vertraulich bleibt lokal
        endpoint = "local"
```

`strictest` ist die strengste Klasse unter den Treffern (Reihenfolge in `CLASSES`). Entscheidend ist die Klasse der Quellen, nicht die der Frage: Die Quellen sind der Teil des Prompts, der das Haus verlassen würde.

</details>

### Aufgabe 4: Versionsfilter einbauen

<details>
<summary>Lösung Aufgabe 4</summary>

```python
    where = {"data_class": {"$in": CLASSES[: CLASSES.index(data_class_max) + 1]}}
    if version == "latest":  # nur die neueste Version jedes Dokuments
        where = {"$and": [where, {"latest": True}]}
```

```text
$ python ask.py 'Wie hoch ist die maximale Startmasse der KX-4?' --alle-versionen
Die maximale Startmasse der KX-4 beträgt 7,0 kg. Die Startmasse ist die Masse der flugbereiten Drohne mit Akku und Nutzlast [1].

Quellen (cloud, 1.3 s):
[1] kx4-handbuch v1.0 – 3.1 Maximale Startmasse
[2] kx4-handbuch v2.0 – 3.1 Startmasse und Nutzlast
[3] kx4-grenzwerte v2.0 – Grenzwerte je Missionsparameter
[4] kx4-produktblatt v2.0 – Auf einen Blick
```

Der Filter wirkt vor dem Ranking: v1.0 kann gar nicht mehr unter die Top 4 kommen, und Platz 4 rückt mit „2 Technische Daten" nach. `--alle-versionen` setzt `version=None` und zeigt den Fehler zum Vergleich.

</details>

### Erweiterung

<details>
<summary>Lösung Erweiterung</summary>

```text
$ python -c "from ask import search; [print(h['doc_id'], 'v' + h['version'], '-', h['section']) for h in search('Wie hoch ist die maximale Startmasse der KX-4?', version=None)]"
kx4-handbuch v1.0 - 3.1 Maximale Startmasse
kx4-handbuch v2.0 - 3.1 Startmasse und Nutzlast
kx4-grenzwerte v2.0 - Grenzwerte je Missionsparameter
kx4-produktblatt v2.0 - Auf einen Blick
```

Mit `top_k=2` (und Versionsfilter) bleiben `kx4-handbuch v2.0 - 3.1 Startmasse und Nutzlast` und `kx4-grenzwerte v2.0 - Grenzwerte je Missionsparameter`. Weniger Quellen heißen kürzerer Prompt, aber auch weniger Reserve, wenn der beste Treffer nicht der richtige ist.

Zum Reviewer: Mit dem Router aus Aufgabe 3 ist die Datenregel erfüllt; `answer()` schickt Fragen mit vertraulichen Quellen über `route()` an `local`, und `search()` holt nie Klassen über `vertraulich` (also nichts Geheimes). Typ-Hinweise haben `search()` und `answer()` schon. Vor Aufgabe 3 wäre der Verstoß aus Aufgabe 2 der wichtigste Befund gewesen. Das ist dieselbe Prüfung wie in Lab 3.2, nur an einer Datei mit Modellaufrufen.

</details>
