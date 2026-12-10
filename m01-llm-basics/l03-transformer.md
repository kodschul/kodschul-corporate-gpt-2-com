# Lab 1.3: Transformer: Self-Attention, Feed-Forward, Reasoning

**Leitfragen:**

<details>
<summary>Wie geht der Satz „Die maximale Startmasse der Drohne beträgt …" weiter, und woher kommt dieses Wissen?</summary>

Mit einer Zahl und einer Einheit. Ein Modell kennt nur Muster aus seinen Trainingstexten, nicht die KX-4: Ein kleines deutsches Modell tippt in der Übung auf „ 1" (4,1 %) oder „ 2" (3,9 %). Den richtigen Wert 6,5 kg liefert nur eine Quelle.

</details>

<details>
<summary>Woher soll ein Modell in einem langen Satz wissen, worauf sich „sie" bezieht?</summary>

Jedes Wort darf auf alle vorherigen Wörter „schauen" und gewichtet, welche gerade wichtig sind (Self-Attention). In der Übung legt ein Teil des Modells 96 % seiner Aufmerksamkeit von „sie" auf „Drohne".

</details>

<details>
<summary>Wann ist eine Antwort, die nur „wahrscheinlich" stimmt, im eigenen Fachgebiet ein Problem?</summary>

Bei Grenzwerten, Berechnungen, Freigaben und allem, was ohne Prüfung weiterverwendet wird. Dort rechnet und prüft Code, und ein Mensch gibt frei (Modul 5).

</details>

- Ein Sprachmodell berechnet für jedes Token seines Vokabulars eine Wahrscheinlichkeit, zieht eines und wiederholt das; die Temperatur formt diese Verteilung.
- Self-Attention verbindet die Tokens untereinander, Feed-Forward-Netze wenden gelernte Muster auf jedes Token an; beides wechselt sich in vielen Schichten ab.
- Reasoning-Modelle schreiben vor der Antwort Denk-Tokens: oft genauer bei Rechenaufgaben, aber langsamer, teurer und ohne Garantie.

## Begriffe

