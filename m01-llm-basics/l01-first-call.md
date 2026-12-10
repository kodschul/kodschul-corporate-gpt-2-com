# Lab 1.1: Erster API-Aufruf an lokale und Cloud-Modelle

**Leitfragen:**

<details>
<summary>Was passiert technisch zwischen dem Absenden einer Frage im internen Chat und der Antwort?</summary>

Das Chatfenster schickt Systemprompt (feste Regeln, die vor jeder Frage mitgeschickt werden), bisherigen Verlauf und Frage als Anfrage über das Netz an einen Modellserver. Das Modell erzeugt die Antwort Stück für Stück (je ein Token, meist ein Wortteil), der Server schickt Text und Tokenverbrauch zurück.

</details>

<details>
<summary>Warum liefert dieselbe Frage zweimal gestellt oft zwei verschiedene Antworten?</summary>

Das Modell berechnet für jedes mögliche nächste Textstück eine Wahrscheinlichkeit und zieht daraus. Die Einstellung Temperatur legt fest, wie stark gewürfelt wird; bei 0 kommt fast immer dasselbe heraus.

</details>

<details>
<summary>Welche Aufgaben aus dem eigenen Alltag gehören nicht in ein Chatfenster, und warum?</summary>

Alles, was sich wiederholt (500 Prüfberichte), was ein Programm weiterverarbeiten muss (Zahlen, Tabellen) und was vertraulich ist. Dafür ruft ein eigenes Programm das Modell über die API (Programmierschnittstelle) auf, mit festen Regeln und auf Wunsch mit einem lokalen Modell.

</details>

- Ein Sprachmodell setzt Text fort: Es sagt das nächste Textstück voraus, immer wieder, bis die Antwort fertig ist.
- Lokales Modell (Ollama) und Cloud (OpenRouter) sprechen dieselbe Schnittstelle. Ein Skript wechselt nur über Adresse, Modellname und Schlüssel; `endpoint` in `config.yaml` wählt die Kombination.

## Begriffe

