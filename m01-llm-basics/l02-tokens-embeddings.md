# Lab 1.2: Tokens, Kontext und Embeddings

**Leitfragen:**

<details>
<summary>Warum kostet derselbe Text auf Deutsch oft mehr als auf Englisch?</summary>

Nicht immer: Cloud-Anbieter rechnen je Textstück (Token) ab, nicht je Wort, und im Lab braucht der deutsche Satz 16–20 Tokens, der gleichbedeutende englische 18. Je Wort braucht Deutsch aber mehr Tokens (8 deutsche Wörter ergeben bei GPT-OSS 17 Tokens, 10 englische 18), weil Tokenizer überwiegend aus englischem Text gelernt sind: Lange Fachwörter und Umlaute zerfallen in mehrere Stücke (`Wind · gesch · wind · igkeit`, `betr · ä · gt`). Teurer wird Deutsch deshalb vor allem bei vielen zusammengesetzten Wörtern (Komposita); die eigene Fachsprache messen.

</details>

<details>
<summary>Wie würde ein Computer erkennen, dass „Akku leer" und „Batterie entladen" dasselbe meinen?</summary>

Er übersetzt jeden Satz in eine lange Zahlenliste, die die Bedeutung beschreibt (Embedding), und vergleicht die Richtungen. In der Übung liegen die beiden Sätze bei 0,82, ein Satz über Wind nur bei 0,57.

</details>

<details>
<summary>Was passiert wohl, wenn ein Gespräch länger wird, als ein Modell sich merken kann?</summary>

Ein Modell sieht nur einen begrenzten Ausschnitt, das Kontextfenster. Was nicht hineinpasst, wird je nach Server abgeschnitten oder die Anfrage abgelehnt; das Modell „vergisst" den Anfang, ohne es zu merken.

</details>

- Modelle rechnen mit Tokens, nicht mit Wörtern. Kosten, Tempo und Kontextgrenze zählen in Tokens.
- Jedes Modell hat einen eigenen Tokenizer: derselbe Satz ergibt bei GPT-OSS 17, bei Granite 4 20 und bei Gemma 3 16 Tokens.
- Embeddings machen Bedeutung messbar: ähnliche Sätze zeigen in eine ähnliche Richtung. Darauf baut die Suche in Modul 4 auf.

## Begriffe

| Begriff | Bedeutung |
| --- | --- |
| Tokenizer | Programmteil, der Text in Tokens zerlegt und jedem Token eine Nummer (Token-ID) gibt; gehört fest zu einem Modell |
| Vokabular | Liste aller Tokens, die ein Tokenizer kennt, z. B. rund 201.000 bei GPT-OSS |
| Byte Pair Encoding (BPE) | Verfahren, das ein Vokabular aus häufigen Zeichenfolgen baut: oft benachbarte Paare werden schrittweise zu einem neuen Token verschmolzen |
| SentencePiece | Tokenizer-Bibliothek von Google (u. a. für Gemma), arbeitet nach einem ähnlichen Prinzip |
| Hugging Face | Plattform, auf der Modelle und Tokenizer zum Herunterladen liegen (wie ein App-Store für Modelle) |
| Kontextfenster | höchste Zahl an Tokens, die ein Modell auf einmal sieht: Systemprompt, Verlauf, Dokumente und Antwort zusammen |
| Embedding | Liste fester Länge aus Zahlen (Vektor), die die Bedeutung eines Textes beschreibt; bei `granite-embedding:278m` 768 Zahlen |
| Embedding-Modell | Modell, das nur Embeddings berechnet und keinen Text erzeugt |
| Vektor | geordnete Liste von Zahlen; mit 2 Zahlen ein Pfeil in der Ebene, mit 768 Zahlen ein Pfeil in einem 768-dimensionalen Raum |
| Kosinus-Ähnlichkeit | Maß dafür, wie ähnlich zwei Vektoren in ihrer Richtung sind: 1 = gleiche Richtung, 0 = rechtwinklig (nichts gemeinsam) |
| Skalarprodukt | Summe der paarweisen Produkte zweier Vektoren: `a1·b1 + a2·b2 + …` |
| Ähnlichkeitsmatrix | Tabelle, die jeden Satz mit jedem vergleicht; Diagonale = Satz mit sich selbst = 1,00 |

## Tokenisierung mit Byte Pair Encoding