| Begriff | Bedeutung |
| --- | --- |
| Transformer | Bauplan fast aller heutigen Sprachmodelle (2017): ein Stapel gleich gebauter Schichten |
| Schicht (Block) | eine Stufe im Stapel aus Self-Attention und Feed-Forward-Netz; GPT-2 klein hat 12 |
| Self-Attention | Rechenschritt, in dem jedes Token die vorherigen Tokens gewichtet und deren Information übernimmt |
| Aufmerksamkeitskopf (Head) | eine von mehreren parallelen Self-Attention-Rechnungen je Schicht; jeder Kopf achtet auf andere Bezüge |
| Feed-Forward-Netz (FFN) | zwei große Matrixmultiplikationen je Token mit einer Knickfunktion dazwischen; speichert gelernte Muster und Fakten |
| Logits | Rohwerte, die das Modell für jedes mögliche nächste Token ausgibt (beliebige Zahlen, keine Prozente) |
| Softmax | Funktion, die Rohwerte in Wahrscheinlichkeiten umrechnet, die zusammen 100 % ergeben |
| Sampling | Ziehen des nächsten Tokens gemäß den Wahrscheinlichkeiten, wie Würfeln mit gezinkten Würfeln |
| Temperatur | teilt die Logits vor dem Softmax: kleiner als 1 macht die Verteilung spitzer, größer als 1 flacher |
| Top-p | zieht nur aus den wahrscheinlichsten Tokens, die zusammen p (z. B. 90 %) ausmachen |
| GPT-2 | Sprachmodell von OpenAI aus dem Jahr 2019; im Lab die deutsche Variante `dbmdz/german-gpt2` mit 124 Mio. Parametern |
| PyTorch, `transformers` | Python-Bibliotheken: PyTorch (`torch`) rechnet mit großen Zahlenfeldern, `transformers` lädt Modelle von Hugging Face |
| Heatmap | Tabelle als Farbbild: hell = großer Wert, dunkel = kleiner Wert |
| Reasoning-Modell | Modell, das vor der Antwort Zwischenschritte als zusätzliche Tokens erzeugt („denkt") |
| Denk-Tokens | diese Zwischenschritte; meist nicht sichtbar, aber als Ausgabe-Tokens abgerechnet |
| Halluzination | flüssige, plausible, aber falsche Aussage eines Modells |

## Weg eines Tokens durch den Transformer

<img src="https://thumb.wikimedia.org/wikipedia/commons/thumb/5/51/Full_GPT_architecture.svg/960px-Full_GPT_architecture.svg.png" alt="GPT-Architektur: links der Stapel Input Embedding und Positional Encoding, Transformer Blocks Layer 1 bis L, LayerNorm, Linear, Softmax; rechts ein Block im Detail mit Masked Multi-Head Attention und Feed-Forward aus Linear, GeLU, Linear" width="520" />

_Quelle: Wikimedia Commons, Marxav/Mrmw, CC0 (https://commons.wikimedia.org/wiki/File:Full_GPT_architecture.svg), abgerufen am 10.12.2026._

```mermaid
flowchart LR
  T["Text"] --> K["Tokens<br/>(Lab 1.2)"] --> E["Embedding<br/>768 Zahlen je Token<br/>+ Position"]
  E --> B["12 × Schicht:<br/>Self-Attention → Feed-Forward"]
  B --> L["Logits für alle<br/>50.265 Tokens"] --> S["Softmax<br/>→ Prozente"] --> Z["Sampling<br/>(Temperatur, Top-p)"]
  Z -->|"neues Token anhängen,<br/>von vorn"| K
```

| Baustein | Was er tut | Anteil an `dbmdz/german-gpt2` (124 Mio. Parameter) |
| --- | --- | --- |
| Embedding | macht aus jeder Token-ID einen Vektor mit 768 Zahlen, plus Position im Satz | 39,0 Mio. |
| Self-Attention (12 Schichten × 12 Köpfe) | jedes Token sammelt Information von früheren Tokens | 28,3 Mio. |
| Feed-Forward (12 Schichten, 768 → 3072 → 768) | verarbeitet jedes Token einzeln mit gelernten Mustern | 56,7 Mio. |

_Gezählt mit PyTorch am 10.12.2026; Kontext des Modells: 512 Tokens._

Self-Attention in drei Schritten: Jedes Token bildet eine Frage (Query), jedes frühere Token ein Etikett (Key) und einen Inhalt (Value). Passt die Frage zum Etikett, bekommt es viel Gewicht; die Gewichte ergeben 100 %, und der neue Vektor ist die gewichtete Summe der Inhalte. Vergleich: beim Lesen kurz zurückblicken, worauf sich „sie" bezieht. Ein GPT-Modell schaut dabei nur nach links, nie auf spätere Tokens.

<img src="https://thumb.wikimedia.org/wikipedia/commons/thumb/8/81/Attention-qkv.png/960px-Attention-qkv.png" alt="Rechenweg eines Attention-Heads am Satz see that girl run: das Wort that bildet eine Query, alle Wörter Keys und Values, die Softmax-Gewichte zeigen auf girl" width="640" />

_Quelle: Wikimedia Commons, Numiri, CC BY-SA 4.0 (https://commons.wikimedia.org/wiki/File:Attention-qkv.png), abgerufen am 10.12.2026._

Echte Attention eines Kopfes in `dbmdz/german-gpt2` (Ergebnis von Aufgabe 3). Zeile = Token, das schaut; Spalte = Token, auf das es schaut. In der Zeile „sie" leuchtet „hne" (das zweite Token von „Dro · hne") mit 96 %; Zeilen ohne klaren Bezug legen ihr Gewicht in diesem Kopf auf das erste Token „Die":

<img src="../assets/images/m01/attention-heatmap.png" alt="Heatmap Self-Attention Schicht 6 Kopf 5 für den Satz Die Drohne landet sofort, weil sie kaum noch Akku hat: in der Zeile sie ist die Spalte hne hellgelb, in der Zeile hat die Spalte Akku" width="560" />

_Quelle: eigene Aufnahme, Kestrel-Projekt, 10.12.2026._

## Wahrscheinlichkeiten, Temperatur und Top-p

<img src="https://thumb.wikimedia.org/wikipedia/commons/thumb/a/a6/Softmax_en.svg/960px-Softmax_en.svg.png" alt="Softmax-Beispiel aus der Bilderkennung: Rohwerte Cat 35.4, Dog 38.1, Horse minus 5.0 werden zu Wahrscheinlichkeiten 0.06, 0.94 und 0.00" width="560" />

_Quelle: Wikimedia Commons, Fschwarzentruber, CC BY 4.0 (https://commons.wikimedia.org/wiki/File:Softmax_en.svg), abgerufen am 10.12.2026. Beispiel aus der Bilderkennung; bei Sprachmodellen stehen rechts alle Tokens des Vokabulars._

Die letzte Schicht liefert für jedes der 50.265 Tokens einen Rohwert (Logit). Softmax macht daraus Prozente. Die Temperatur T teilt die Logits vorher: T = 0,3 vergrößert die Abstände (der Favorit gewinnt fast immer), T = 2 verkleinert sie (fast alles ist gleich wahrscheinlich). Top-p schneidet zusätzlich den langen Schwanz unwahrscheinlicher Tokens ab ([Holtzman et al., arXiv 1904.09751](https://arxiv.org/abs/1904.09751)).

| nächstes Token nach „… beträgt" | Temperatur 1,0 | Temperatur 0,3 |
| --- | --- | --- |
| „ 1" | 4,1 % | 26,0 % |
| „ 2" | 3,9 % | 23,5 % |
| „ etwa" | 3,1 % | 10,7 % |
| „ 4" | 3,0 % | 9,2 % |
| „ ca" | 2,7 % | 6,7 % |

_Gemessen mit `next_token.py` und `dbmdz/german-gpt2` am 10.12.2026._

Das Modell will eine Zahl schreiben, kennt aber die KX-4 nicht. Es setzt die häufigsten Muster fort; jede gezogene Zahl klingt plausibel. So entstehen Halluzinationen, und deshalb ist auch Rechnen unzuverlässig: Ziffern werden als Tokens vorhergesagt, nicht berechnet.

## Reasoning-Modelle und Denk-Tokens

Seit OpenAI o1 (12.09.2024, „designed to spend more time thinking before they respond", [OpenAI](https://openai.com/index/introducing-openai-o1-preview/)) gibt es Modelle, die vor der Antwort Zwischenschritte erzeugen. Die Idee geht auf Chain-of-Thought zurück: erst Schritte, dann Ergebnis ([Wei et al., arXiv 2201.11903](https://arxiv.org/abs/2201.11903)).

| Eigenschaft | Im Kurs mit `openai/gpt-oss-120b` über OpenRouter |
| --- | --- |
| Stufen | `low`, `medium` (Standard), `high`; Denken lässt sich bei GPT-OSS nicht abschalten |
| Einstellung | `extra_body={"reasoning": {"effort": "high"}}` (Zusatzfeld, das OpenRouter auswertet) |
| Abrechnung | Denk-Tokens zählen als Ausgabe-Tokens (0,36 USD je Million), auch wenn sie nicht angezeigt werden |
| Ablesen | `usage.completion_tokens_details.reasoning_tokens` |

_Quellen: [OpenRouter-Modellliste](https://openrouter.ai/api/v1/models), [OpenRouter Reasoning Tokens](https://openrouter.ai/docs/guides/best-practices/reasoning-tokens), abgerufen am 10.12.2026._

| Eigenschaft eines LLM | Folge in der Praxis | Gegenmittel im Kurs |
| --- | --- | --- |
| setzt plausibel fort, auch ohne Wissen | Halluzination (erfundene Werte, Namen, Quellen) | Quellen mitgeben (RAG, Modul 4), „Steht nicht in der Doku" erlauben |
| sagt Ziffern als Tokens voraus | Rechenfehler, gerundete Werte | rechnen im Code (Simulation, Modul 5 und 7) |
| sieht nur das Kontextfenster | Antwort hängt von dem ab, was im Prompt steht | gezielt die richtigen Abschnitte mitschicken |
| zieht zufällig | gleiche Frage, andere Antwort | niedrige Temperatur, Prüfung im Code |

## Typische Fehler

| Symptom | Ursache | Lösung |
| --- | --- | --- |
| `ModuleNotFoundError: No module named 'torch'` | venv nicht aktiv oder Pakete für Lab 1.3 fehlen | `source .venv/bin/activate`; im Projektordner unter Linux ohne GPU zuerst `pip install torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu`, dann `pip install -r requirements-finetune.txt` |
| Temperatur ändert nichts | Logits werden nicht durch `temperature` geteilt | Aufgabe 2 |
| `ValueError: 'sie' is not in list` | Satz in `attention_map.py` geändert, „sie" fehlt oder ist anders zerlegt | Satz mit dem Wort „sie" verwenden |
| `CLOUD_API_KEY fehlt in .env. Key von OpenRouter eintragen.` | Schlüssel fehlt | Schlüssel in `../.env` eintragen oder Fallback nutzen |

## Fazit

- Ein Transformer rechnet für jedes mögliche nächste Token eine Wahrscheinlichkeit; Self-Attention liefert den Bezug, Feed-Forward das gelernte Muster.
- Temperatur und Top-p steuern nur, wie gezogen wird, nicht, was das Modell weiß.
- Reasoning bezahlt Genauigkeit mit Zeit und Ausgabe-Tokens; Grenzwerte und Rechnungen gehören trotzdem in Code.

In der Übung werden Wahrscheinlichkeiten, eine Attention-Heatmap und zwei Reasoning-Stufen sichtbar.

## Übung: Token-Wahrscheinlichkeiten, Attention-Heatmap und Reasoning-Stufen

**Dauer:** ca. 20 Minuten
**Ändert die Kestrel-Projektbasis?** Nein — `next_token.py`, `attention_map.py` und `reasoning.py` stehen für sich.

### Vorbereitung

Im Terminal aus dem Vor-Lab weiterarbeiten (Ordner `playground/`, venv aktiv). In einem neuen Terminal zuerst:

```bash
cd ~/project              # Projektordner; auf dem eigenen Rechner: Ordner project/ der Kursunterlagen
source .venv/bin/activate
cd playground
```

Kopiere den ersten Starter und starte ihn mit Temperatur 0,3. Der erste Start lädt das deutsche GPT-2 (ca. 0,5 GB); danach dauert jeder Lauf auf der CPU etwa 10–25 s, vor allem für das Laden des Modells:

```bash
cp ../starters/m01-l03-next_token.py next_token.py
python next_token.py 0.3
```

Erwartete Ausgabe:

```text
Satz: "Die maximale Startmasse der Drohne beträgt …"  ·  Temperatur 0.3
  4.1%  ' 1'
  3.9%  ' 2'
  3.1%  ' etwa'
  3.0%  ' 4'
  2.7%  ' ca'
```

Die Kopfzeile zeigt Temperatur 0.3, die Prozente gehören aber noch zur Temperatur 1,0: Der Starter liest die Temperatur ein und rechnet sie erst nach Aufgabe 2 mit ein.

### Aufgaben

#### Aufgabe 1: Ohne Temperatur-Argument starten

Starte das Skript ohne Zahl (dann gilt Temperatur 1,0) und vergleiche mit der Vorbereitung:

```bash
python next_token.py
```

Erwartete Ausgabe:

```text
Satz: "Die maximale Startmasse der Drohne beträgt …"  ·  Temperatur 1.0
  4.1%  ' 1'
  3.9%  ' 2'
  3.1%  ' etwa'
  3.0%  ' 4'
  2.7%  ' ca'
```

#### Aufgabe 2: Temperatur einbauen

Ändere in `next_token.py` die Zeile mit `torch.softmax` (`TODO(Aufgabe 2)`): Teile die Logits durch `temperature`, bevor der Softmax sie in Prozente umrechnet. Starte erneut mit 0,3:

```bash
python next_token.py 0.3
```

Erwartete Ausgabe:

```text
Satz: "Die maximale Startmasse der Drohne beträgt …"  ·  Temperatur 0.3
 26.0%  ' 1'
 23.5%  ' 2'
 10.7%  ' etwa'
  9.2%  ' 4'
  6.7%  ' ca'
```

#### Aufgabe 3: Attention-Heatmap erzeugen

Kopiere den zweiten Starter (vollständig, ohne Lücke), starte ihn und öffne danach `attention.png` im Editor:

```bash
cp ../starters/m01-l03-attention_map.py attention_map.py
python attention_map.py
```

Erwartete Ausgabe:

```text
Aufmerksamkeit von "sie" auf: hne (96%), Die (2%), Dro (1%)
Tokens: Die · Dro · hne · landet · sofort · , · weil · sie · kaum · noch · Akku · hat · .
Heatmap gespeichert: attention.png
```

#### Aufgabe 4: Reasoning-Stufen vergleichen

Kopiere den dritten Starter und starte ihn. Er stellt dem Reasoning-Modell eine Rechenaufgabe zur Flugzeit mit der Stufe `low`:

```bash
cp ../starters/m01-l03-reasoning.py reasoning.py
python reasoning.py
```

Beispielausgabe (aufgezeichnet; Wortlaut und Werte variieren je Modell und Lauf):

```text
== Stufe low: 1.7 s · 68 Ausgabe-Tokens, davon 60 Denk-Tokens
Etwa 20 Minuten und rund 14 km. 

Richtig: 288 Wh / 863 W = 0,3337 h = 20,02 min = 1201 s; 1201 s × 12 m/s = 14 412 m ≈ 14,4 km
```

Ergänze in der Liste `for effort in ["low"]` die Stufe `"high"` (`TODO(Aufgabe 4)`) und starte erneut:

```bash
python reasoning.py
```

Beispielausgabe (aufgezeichnet; Wortlaut und Werte variieren je Modell und Lauf):

```text
== Stufe low: 1.6 s · 68 Ausgabe-Tokens, davon 60 Denk-Tokens
Etwa 20 Minuten und rund 14 km. 

== Stufe high: 6.3 s · 637 Ausgabe-Tokens, davon 600 Denk-Tokens
Flugzeit: 288 Wh / 863 W = 0,3337 h = 20,0 min.
Strecke: 20,0 min = 1201 s; 1201 s × 12 m/s = 14 412 m ≈ 14,4 km.
Ergebnis: 20,0 Minuten, 14,4 km. 

Richtig: 288 Wh / 863 W = 0,3337 h = 20,02 min = 1201 s; 1201 s × 12 m/s = 14 412 m ≈ 14,4 km
```

### Checkpoint

- Ohne Temperatur-Code sind die Prozente bei 0,3 und 1,0 gleich; mit Temperatur-Code liegt `' 1'` bei 0,3 über 25 %.
- `attention.png` liegt im Arbeitsordner; die Zeile „sie" hat ihren hellsten Wert in der Spalte „hne".
- `reasoning.py` zeigt zwei Stufen; `high` verbraucht ein Vielfaches an Denk-Tokens und Zeit.

### Abschlusskriterien

- `next_token.py` teilt die Logits durch die Temperatur.
- `reasoning.py` vergleicht `low` und `high`; `attention.png` ist erzeugt.

### Erweiterung

Starte `next_token.py` mit einer hohen Temperatur und vergleiche die Prozente mit Aufgabe 2:

```bash
python next_token.py 2.0
```

Erwartete Ausgabe:

```text
Satz: "Die maximale Startmasse der Drohne beträgt …"  ·  Temperatur 2.0
  0.8%  ' 1'
  0.8%  ' 2'
  0.7%  ' etwa'
  0.7%  ' 4'
  0.6%  ' ca'
```

### Fallback

- GPT-2 nicht ladbar (kein Netz, Modell nicht im Cache): Die erwarteten Ausgaben und die Heatmap oben stammen aus echten Läufen; Aufgabe 1 bis 3 daran nachvollziehen.
- Kein Netz, Modell aber schon geladen: Jeder Lauf wartet erst bis zu einer Minute auf Hugging Face und rechnet dann aus dem Zwischenspeicher. Ohne Wartezeit: `HF_HUB_OFFLINE=1 python next_token.py 0.3` (gilt auch für `attention_map.py`).
- Kein Cloud-Zugang für Aufgabe 4: Den Replay-Server in einem zweiten Terminal starten (wie im Fallback von Lab 1.1; Terminal offen lassen):

  ```bash
  cd ~/project              # Projektordner; auf dem eigenen Rechner: Ordner project/ der Kursunterlagen
  source .venv/bin/activate
  cd playground
  python -m kestrel.replay.server
  ```

  Dann im ersten Terminal im Arbeitsordner ausführen:

  ```bash
  CLOUD_BASE_URL=http://127.0.0.1:11500/v1 CLOUD_API_KEY=replay python reasoning.py
  ```

- Fertiger Stand: `../examples/m01-llm-basics/next_token.py`, `attention_map.py`, `reasoning.py`.

## Lösung

### Aufgabe 1: Ohne Temperatur-Argument starten

<details>
<summary>Lösung Aufgabe 1</summary>

Die Prozente bei Temperatur 1,0 und 0,3 sind identisch: Der Starter liest `temperature` zwar ein und gibt sie aus, verwendet sie aber noch nicht in der Rechnung. Die fünf Favoriten decken zusammen nur knapp 17 % ab; die übrigen gut 83 % verteilen sich auf zehntausende andere Tokens.

</details>

### Aufgabe 2: Temperatur einbauen

<details>
<summary>Lösung Aufgabe 2</summary>

```python
probs = torch.softmax(logits / temperature, dim=-1)  # Temperatur skaliert, Softmax macht Prozente
```

Die Zeile mit `TODO(Aufgabe 2)` kann entfallen. Bei 0,3 steigt `' 1'` von 4,1 % auf 26,0 %, die fünf Favoriten zusammen auf rund 76 %: Das Modell würde fast immer eine dieser Fortsetzungen wählen. Die Reihenfolge bleibt gleich, denn die Temperatur ändert nur die Abstände.

</details>

### Aufgabe 3: Attention-Heatmap erzeugen

<details>
<summary>Lösung Aufgabe 3</summary>

Kein Code nötig. Der Starter lädt das Modell mit `output_attentions=True`, nimmt Schicht 6, Kopf 5 (gezählt ab 0: `LAYER, HEAD = 5, 4`) und zeichnet die Matrix. Das Ergebnis entspricht dem Bild im Theorieteil: „sie" schaut zu 96 % auf „hne", also auf „Drohne"; „hat" schaut auf „Akku". Andere Köpfe zeigen andere Muster; dieser hat sich auf Bezüge spezialisiert.

</details>

### Aufgabe 4: Reasoning-Stufen vergleichen

<details>
<summary>Lösung Aufgabe 4</summary>

```python
for effort in ["low", "high"]:
```

Im aufgezeichneten Beispiel liefert `low` gerundete Werte ohne Rechenweg, `high` den Rechenweg mit 20,0 min und 14,4 km, braucht dafür aber rund zehnmal so viele Ausgabe-Tokens und knapp viermal so lange; live schwanken die Zahlen je Lauf. Kosten bei 0,36 USD je Million Ausgabe-Tokens, mit den aufgezeichneten Werten: 637 Tokens ≈ 0,0002 USD je Anfrage, bei 100.000 Anfragen rund 23 USD statt 2,50 USD. Das Modell rundet die Flugzeit auf 20,0 min, rechnet aber mit 1201 s (= 20,02 min) weiter; die Prüfzeile „Richtig: …“ zeigt beide Werte. Richtig ist das Ergebnis trotzdem nur wahrscheinlich; eine feste Formel im Code rechnet immer richtig.

</details>

### Erweiterung

<details>
<summary>Lösung Erweiterung</summary>

Bei Temperatur 2,0 fallen alle Favoriten unter 1 %: Die Verteilung ist fast flach, das Modell würde häufig seltene, unpassende Tokens ziehen. Hohe Temperaturen taugen höchstens für Ideensammlungen, nie für Werte.

</details>

## Spickzettel Modul 1

### Befehle

| Befehl | Wirkung |
| --- | --- |
| `cd ~/project` · `source .venv/bin/activate` · `cd playground` | Startzeilen in jedem neuen Terminal (eigener Rechner: Ordner `project/` der Kursunterlagen) |
| `cp ../starters/m01-l01-hello_llm.py hello_llm.py` | Starter eines Labs in den Arbeitsordner kopieren |
| `python hello_llm.py` | Frage aus dem Skript an den Endpunkt aus `config.yaml` schicken |
| `python hello_llm.py "Frage"` | eigene Frage schicken |
| `LOCAL_MODEL=gemma3:1b python hello_llm.py` | anderes lokales Modell nur für diesen Aufruf |
| `ollama pull granite4:micro` | Modell für Ollama herunterladen |
| `python tokens.py` | Sätze mit den Tokenizern von GPT-OSS, Granite 4 und Gemma 3 zerlegen |
| `python tokens.py \| grep Wind` | nur Zeilen mit „Wind" anzeigen |
| `python embeddings.py` | Ähnlichkeitsmatrix aus lokalen Embeddings ausgeben |
| `python next_token.py 0.3` | fünf wahrscheinlichste nächste Tokens bei Temperatur 0,3 |
| `python attention_map.py` | Attention-Heatmap `attention.png` erzeugen |
| `python reasoning.py` | Reasoning-Stufen vergleichen (Zeit, Denk-Tokens) |
| `python -m kestrel.replay.server` | Replay-Server ohne Netz und Schlüssel starten (venv aktiv, Port 11500, Terminal offen lassen) |

### Einstellungen und Code

| Stelle | Wirkung |
| --- | --- |
| `config.yaml`: `endpoint: local` / `cloud` | Ollama auf dem eigenen Rechner oder OpenRouter |
| `config.yaml`: `temperature: 0.2` | wenig Zufall; `1.0` = mehr Abwechslung |
| `../.env`: `CLOUD_API_KEY=…` | Schlüssel für OpenRouter, nie teilen |
| `OpenAI(base_url=…, api_key=…)` | Client für jede OpenAI-kompatible API |
| `response.choices[0].message.content` | Antworttext |
| `response.usage.prompt_tokens`, `.completion_tokens` | Eingabe- und Ausgabe-Tokens |
| `torch.softmax(logits / temperature, dim=-1)` | Rohwerte mit Temperatur in Prozente umrechnen |
| `extra_body={"reasoning": {"effort": "high"}}` | Reasoning-Stufe bei OpenRouter setzen |
| `extra_body={"provider": {"data_collection": "deny"}}` | nur OpenRouter-Anbieter ohne Speicherung und Training |

### Begriffe Transformer

| Begriff | Bedeutung |
| --- | --- |
| Token | Textstück, meist ein Wortteil; Abrechnungs- und Recheneinheit |
| Tokenizer, BPE | zerlegt Text in Tokens; Vokabular aus häufigen Zeichenfolgen |
| Kontextfenster | höchste Zahl an Tokens, die das Modell auf einmal sieht |
| Embedding | Vektor, der die Bedeutung eines Tokens oder Textes beschreibt |
| Kosinus-Ähnlichkeit | Richtungsvergleich zweier Vektoren, 1 = gleich |
| Self-Attention | jedes Token gewichtet die vorherigen und übernimmt deren Information |
| Aufmerksamkeitskopf | eine von mehreren parallelen Attention-Rechnungen je Schicht |
| Feed-Forward-Netz | verarbeitet jedes Token einzeln mit gelernten Mustern; größter Parameteranteil |
| Logits, Softmax | Rohwerte je Token, in Prozente umgerechnet |
| Temperatur, Top-p | formen die Verteilung, aus der das nächste Token gezogen wird |
| Reasoning, Denk-Tokens | Zwischenschritte vor der Antwort; kosten Zeit und Ausgabe-Tokens |
| Halluzination | plausible, aber falsche Fortsetzung |