| Begriff | Bedeutung |
| --- | --- |
| Sprachmodell (LLM) | Large Language Model: Programm, das Text fortsetzt; im Kern eine Rechenvorschrift mit Milliarden gelernter Zahlen |
| Parameter | die gelernten Zahlen (Gewichte) im Modell; „3B" heißt 3 Milliarden Parameter |
| Token | Textstück, mit dem ein Modell rechnet, meist ein Wortteil; „Startmasse" zerfällt bei GPT-OSS in drei Tokens `Start · mas · se` (Lab 1.2) |
| Prompt | gesamter Text, den das Modell als Eingabe bekommt |
| Systemprompt | fester Teil des Prompts mit Rolle und Regeln („Du bist KestrelGPT …"); steht vor der Frage |
| API | Programmierschnittstelle: ein Programm schickt eine Anfrage an eine Adresse und bekommt strukturierte Daten zurück, hier über HTTP (Protokoll des Webs) im Format JSON (Text mit Feldern wie `{"model": "granite4:micro"}`) |
| OpenAI-kompatible API | Aufbau der Anfrage wie bei OpenAI (`/v1/chat/completions`, Felder `model`, `messages`); von Ollama, vLLM und OpenRouter übernommen |
| Endpunkt | im Kurs ein Name für eine Kombination aus Adresse und Modell, z. B. `local` oder `cloud` |
| Ollama | Programm, das Open-Weight-Modelle auf dem eigenen Rechner lädt und unter `http://localhost:11434` per API anbietet (`localhost` = der eigene Rechner) |
| vLLM | Open-Source-Server für Sprachmodelle auf Servern mit Grafikkarten (GPU), gleiche API unter Port 8000 |
| OpenRouter | Cloud-Dienst mit einem Konto und einem Schlüssel für viele Modellanbieter, gleiche API |
| Open-Weight-Modell | Modell, dessen Parameter zum Herunterladen freigegeben sind; kann auf eigener Hardware laufen oder bei einem Anbieter in der Cloud (z. B. Mistral Small 4 über OpenRouter). Gegenteil: geschlossenes Modell, dessen Parameter beim Hersteller bleiben (z. B. GPT-5 mini von OpenAI) |
| API-Key | geheimer Schlüssel, der eine Anfrage einem Konto zuordnet; im Kurs `CLOUD_API_KEY` |
| Temperatur | Zahl von 0 bis etwa 2: 0 = möglichst gleiche Antworten, 1 = mehr Abwechslung (Mechanismus in Lab 1.3) |
| `.env` | Textdatei im Projektordner mit Adressen, Modellnamen und Schlüssel; wird nie geteilt |
| `config.yaml` | Einstellungen im Arbeitsordner im YAML-Format (Textdatei mit Zeilen `schlüssel: wert`): Endpunkt, Temperatur, Systemprompt |
| venv | virtuelle Python-Umgebung: eigene Paketsammlung nur für dieses Projekt |
| Port | Nummer, unter der ein Programm auf einem Rechner erreichbar ist, z. B. `11434` für Ollama |
| Client | Programm, das Anfragen an einen Server schickt und die Antwort anzeigt oder weiterverarbeitet |
| VM | virtuelle Maschine: ein Rechner als Software, z. B. die Schulungsumgebung |

## Sprachmodelle auf einen Blick

<img src="https://thumb.wikimedia.org/wikipedia/commons/thumb/2/28/Ollama-running-llama3-in-linux.png/960px-Ollama-running-llama3-in-linux.png" alt="Terminal unter Linux: ollama run llama3, darunter eine Frage und die nummerierte Antwort des lokalen Modells, am Ende die Eingabezeile Send a message" width="640" />

_Ein Sprachmodell im Terminal: Frage eintippen, das Modell schreibt die Antwort Stück für Stück. Quelle: Wikimedia Commons, MGeog2022, CC BY 4.0 (https://commons.wikimedia.org/wiki/File:Ollama-running-llama3-in-linux.png), abgerufen am 10.12.2026._

Ein Sprachmodell bekommt Text und berechnet, welches Textstück am wahrscheinlichsten folgt; es hängt eines an und wiederholt das, bis die Antwort fertig ist. OpenAI beschrieb das Trainingsziel 2019 so: „predict the next word, given all of the previous words within some text" ([OpenAI, 14.02.2019](https://openai.com/index/better-language-models/)). Vergleich: die Wortvorschläge der Smartphone-Tastatur, nur mit Milliarden Parametern und trainiert auf riesigen Textmengen (GPT-2 im Jahr 2019: 8 Mio. Webseiten, ca. 40 GB Text).

| Datum | Station | Quelle |
| --- | --- | --- |
| 12.06.2017 | Transformer: neuer Bauplan für Sprachmodelle („Attention Is All You Need", Aufbau in Lab 1.3) | [arXiv 1706.03762](https://arxiv.org/abs/1706.03762) |
| 28.05.2020 | GPT-3 zeigt: ein großes Modell löst neue Aufgaben aus wenigen Beispielen im Prompt | [arXiv 2005.14165](https://arxiv.org/abs/2005.14165) |
| 30.11.2022 | ChatGPT macht Sprachmodelle als Chatfenster für alle nutzbar | [OpenAI](https://openai.com/index/chatgpt/) |
| 24.02.2023, 18.07.2023 | LLaMA (nur Forschung) und Llama 2 (auch kommerziell): erste große Open-Weight-Welle | [Meta LLaMA](https://ai.meta.com/blog/large-language-model-llama-meta-ai/), [Meta Llama 2](https://ai.meta.com/blog/llama-2/) |
| 12.09.2024 | OpenAI o1: erstes breit bekanntes Reasoning-Modell, „denkt" vor der Antwort in Zwischenschritten (Lab 1.3) | [OpenAI](https://openai.com/index/introducing-openai-o1-preview/) |
| 05.08.2025 | GPT-OSS: OpenAI veröffentlicht Open-Weight-Modelle unter Apache 2.0, einer freien Lizenz (Lab 2.1) | [OpenAI](https://openai.com/index/introducing-gpt-oss/) |

Stand heute: Allein der Katalog von OpenRouter listet 475 Textmodelle ([Modellliste](https://openrouter.ai/api/v1/models), abgerufen am 10.12.2026), darunter geschlossene Modelle von OpenAI, Anthropic und Google (Parameter bleiben beim Hersteller) sowie Open-Weight-Familien wie Mistral Small 4 (Mistral), GPT-OSS (OpenAI), Granite 4 (IBM, 02.10.2025, [IBM](https://www.ibm.com/new/announcements/ibm-granite-4-0-hyper-efficient-high-performance-hybrid-models)) und Gemma 3 (Google, 12.03.2025, [Google](https://blog.google/technology/developers/gemma-3/)). Im Unternehmen („Corporate GPT") wird ein Modell in vier Stufen eingesetzt, die der Kurs alle aufbaut: Chat (Frage und Antwort, dieses Lab), RAG (Antworten aus Firmendokumenten mit Quelle, Modul 4), Tools (Modell schlägt den Aufruf einer Funktion vor, Modul 7) und Agent (Modell plant mehrere Schritte selbst, Modul 3); Beispiele und Quellen in der Vertiefung am Ende des Labs.

## Aufbau eines API-Aufrufs

<img src="https://files.ollama.com/ollama-app-screenshot.png" alt="Ollama-Desktop-App unter macOS: leeres Chatfenster mit Lama-Logo, Eingabefeld und Modellauswahl gemma3:27b" width="480" />

_Quelle: Ollama, Blog „Ollama's new app" (https://ollama.com/blog/new-app), abgerufen am 10.12.2026._

| | Chatfenster | API aus einem Programm |
| --- | --- | --- |
| Wer schickt die Anfrage | Mensch tippt | Skript, z. B. `hello_llm.py` |
| Wiederholbar | von Hand | beliebig oft, gleiche Einstellungen |
| Ergebnis | Text am Bildschirm | Text, Tokenzahlen, Laufzeit als Daten |
| Systemprompt, Temperatur | vom Anbieter festgelegt | im eigenen Code |

Eine Anfrage an die OpenAI-kompatible API ist ein JSON-Objekt mit Modellname, Nachrichtenliste und Optionen; jede Nachricht hat eine Rolle (`system` = Regeln, `user` = Frage, `assistant` = Antwort des Modells). Das Bild zeigt denselben Aufruf mit `curl` (Kommandozeilenprogramm für HTTP-Anfragen) an Ollama:

<img src="https://ollama.com/public/blog/openai.png" alt="Ollama-Lama am Laptop neben einem curl-Aufruf an http://localhost:11434/v1/chat/completions mit JSON-Feldern model und messages" width="640" />

_Quelle: Ollama, Blog „OpenAI compatibility" (https://ollama.com/blog/openai-compatibility), abgerufen am 10.12.2026._

Echte Antwort von Ollama (`granite4:micro`, Systemprompt aus `config.yaml`, Frage „Wofür steht die Abkürzung KX-4?", um drei technische Felder gekürzt):

```json
{
    "id": "chatcmpl-A3M5NSV73ZEIKWPUWMFK6SAZXP",
    "object": "chat.completion",
    "model": "granite4:micro",
    "choices": [
        {
            "index": 0,
            "message": {
                "role": "assistant",
                "content": "KX-4 steht für die Vermessungsdrohne, die von Kestrel Technology entwickelt wurde. Diese Drohne ist speziell für die Präzisionsvermessung und Kartierung von Geländen und Gebäuden konzipiert."
            },
            "finish_reason": "stop"
        }
    ],
    "usage": {
        "prompt_tokens": 67,
        "completion_tokens": 57,
        "total_tokens": 124
    }
}
```

Wichtig sind drei Felder: `choices[0].message.content` (die Antwort), `usage.prompt_tokens` (Eingabe-Tokens) und `usage.completion_tokens` (Ausgabe-Tokens); der Rest kann vorerst ignoriert werden. Die Firma „Kestrel Technology" hat das Modell erfunden: Es kennt die KX-4 nicht und setzt den Text trotzdem plausibel fort.

## Ollama und OpenRouter im Kurs

```mermaid
flowchart LR
  S["hello_llm.py<br/>config.yaml: endpoint"] -->|"endpoint: local<br/>BASE_URL http://localhost:11434/v1"| O["Ollama auf dem eigenen Rechner"]
  O --> G["granite4:micro<br/>3B, 2,1 GB"]
  S -->|"endpoint: cloud<br/>BASE_URL https://openrouter.ai/api/v1<br/>+ CLOUD_API_KEY"| R["OpenRouter"]
  R --> P["Anbieter, der das Modell betreibt"]
  P --> M["mistralai/mistral-small-2603"]
```

- **Ollama** lädt ein Modell einmal herunter (`ollama pull granite4:micro`) und beantwortet Anfragen auf dem eigenen Rechner; Daten verlassen das Gerät nicht. Ollama prüft keinen Schlüssel ([Ollama-Doku](https://docs.ollama.com/api/openai-compatibility), abgerufen am 10.12.2026).
- **OpenRouter** steht vor vielen Modellanbietern: ein Konto, ein Schlüssel, ein Katalog. Je Anfrage wählt OpenRouter einen Anbieter, der das Modell betreibt, und weicht bei Ausfall auf einen anderen aus ([FAQ](https://openrouter.ai/docs/faq), abgerufen am 10.12.2026). Abgerechnet wird je Million Tokens, z. B. Mistral Small 4 (Open-Weight-Modell des französischen Herstellers Mistral, im Kurs als Arbeitsmodell über OpenRouter in der Cloud genutzt) mit 0,15 USD Eingabe und 0,60 USD Ausgabe ([Modellliste](https://openrouter.ai/api/v1/models), 10.12.2026).
- **Datenschutz bei OpenRouter:** OpenRouter speichert Prompts und Antworten nur nach ausdrücklicher Zustimmung im Konto (Opt-in), Metadaten wie Tokenzahlen immer. Jeder Anbieter dahinter hat eigene Regeln. Die Einstellung `provider.data_collection: "deny"` (je Anfrage oder im Konto) schickt nur an Anbieter, die nichts speichern oder zum Training nutzen; `provider.zdr: true` erzwingt „Zero Data Retention" (keine Speicherung nach der Verarbeitung) ([Data Collection](https://openrouter.ai/docs/guides/privacy/data-collection), [Provider Logging](https://openrouter.ai/docs/guides/privacy/provider-logging), abgerufen am 10.12.2026). Routing nur innerhalb der EU gibt es erst im Business- und Enterprise-Plan ([API-Überblick](https://openrouter.ai/docs/api/reference/overview), abgerufen am 10.12.2026).

<img src="https://thumb.wikimedia.org/wikipedia/commons/thumb/1/18/OpenRouter_usage_by_model_provider.png/500px-OpenRouter_usage_by_model_provider.png" alt="Tortendiagramm OpenRouter Usage by Model Provider: DeepSeek 16,9 %, Google 10,2 %, OpenAI 9,9 %, Anthropic 9,9 %, Tencent 9,0 %, Z-Ai 7,3 %, Xiaomi 7,1 %, Other 29,6 %" width="400" />

_Quelle: Wikimedia Commons, FoxTPNL, CC BY-SA 4.0, Daten OpenRouter (https://commons.wikimedia.org/wiki/File:OpenRouter_usage_by_model_provider.png), abgerufen am 10.12.2026._

`hello_llm.py` liest `config.yaml` (welcher Endpunkt) und `../.env` (Adresse, Modell, Schlüssel). Der Kern sind diese Zeilen:

```python
client = OpenAI(base_url=base_url, api_key=api_key)    # lokal oder Cloud: nur Adresse und Schlüssel ändern sich
response = client.chat.completions.create(
    model=model,                                        # z. B. granite4:micro oder mistralai/mistral-small-2603
    messages=[
        {"role": "system", "content": config["system_prompt"]},  # Rolle und Regeln
        {"role": "user", "content": question},                    # die eigentliche Frage
    ],
    temperature=config["temperature"],
    extra_body=extra,  # Cloud: {"provider": {"data_collection": "deny"}}, lokal: None
)
print(response.choices[0].message.content)              # die Antwort
```

`extra_body` hängt Zusatzfelder an die Anfrage an. Bei `endpoint: cloud` schickt das Skript so die Datenschutz-Einstellung `data_collection: "deny"` an OpenRouter, lokal nichts.

## Typische Fehler

| Symptom | Ursache | Lösung |
| --- | --- | --- |
| `CLOUD_API_KEY fehlt in .env. Key eintragen oder in config.yaml 'endpoint: local' setzen.` | Schlüssel fehlt in `../.env` | Schlüssel eintragen oder `endpoint: local` |
| `Connection refused` bei `localhost:11434` | Ollama läuft nicht | `ollama serve` bzw. unter macOS `brew services start ollama` (Homebrew `brew`: Paketverwaltung unter macOS) |
| `model "granite4:micro" not found` | Modell nicht geladen | `ollama pull granite4:micro` |
| `FileNotFoundError: … 'config.yaml'` | Skript nicht in `playground/` gestartet | `cd ~/project/playground` (eigener Rechner: Ordner `project/playground` der Kursunterlagen) |
| `ModuleNotFoundError: No module named 'openai'` | venv nicht aktiv | im Projektordner `source .venv/bin/activate` |
| erste lokale Antwort braucht 10–40 s | Modell wird erst in den Speicher geladen, CPU rechnet | zweiten Lauf abwarten |

## Fazit

- Ein Sprachmodell setzt Text fort; was es nicht weiß, ergänzt es plausibel (siehe „Kestrel Technology").
- Lokal und Cloud unterscheiden sich im Code nur durch Adresse, Modellname und Schlüssel.
- Die API liefert neben der Antwort den Tokenverbrauch; danach rechnen Cloud-Anbieter ab.

In der Übung spricht dasselbe Skript erst das lokale Modell und dann die Cloud an.

## Übung: hello_llm.py lokal und in der Cloud

**Dauer:** ca. 15 Minuten
**Ändert die Kestrel-Projektbasis?** Ja — `config.yaml` und `hello_llm.py` liegen danach im Arbeitsordner; `config.yaml` nutzen die weiteren Labs.

### Vorbereitung

Alle Labs arbeiten im Projektordner: in der Schulungs-VM `~/project`, auf dem eigenen Rechner der Ordner `project/` der heruntergeladenen Kursunterlagen. Darin liegen die Python-Umgebung `.venv/`, die Einstellungen `.env` (mit `CLOUD_API_KEY`, sonst [Setup](../00-setup-and-installation.md)), die Startdateien `starters/`, die fertigen Stände `examples/` und der Arbeitsordner `playground/`.

Öffne ein Terminal (Bash), aktiviere die Python-Umgebung, wechsle in den Arbeitsordner und kopiere die zwei Starter. Die ersten drei Zeilen sind in jedem neuen Terminal dieselben:

```bash
cd ~/project              # Projektordner; auf dem eigenen Rechner: Ordner project/ der Kursunterlagen
source .venv/bin/activate
cd playground
cp ../starters/m01-l01-config.yaml config.yaml
cp ../starters/m01-l01-hello_llm.py hello_llm.py
python hello_llm.py
```

Erwartete Ausgabe (Beispiel, Text variiert je Modell, Laufzeit je Rechner):

```text
Endpunkt: local · Modell: granite4:micro · Temperatur: 0.2
Eine Vermessungsdrohne ist eine spezialisierte Drohne, die für die präzise Erfassung und Kartierung von Geländen, Gebäuden oder Objekten im Luft- oder Bodenbereich entwickelt wurde. Sie nutzt verschiedene Sensoren und Technologien, um detaillierte 3D-Modelle und topografische Daten zu sammeln.
Laufzeit: 10.7 s · Tokens: TODO(Aufgabe 3)
```

### Aufgaben

#### Aufgabe 1: Eigene Frage an das lokale Modell

Stelle dem lokalen Modell eine Frage als Argument in Anführungszeichen:

```bash
python hello_llm.py "Was ist ein Token?"
```

Erwartete Ausgabe (Beispiel, variiert je Modell):

```text
Endpunkt: local · Modell: granite4:micro · Temperatur: 0.2
Ein Token ist ein digitales Zeichen oder Symbol, das eine bestimmte Information, Rechte oder Berechtigungen darstellt. Tokens werden häufig in der Blockchain-Technologie verwendet, um digitale Vermögenswerte, Zugang zu Diensten oder Abkommen zwischen verschiedenen Parteien zu repräsentieren. Sie können durch einen Prozess namens "minting" oder "burning" erzeugt oder vernichtet werden. Tokens können sowohl auf einer Blockchain als auch in anderen Systemen wie Tokenized Assets oder Virtual Currency verwendet werden.
Laufzeit: 21.7 s · Tokens: TODO(Aufgabe 3)
```

#### Aufgabe 2: Auf die Cloud umschalten

Setze in `config.yaml` den Endpunkt auf die Cloud (`TODO(Aufgabe 2)`) und starte das Skript erneut:

```bash
python hello_llm.py
```

Beispielausgabe (aufgezeichnet; Wortlaut und Werte variieren je Modell und Lauf):

```text
Endpunkt: cloud · Modell: mistralai/mistral-small-2603 · Temperatur: 0.2
Eine Vermessungsdrohne fliegt eine geplante Route über ein Gelände oder Bauwerk und nimmt dabei mit Kamera oder Sensoren georeferenzierte Daten auf. Aus diesen Daten entstehen zum Beispiel Geländemodelle, Orthofotos oder Inspektionsberichte.
Laufzeit: 1.7 s · Tokens: TODO(Aufgabe 3)
```

#### Aufgabe 3: Tokenverbrauch ausgeben

Ersetze in `hello_llm.py` die letzte Zeile (`TODO(Aufgabe 3)`): Gib `response.usage.prompt_tokens` (Eingabe), `response.usage.completion_tokens` (Ausgabe) und `seconds` aus. Starte das Skript:

```bash
python hello_llm.py
```

Beispielausgabe (aufgezeichnet; Wortlaut und Werte variieren je Modell und Lauf):

```text
Endpunkt: cloud · Modell: mistralai/mistral-small-2603 · Temperatur: 0.2
Eine Vermessungsdrohne fliegt eine geplante Route über ein Gelände oder Bauwerk und nimmt dabei mit Kamera oder Sensoren georeferenzierte Daten auf. Aus diesen Daten entstehen zum Beispiel Geländemodelle, Orthofotos oder Inspektionsberichte.
Tokens: 48 Eingabe + 61 Ausgabe · 1.6 s
```

#### Aufgabe 4: Temperatur erhöhen

Setze in `config.yaml` `temperature: 1.0` und starte das Skript zweimal hintereinander:

```bash
python hello_llm.py
python hello_llm.py
```

Beispielausgabe des ersten Laufs (aufgezeichnet; Wortlaut und Werte variieren je Modell und Lauf, live formuliert der zweite Lauf anders):

```text
Endpunkt: cloud · Modell: mistralai/mistral-small-2603 · Temperatur: 1.0
Eine Vermessungsdrohne ist ein fliegendes Messinstrument: Sie überfliegt Baufelder, Deiche oder Dächer und sammelt hunderte präzise verortete Bilder. Software setzt daraus ein genaues 3D-Modell oder eine Karte zusammen, oft auf wenige Zentimeter genau.
Tokens: 48 Eingabe + 64 Ausgabe · 1.7 s
```

Setze danach `temperature: 0.2` zurück.

### Checkpoint

- Der lokale Lauf zeigt `Endpunkt: local · Modell: granite4:micro`, der Cloud-Lauf `Endpunkt: cloud · Modell: mistralai/mistral-small-2603`.
- Die letzte Zeile zeigt `Tokens: <Zahl> Eingabe + <Zahl> Ausgabe · <Sekunden> s`.
- Bei `temperature: 1.0` unterscheiden sich zwei Live-Läufe im Wortlaut.

### Abschlusskriterien

- `config.yaml` und `hello_llm.py` liegen in `playground/`; `hello_llm.py` gibt den Tokenverbrauch aus.
- Zwischen lokal und Cloud wurde nur `endpoint` in `config.yaml` geändert, nicht der Code.
- `config.yaml` steht wieder auf `endpoint: cloud`, `temperature: 0.2` und `auf Deutsch.`.

### Erweiterung

#### Erweiterung 1: Systemprompt ändern

Setze in `config.yaml` `endpoint: local` und starte das Skript einmal mit dem deutschen Systemprompt. Die Zahl der Eingabe-Tokens ist der Vergleichswert:

```bash
python hello_llm.py
```

Erwartete letzte Zeile (Beispiel; Ausgabe-Tokens und Sekunden variieren):

```text
Tokens: 72 Eingabe + 79 Ausgabe · 15.2 s
```

Ersetze jetzt im Systemprompt `auf Deutsch.` durch `auf Englisch.` und starte erneut:

```bash
python hello_llm.py
```

Erwartete Ausgabe (Beispiel, variiert je Lauf; das kleine Modell antwortet mal auf Englisch, mal weiter auf Deutsch):

```text
Endpunkt: local · Modell: granite4:micro · Temperatur: 0.2
Aerial triangulation: Aerial triangulation is a technique used in photogrammetry to determine the position and orientation of a camera based on the overlap and relative positions of overlapping photographs. This process is crucial for creating accurate maps and 3D models from aerial imagery.
…
Tokens: 73 Eingabe + 122 Ausgabe · 23.1 s
```

Setze danach `auf Deutsch.` und `endpoint: cloud` zurück; die weiteren Labs gehen von diesem Stand aus.

Prüfpunkt: Die Eingabe-Tokens steigen von 72 auf 73, weil der Systemprompt mitgezählt wird; die Antwortsprache wechselt nicht zuverlässig.

#### Erweiterung 2: Anderes lokales Modell

Setze `endpoint: local` und tausche nur den Modellnamen, ohne eine Datei zu ändern (eine Variable vor dem Befehl gilt nur für diesen einen Aufruf):

```bash
LOCAL_MODEL=gemma3:1b python hello_llm.py
```

Erwartete Ausgabe (Beispiel, variiert je Modell):

```text
Endpunkt: local · Modell: gemma3:1b · Temperatur: 0.2
Die Vermessungsdrohne KX-4 wird verwendet, um hochauflösende 3D-Bilder und Daten von Landschaften und Oberflächen zu erfassen, die dann für die Erstellung von Karten, Modelle und GIS-Daten verwendet werden. Sie ermöglicht präzise und schnelle Datenerfassung in Bereichen, die schwer zugänglich sind.
Tokens: 65 Eingabe + 73 Ausgabe · 13.0 s
```

Setze danach `endpoint: cloud` zurück.

### Fallback

- Cloud nicht erreichbar: mit `endpoint: local` weiterarbeiten; Aufgabe 3 funktioniert lokal genauso.
- Ollama und Cloud nicht erreichbar: Den Replay-Server des Projekts starten (spielt aufgezeichnete Antworten ab, ohne Netz und Schlüssel; `kestrel` ist das Hilfspaket des Kursprojekts, `python -m` startet ein Modul daraus als Programm). In einem zweiten Terminal:

  ```bash
  cd ~/project              # Projektordner; auf dem eigenen Rechner: Ordner project/ der Kursunterlagen
  source .venv/bin/activate
  cd playground
  python -m kestrel.replay.server
  ```

  Erwartete Ausgabe (letzte Zeile; Terminal offen lassen):

  ```text
  INFO:     Uvicorn running on http://127.0.0.1:11500 (Press CTRL+C to quit)
  ```

  Dann im ersten Terminal im Arbeitsordner:

  ```bash
  CLOUD_BASE_URL=http://127.0.0.1:11500/v1 CLOUD_API_KEY=replay python hello_llm.py
  ```

  Mit `endpoint: local` gilt dasselbe mit `LOCAL_BASE_URL=http://127.0.0.1:11500/v1 python hello_llm.py`. Die Antworten sind fest aufgezeichnet: Zwei Läufe liefern denselben Text, und eigene Fragen beantwortet der Replay-Server mit `(Replay) Keine Aufzeichnung für diese Anfrage. Für echte Antworten LLM_MODE=live setzen.` Der Hinweis auf `LLM_MODE` gilt erst ab Lab 2.1; für echte Antworten `hello_llm.py` ohne `…_BASE_URL=` starten.
- Fertiger Stand zum Vergleichen: `../examples/m01-llm-basics/config.yaml` und `hello_llm.py`.

## Lösung

### Aufgabe 1: Eigene Frage an das lokale Modell

<details>
<summary>Lösung Aufgabe 1</summary>

```bash
python hello_llm.py "Was ist ein Token?"
```

Das Modell erklärt einen Blockchain-Token, nicht den Token eines Sprachmodells: Ohne Kontext wählt es die im Training häufigste Bedeutung. Der Systemprompt nennt nur die Drohnen-Doku, nicht das Thema Sprachmodelle. Wer die Frage präzisiert („Was ist ein Token bei einem Sprachmodell?"), bekommt die gemeinte Antwort.

</details>

### Aufgabe 2: Auf die Cloud umschalten

<details>
<summary>Lösung Aufgabe 2</summary>

In `config.yaml` (Kommentar darf bleiben):

```yaml
endpoint: cloud          # local = Ollama auf dem eigenen Rechner, cloud = OpenRouter
```

Adresse, Modell und Schlüssel liest das Skript aus `../.env`; der Code bleibt unverändert. Live antwortet die Cloud meist schneller als ein 3B-Modell auf der CPU.

</details>

### Aufgabe 3: Tokenverbrauch ausgeben

<details>
<summary>Lösung Aufgabe 3</summary>

Letzte Zeile in `hello_llm.py` ersetzen durch:

```python
usage = response.usage  # Tokenverbrauch: Eingabe (Prompt) und Ausgabe (Antwort)
print(f"Tokens: {usage.prompt_tokens} Eingabe + {usage.completion_tokens} Ausgabe · {seconds:.1f} s")
```

Lokal mit `endpoint: local` (echter Lauf):

```text
Endpunkt: local · Modell: granite4:micro · Temperatur: 0.2
Eine Vermessungsdrohne ist eine elektronisch ausgerichtete Flugkapsel, die für die präzise Kartierung und Vermessung von großen Gebieten, wie z.B. für die Landwirtschaft oder den Umweltschutz, entwickelt wurde. Sie sammelt Daten über Höhen, Position und Umgebung, um detaillierte 3D-Karten und topografische Informationen zu erstellen.
Tokens: 72 Eingabe + 95 Ausgabe · 10.9 s
```

Die Eingabe enthält Systemprompt und Frage. Derselbe Prompt zählt bei `granite4:micro` 72 und bei `gemma3:1b` 65 Tokens (Erweiterung): Jedes Modell zerlegt Text anders (Lab 1.2). Kosten in der Cloud, im aufgezeichneten Beispiel: 48 × 0,15 USD + 61 × 0,60 USD je Million Tokens ≈ 0,00004 USD je Aufruf.

</details>

### Aufgabe 4: Temperatur erhöhen

<details>
<summary>Lösung Aufgabe 4</summary>

```yaml
temperature: 1.0         # 0 = möglichst gleiche Antworten, 1 = mehr Abwechslung
```

Zwei echte Läufe mit dem lokalen Modell bei Temperatur 1.0 zeigen den Effekt deutlich:

```text
Endpunkt: local · Modell: granite4:micro · Temperatur: 1.0
Eine Vermessungsdrohne ist ein fliegender, oft autonomer Fluggerät, das mit verschiedenen Sensoren und Kameras ausgestattet ist, um topographische Daten und visuelle Informationen einer bestimmten Fläche zu sammeln und zu kartieren. Dadurch ermöglicht sie eine genaue und effiziente Vermessung von Geländen, Gebäuden oder anderen Objekten.
Tokens: 72 Eingabe + 89 Ausgabe · 14.1 s
Endpunkt: local · Modell: granite4:micro · Temperatur: 1.0
Eine Vermessungsdrohne ist eine unbemannte Flugkraft, die für präzise Vermessungen und Kartierung von großen Gebieten über Land, Wasser oder andere Oberflächen dient, indem sie Daten wie Breiten- und Längengrade, Höhe und Umgebungsparameter sammelt. Diese Drohnen nutzen fortschrittliche Sensoren und Software, um detaillierte 2D- und 3D-Karten sowie Messungen von Flächen, Dicken und Höhen zu erstellen.
Tokens: 72 Eingabe + 117 Ausgabe · 17.2 s
```

Gleiche Eingabe (72 Tokens), verschiedene Antworten und Längen. Für Aufgaben mit festem Ergebnis (Zahlen auslesen, Prüfungen) bleibt die Temperatur niedrig; deshalb `config.yaml` danach auf `temperature: 0.2` zurücksetzen.

</details>

### Erweiterung

<details>
<summary>Lösung Erweiterung 1</summary>

```yaml
system_prompt: >-
  Du bist KestrelGPT, der Assistent für die technische Dokumentation der
  Vermessungsdrohne KX-4. Antworte kurz und sachlich auf Englisch.
```

Der Systemprompt geht bei jeder Anfrage als Eingabe mit (73 statt 72 Eingabe-Tokens). Am 10.12.2026 antwortete `granite4:micro` im ersten Lauf auf Englisch, schweifte aber zur Luftbild-Auswertung ab; ein zweiter Lauf blieb auf Deutsch (73 + 103 Tokens). Ein kleines Modell befolgt den Systemprompt also nicht zuverlässig: Regeln im Prompt senken das Risiko, ersetzen aber keine Prüfung im Code (Modul 5).

</details>

<details>
<summary>Lösung Erweiterung 2</summary>

`LOCAL_MODEL=gemma3:1b python hello_llm.py` überschreibt den Wert aus `.env` nur für diesen Aufruf. Gemma 3 1B behauptet, die KX-4 werde „verwendet, um hochauflösende 3D-Bilder … zu erfassen", obwohl die Frage die KX-4 gar nicht nennt: Es übernimmt den Namen aus dem Systemprompt und ergänzt plausible Details.

</details>

## Vertiefung

### Vier Einsatzstufen im Unternehmen

| Stufe | Was passiert | Beispiel bei Kestrel | Im Kurs | Quelle |
| --- | --- | --- | --- | --- |
| Chat | Mensch fragt, Modell antwortet aus dem Training | Text für eine Wartungsanweisung entwerfen | Lab 1.1 | [OpenAI, 30.11.2022](https://openai.com/index/chatgpt/) |
| RAG | Programm sucht passende Abschnitte in Firmendokumenten und gibt sie dem Modell mit; Antwort mit Quelle | „Wie hoch ist die maximale Startmasse der KX-4?" | Modul 4 | [arXiv 2005.11401, 22.05.2020](https://arxiv.org/abs/2005.11401) |
| Tools | Modell schlägt den Aufruf einer Funktion vor, das Programm führt ihn aus | Reichweite mit der Simulation berechnen | Modul 7 | [OpenAI, 13.06.2023](https://openai.com/index/function-calling-and-other-api-updates/) |
| Agent | Modell plant mehrere Schritte und ruft dabei wiederholt Tools auf | Code ändern und Tests laufen lassen | Modul 3 | [Anthropic, 19.12.2024](https://www.anthropic.com/engineering/building-effective-agents) |