<img src="https://huggingface.co/datasets/huggingface-course/documentation-images/resolve/96e71ad956904da670e6827274fc2c9b735b09d5/en/chapter2/bpe_subword.svg" alt="Subword-Tokenisierung des Satzes Let's do tokenization: das Wort tokenization ist in die zwei Teile token und ization zerlegt" width="720" />

_Quelle: Hugging Face LLM Course, Kapitel 2, Apache 2.0 (https://huggingface.co/learn/llm-course/chapter2/4), abgerufen am 10.12.2026._

BPE stammt aus der Datenkompression (Gage 1994) und wurde 2015 auf Wortteile übertragen ([Sennrich et al., arXiv 1508.07909](https://arxiv.org/abs/1508.07909)). Das Vokabular entsteht einmal vor dem Training:

1. Start mit einzelnen Zeichen (Bytes).
2. Das häufigste benachbarte Paar im Trainingstext wird ein neues Token (`e` + `n` → `en`).
3. Wiederholen, bis das Vokabular die Zielgröße hat.

Häufige Wörter werden so ein einziges Token, seltene zerfallen in Teile. Jeder Tokenizer hat einen Namen; der von GPT-OSS heißt `o200k_harmony`. Für das Modell ist ein Satz danach nur eine Zahlenfolge; „Die maximale Startmasse der KX-4 beträgt 6,5 kg." ist für GPT-OSS `[8796, 76380, 7972, 4227, 344, …]`.

| Tokenizer | Vokabular | „Die maximale Startmasse der KX-4 beträgt 6,5 kg." | „Windgeschwindigkeit über 12 m/s: Mission abbrechen!" | englischer Satz |
| --- | --- | --- | --- | --- |
| GPT-OSS (Tokenizer `o200k_harmony`) | 201.088 | 17 | 13 | 18 |
| Granite 4 Micro | 100.352 | 20 | 15 | 18 |
| Gemma 3 (SentencePiece) | 262.144 | 16 | 14 | 18 |

Bei diesen kurzen Sätzen liegen Deutsch und Englisch gleichauf; Unterschiede entstehen bei Komposita und Umlauten (Punkte unten).

_Tokens gemessen mit `tokens.py` am 10.12.2026; Vokabular laut [GPT-OSS Model Card](https://arxiv.org/abs/2508.10925) und [Gemma 3 Technical Report](https://arxiv.org/abs/2503.19786), Granite gemessen mit `tokenizers`._

- Fachwörter zerfallen: Granite 4 braucht für `Windgeschwindigkeit` vier Tokens, Gemma 3 zwei.
- Umlaute kosten: Granite 4 zerlegt `beträgt` in `betr · ä · gt`.
- Zahlen: Gemma 3 zerlegt jede Zahl in Einzelziffern (`1 · 2`), so vorgesehen im Tech Report („split digits").
- Kosten: 1.000 Anfragen mit je 500 Eingabe- und 200 Ausgabe-Tokens kosten bei Mistral Small 4 (0,15 / 0,60 USD je Million) rund 0,20 USD; 20 % mehr Tokens durch einen anderen Tokenizer heißt 20 % mehr Kosten.

## Kontextfenster und Überlauf

<img src="https://files.ollama.com/context_length.png" alt="Einstellung Context length in der Ollama-App: Schieberegler von 4k bis 128k, eingestellt auf 64k, mit dem Text: Context length determines how much of your conversation local LLMs can remember and use to generate responses" width="680" />

_Quelle: Ollama, Blog „Ollama's new app" (https://ollama.com/blog/new-app), abgerufen am 10.12.2026._

Alles, was das Modell für eine Antwort berücksichtigen soll, muss gleichzeitig ins Kontextfenster passen: Systemprompt, Verlauf, mitgeschickte Dokumente und die Antwort selbst.

| Modell | Kontextfenster laut Hersteller | Quelle |
| --- | --- | --- |
| Gemma 3 1B | 32.768 Tokens (32K) | [Gemma-3-Model-Card](https://gemma.ai/models/gemma-3/) |
| Granite 4 Micro | 128K | [Ollama](https://ollama.com/library/granite4/tags) |
| GPT-OSS 120B / 20B | 131.072 | [OpenRouter-Modellliste](https://openrouter.ai/api/v1/models) |

- Ollama nutzt nicht automatisch das volle Fenster; die Größe ist einstellbar (Umgebungsvariable `OLLAMA_CONTEXT_LENGTH` oder Modell-Parameter `num_ctx`), und jeder Token im Fenster belegt Arbeitsspeicher ([Ollama Context Length](https://docs.ollama.com/context-length), abgerufen am 10.12.2026).
- Läuft das Fenster über, schneidet der Server je nach Einstellung den Anfang ab oder lehnt die Anfrage ab. Das Modell bemerkt das nicht: Was fehlt, existiert für die Antwort nicht.
- Praxisfolge: nicht ganze Handbücher in den Prompt legen, sondern die passenden Abschnitte suchen (Modul 4).

## Embeddings und Kosinus-Ähnlichkeit

<img src="https://thumb.wikimedia.org/wikipedia/commons/thumb/3/3f/Word_vector_illustration.jpg/960px-Word_vector_illustration.jpg" alt="Synthetische Wortvektoren in 2D: Man, Woman, King, Queen; die gestrichelten Linien Man zu Woman und King zu Queen laufen parallel" width="420" />

_Quelle: Wikimedia Commons, Singerep, CC BY-SA 4.0 (https://commons.wikimedia.org/wiki/File:Word_vector_illustration.jpg), abgerufen am 10.12.2026._

Ein Embedding-Modell ordnet jedem Text einen Punkt in einem Raum mit vielen Achsen zu, wie Koordinaten auf einer Landkarte der Bedeutung: Texte mit ähnlicher Bedeutung landen nahe beieinander. Die Idee ist alt (word2vec, ein frühes Verfahren für Wortvektoren, [arXiv 1301.3781](https://arxiv.org/abs/1301.3781), 16.01.2013); heute gibt es Modelle für ganze Sätze.

Im Kurs: `granite-embedding:278m` von IBM, 278 Mio. Parameter, 768 Zahlen je Text, höchstens 512 Tokens Eingabe, 12 Sprachen inkl. Deutsch, Apache 2.0 ([Model Card](https://huggingface.co/ibm-granite/granite-embedding-278m-multilingual), 18.12.2024). Wichtig: bei Ollama immer mit Tag laden (`granite-embedding:278m`); ohne Tag kommt ein englisches 30M-Modell.

<img src="https://thumb.wikimedia.org/wikipedia/commons/thumb/2/23/CosineSimilarity.png/500px-CosineSimilarity.png" alt="Kosinus-Ähnlichkeit: zwei Pfeile car und truck vom Ursprung mit 80 Grad Winkel, drumherum verwandte Begriffe wie convertible, cargo capacity, towing" width="400" />

_Quelle: Wikimedia Commons, StandingFuture, CC BY-SA 4.0 (https://commons.wikimedia.org/wiki/File:CosineSimilarity.png), abgerufen am 10.12.2026._

Die Kosinus-Ähnlichkeit vergleicht nur die Richtung zweier Vektoren a und b, nicht ihre Länge:

```text
cos(a, b) = (a1·b1 + a2·b2 + … + a768·b768) / (Länge(a) · Länge(b))      mit Länge(a) = √(a1² + a2² + … + a768²)
```

- 1,00 = gleiche Richtung, 0 = rechtwinklig. Bei diesem Modell liegen auch unverwandte Sätze bei etwa 0,5–0,7: Aussagekräftig ist die Rangfolge, nicht der absolute Wert.
- Suche mit Embeddings: Frage einbetten, mit allen Abschnitten vergleichen, die ähnlichsten nehmen. „Akku leer" findet so auch „Batterie entladen", obwohl kein Wort gleich ist.

## Typische Fehler

| Symptom | Ursache | Lösung |
| --- | --- | --- |
| `Warning: You are sending unauthenticated requests to the HF Hub` | Tokenizer werden ohne Hugging-Face-Konto geladen | harmlos, ignorieren |
| `GPT-OSS: Tokenizer nicht ladbar (…)` | kein Netz beim ersten Laden, Tokenizer noch nicht im lokalen Zwischenspeicher (Cache) | Netz prüfen; in der Schulungs-VM sind die Tokenizer vorab geladen |
| `Gemma 3: … nicht ladbar` mit `google/gemma-3-1b-it` | Original-Repo ist gesperrt (Lizenz akzeptieren, Login) | frei ladbare Kopie `unsloth/gemma-3-1b-it` nutzen (steht im Starter) |
| `model "granite-embedding:278m" not found` | Modell nicht geladen (oder ohne Tag gezogen) | `ollama pull granite-embedding:278m` |
| Matrix zeigt nur `0.00` | `cosine()` gibt noch `0.0` zurück | Aufgabe 4 |

## Fazit

- Tokens sind die Währung: Abrechnung, Tempo und Kontextgrenze hängen an ihrer Zahl, und die hängt vom Tokenizer ab.
- Das Kontextfenster ist hart begrenzt; was nicht hineinpasst, fehlt der Antwort.
- Embeddings vergleichen Bedeutung statt Wortlaut; die Rangfolge der Kosinus-Werte zählt.

In der Übung zerlegen drei Tokenizer Kestrel-Sätze, und ein lokales Embedding-Modell vergleicht fünf Sätze.

## Übung: Tokens zählen, Bedeutung vergleichen

**Dauer:** ca. 20 Minuten
**Ändert die Kestrel-Projektbasis?** Nein — `tokens.py` und `embeddings.py` stehen für sich; kein späteres Lab baut darauf auf.

### Vorbereitung

Im Terminal aus dem Vor-Lab weiterarbeiten (Ordner `playground/`, venv aktiv). In einem neuen Terminal zuerst:

```bash
cd ~/project              # Projektordner; auf dem eigenen Rechner: Ordner project/ der Kursunterlagen
source .venv/bin/activate
cd playground
```

Kopiere beide Starter und starte den Token-Vergleich. Der erste Start lädt die drei Tokenizer von Hugging Face (zusammen ca. 30 MB):

```bash
cp ../starters/m01-l02-tokens.py tokens.py
cp ../starters/m01-l02-embeddings.py embeddings.py
python tokens.py
```

Erwartete Ausgabe (`_` steht für ein Leerzeichen; die erste Zeile ist ein harmloser Hinweis, siehe Typische Fehler):

```text
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.
== GPT-OSS (openai/gpt-oss-20b)
 17 Tokens | Die · _maximale · _Start · mas · se · _der · _K · X · - · 4 · _beträgt · _ · 6 · , · 5 · _kg · .
 13 Tokens | Wind · gesch · windigkeit · _über · _ · 12 · _m · /s · : · _Mission · _abbre · chen · !
 18 Tokens | The · _maximum · _take · -off · _mass · _of · _the · _K · X · - · 4 · _is · _ · 6 · . · 5 · _kg · .

== Granite 4 (ibm-granite/granite-4.0-micro)
 20 Tokens | Die · _maxim · ale · _Start · mas · se · _der · _K · X · - · 4 · _betr · ä · gt · _ · 6 · , · 5 · _kg · .
 15 Tokens | Wind · gesch · wind · igkeit · _über · _ · 12 · _m · /s · : · _Mission · _ab · bre · chen · !
 18 Tokens | The · _maximum · _take · -off · _mass · _of · _the · _K · X · - · 4 · _is · _ · 6 · . · 5 · _kg · .

== Gemma 3 (unsloth/gemma-3-1b-it)
 16 Tokens | Die · _maximale · _Start · mas · se · _der · _KX · - · 4 · _beträgt · _ · 6 · , · 5 · _kg · .
 14 Tokens | Wind · geschwindigkeit · _über · _ · 1 · 2 · _m · / · s · : · _Mission · _ab · brechen · !
 18 Tokens | The · _maximum · _take · - · off · _mass · _of · _the · _KX · - · 4 · _is · _ · 6 · . · 5 · _kg · .
```

### Aufgaben

#### Aufgabe 1: Ein Fachwort in drei Tokenizern

Filtere die Ausgabe auf den Satz mit `Windgeschwindigkeit` (`grep` zeigt nur Zeilen mit dem Suchwort):

```bash
python tokens.py | grep Wind
```

Erwartete Ausgabe:

```text
 13 Tokens | Wind · gesch · windigkeit · _über · _ · 12 · _m · /s · : · _Mission · _abbre · chen · !
 15 Tokens | Wind · gesch · wind · igkeit · _über · _ · 12 · _m · /s · : · _Mission · _ab · bre · chen · !
 14 Tokens | Wind · geschwindigkeit · _über · _ · 1 · 2 · _m · / · s · : · _Mission · _ab · brechen · !
```

#### Aufgabe 2: Eigenen Fachsatz zerlegen

Ergänze in `tokens.py` in der Liste `SENTENCES` einen eigenen Fachsatz (`TODO(Aufgabe 2)`), z. B. `"Akku KX-B360 nach 300 Ladezyklen ersetzen."`, und starte das Skript erneut:

```bash
python tokens.py
```

Erwartete Ausgabe (Beispiel mit dem Satz oben; je Tokenizer kommt eine vierte Zeile hinzu):

```text
== GPT-OSS (openai/gpt-oss-20b)
…
 14 Tokens | Ak · ku · _K · X · -B · 360 · _nach · _ · 300 · _Lade · zyk · len · _ersetzen · .

== Granite 4 (ibm-granite/granite-4.0-micro)
…
 18 Tokens | Ak · ku · _K · X · -B · 360 · _nach · _ · 300 · _L · ade · zy · k · len · _ · erset · zen · .

== Gemma 3 (unsloth/gemma-3-1b-it)
…
 20 Tokens | Ak · ku · _KX · - · B · 3 · 6 · 0 · _nach · _ · 3 · 0 · 0 · _L · ade · zyk · len · _erset · zen · .
```

#### Aufgabe 3: Embeddings berechnen

Starte das Embedding-Skript. Es schickt fünf Sätze an das lokale Embedding-Modell und vergleicht jeden mit jedem; die Vergleichsfunktion fehlt noch:

```bash
python embeddings.py
```

Erwartete Ausgabe:

```text
Modell: granite-embedding:278m · 768 Zahlen je Satz

                                    1      2      3      4      5
1 Akku leer                      0.00   0.00   0.00   0.00   0.00
2 Batterie entladen              0.00   0.00   0.00   0.00   0.00
3 Wind zu stark für den Start    0.00   0.00   0.00   0.00   0.00
4 Böen über dem Grenzwert        0.00   0.00   0.00   0.00   0.00
5 Kaffeemaschine defekt          0.00   0.00   0.00   0.00   0.00
```

#### Aufgabe 4: Kosinus-Ähnlichkeit programmieren

Ersetze in `embeddings.py` in der Funktion `cosine()` die Zeile `return 0.0` (`TODO(Aufgabe 4)`): Skalarprodukt von `a` und `b` geteilt durch das Produkt der beiden Längen. Starte das Skript:

```bash
python embeddings.py
```

Erwartete Ausgabe:

```text
Modell: granite-embedding:278m · 768 Zahlen je Satz

                                    1      2      3      4      5
1 Akku leer                      1.00   0.82   0.57   0.55   0.68
2 Batterie entladen              0.82   1.00   0.57   0.55   0.64
3 Wind zu stark für den Start    0.57   0.57   1.00   0.61   0.57
4 Böen über dem Grenzwert        0.55   0.55   0.61   1.00   0.53
5 Kaffeemaschine defekt          0.68   0.64   0.57   0.53   1.00
```

### Checkpoint

- `tokens.py` zeigt je Tokenizer vier Zeilen; der eigene Satz hat bei den drei Tokenizern verschiedene Tokenzahlen.
- `embeddings.py` zeigt eine symmetrische Matrix mit `1.00` auf der Diagonale.
- „Akku leer" und „Batterie entladen" haben den höchsten Wert außerhalb der Diagonale (`0.82`).

### Abschlusskriterien

- `tokens.py` enthält einen eigenen Fachsatz.
- `cosine()` berechnet die Kosinus-Ähnlichkeit; die Matrix stimmt mit der erwarteten Ausgabe überein.

### Erweiterung

Ergänze in `embeddings.py` in `SENTENCES` den Satz `"Ladestand niedrig"` und starte das Skript erneut.

```bash
python embeddings.py
```

Erwartete Ausgabe:

```text
Modell: granite-embedding:278m · 768 Zahlen je Satz

                                    1      2      3      4      5      6
1 Akku leer                      1.00   0.82   0.57   0.55   0.68   0.77
2 Batterie entladen              0.82   1.00   0.57   0.55   0.64   0.73
3 Wind zu stark für den Start    0.57   0.57   1.00   0.61   0.57   0.64
4 Böen über dem Grenzwert        0.55   0.55   0.61   1.00   0.53   0.59
5 Kaffeemaschine defekt          0.68   0.64   0.57   0.53   1.00   0.60
6 Ladestand niedrig              0.77   0.73   0.64   0.59   0.60   1.00
```

### Fallback

- Tokenizer nicht ladbar (kein Netz): Die erwartete Ausgabe oben stammt aus einem echten Lauf; Aufgabe 1 und 2 daran nachvollziehen und mit Aufgabe 3 weitermachen.
- Ollama nicht erreichbar: Den Replay-Server in einem zweiten Terminal starten (wie im Fallback von Lab 1.1; Terminal offen lassen):

  ```bash
  cd ~/project              # Projektordner; auf dem eigenen Rechner: Ordner project/ der Kursunterlagen
  source .venv/bin/activate
  cd playground
  python -m kestrel.replay.server
  ```

  Im ersten Terminal im Arbeitsordner `LOCAL_BASE_URL=http://127.0.0.1:11500/v1 python embeddings.py` ausführen. Der Replay-Server liefert die aufgezeichneten Vektoren der fünf Sätze, die Matrix ist dieselbe.
- Fertiger Stand: `../examples/m01-llm-basics/tokens.py` und `embeddings.py`.

## Lösung

### Aufgabe 1: Ein Fachwort in drei Tokenizern

<details>
<summary>Lösung Aufgabe 1</summary>

`Windgeschwindigkeit` kostet bei GPT-OSS drei, bei Granite 4 vier und bei Gemma 3 zwei Tokens. Gemma 3 zerlegt zusätzlich `12` in `1 · 2`. Derselbe Satz braucht deshalb 13, 15 oder 14 Tokens, je nach Modell.

</details>

### Aufgabe 2: Eigenen Fachsatz zerlegen

<details>
<summary>Lösung Aufgabe 2</summary>

```python
SENTENCES = [
    "Die maximale Startmasse der KX-4 beträgt 6,5 kg.",
    "Windgeschwindigkeit über 12 m/s: Mission abbrechen!",
    "The maximum take-off mass of the KX-4 is 6.5 kg.",
    "Akku KX-B360 nach 300 Ladezyklen ersetzen.",
]
```

Der Satz mit Typbezeichnung und Zahl braucht 14 (GPT-OSS), 18 (Granite 4) oder 20 Tokens (Gemma 3): Gemma 3 zerlegt `360` und `300` in Einzelziffern, Granite 4 zerlegt `Ladezyklen` in fünf Teile. Produktnamen wie `KX-B360` kennt kein Vokabular und zerfallen immer.

</details>

### Aufgabe 3: Embeddings berechnen

<details>
<summary>Lösung Aufgabe 3</summary>

Die Kopfzeile bestätigt, dass Ollama antwortet und das Modell 768 Zahlen je Satz liefert. Die Matrix bleibt bei `0.00`, weil `cosine()` noch nichts rechnet.

</details>

### Aufgabe 4: Kosinus-Ähnlichkeit programmieren

<details>
<summary>Lösung Aufgabe 4</summary>

```python
def cosine(a: list[float], b: list[float]) -> float:
    """Kosinus-Ähnlichkeit: 1 = gleiche Richtung, 0 = nichts gemeinsam."""
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))
```

`zip(a, b)` bildet die Paare `(a1, b1), (a2, b2), …`; die Summe ihrer Produkte ist das Skalarprodukt. Ergebnis: „Akku leer" ↔ „Batterie entladen" 0,82, „Wind zu stark" ↔ „Böen über dem Grenzwert" 0,61. „Kaffeemaschine defekt" liegt mit 0,68 näher an „Akku leer" als die Windsätze: Beide beschreiben einen Defekt. Deshalb zählt die Rangfolge, nicht ein fester Schwellenwert.

</details>

### Erweiterung

<details>
<summary>Lösung Erweiterung</summary>

```python
SENTENCES = [
    "Akku leer",
    "Batterie entladen",
    "Wind zu stark für den Start",
    "Böen über dem Grenzwert",
    "Kaffeemaschine defekt",
    "Ladestand niedrig",
]
```

„Ladestand niedrig" liegt am nächsten an „Akku leer" (0,77) und „Batterie entladen" (0,73): Das Modell erkennt das Thema Energie ohne gemeinsames Wort.

</details>
