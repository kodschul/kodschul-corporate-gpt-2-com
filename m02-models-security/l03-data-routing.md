# Lab 2.3: Datenklassen, Routing und EU AI Act

**Leitfragen:**

<details>
<summary>Wo bleiben Spuren einer Frage an ein LLM, außer in der Antwort?</summary>

In den Logs (Protokolldateien) des eigenen Programms und Servers, beim Cloud-Anbieter (Tokenzahlen immer, Inhalte je nach Einstellung, Lab 1.1), im Verlauf des Chatfensters, im Suchindex einer Dokumentensuche und in jedem System, das ein Tool-Aufruf erreicht.

</details>

<details>
<summary>Welche Regel zum Umgang mit KI gibt es im eigenen Haus bereits?</summary>

Oft eine Einstufung von Informationen (z. B. öffentlich bis streng vertraulich) und eine IT-Richtlinie, aber keine Aussage dazu, welche Klasse an welches Modell darf. Diese Lücke schließt eine kurze Datenregel wie `DATA_POLICY.md` in der Übung.

</details>

- Jedes Dokument trägt eine Datenklasse; ein Router im Code leitet daraus das Ziel ab: Cloud, lokales Modell oder gar kein Modell. Das Modell entscheidet das nie selbst.
- Unbekannte Klassen werden wie die strengste behandelt: lieber ablehnen als falsch senden.
- Der EU AI Act regelt KI nach Risiko; die Pflicht zur KI-Kompetenz (Art. 4) gilt für alle, die KI-Systeme anbieten oder betreiben.

## Begriffe

| Begriff | Bedeutung |
| --- | --- |
| Datenklasse | Einstufung eines Dokuments nach Schutzbedarf; im Kurs `oeffentlich`, `intern`, `vertraulich`, `geheim` |
| Kopfdaten | Block zwischen `---`-Zeilen am Anfang einer Markdown-Datei mit Angaben wie `doc_id` und `data_class` |
| Router | Funktion, die zu einer Eingabe das Ziel wählt, hier `route(data_class)` → `"cloud"` oder `"local"` |
| `DATA_POLICY.md` | Datenregel des Projekts: welche Klasse an welches Modell darf |
| Exception, `raise` | Python-Fehlerobjekt; `raise PolicyError(...)` bricht ab und meldet den Grund |
| pytest | Python-Testwerkzeug: führt in Dateien `test_*.py` jede Funktion `test_…` aus und meldet `passed` oder `failed` |
| `assert` | prüft eine Bedingung im Test; ist sie falsch, schlägt der Test fehl |
| `pytest.raises(PolicyError)` | Test erwartet, dass der Code genau diesen Fehler auslöst |
| EU AI Act (KI-VO) | EU-Verordnung über künstliche Intelligenz, VO (EU) 2024/1689 |
| Anbieter, Betreiber | Anbieter entwickelt ein KI-System und bringt es in Verkehr; Betreiber setzt es in eigener Verantwortung ein |
| Digital Omnibus | Änderungsverordnung VO (EU) 2026/1744, die unter anderem Art. 4 neu fasst und Fristen verschiebt |

## Datenklassen und Router

| Datenklasse | Beispiele im Projekt | Erlaubtes Ziel | `route()` liefert |
| --- | --- | --- | --- |
| `oeffentlich` | Produktblatt KX-4 | Cloud und lokal | `"cloud"` |
| `intern` | Betriebshandbuch, Grenzwerte, Doku Simulationstool | Cloud und lokal | `"cloud"` |
| `vertraulich` | Wartungsberichte, Testbericht Flugtests | nur lokales Modell im eigenen Netz | `"local"` |
| `geheim` | Konzeptstudie KX-5 | kein Modell | `PolicyError` |

_Kursmodell der fiktiven Firma nach üblichen Klassifizierungsstufen der Informationssicherheit, keine Norm._

```mermaid
flowchart LR
  D["Dokument<br/>Kopfdaten: data_class"] --> R{"route(data_class)"}
  R -->|"oeffentlich, intern"| C["cloud<br/>OpenRouter"]
  R -->|vertraulich| L["local<br/>Ollama im eigenen Netz"]
  R -->|"geheim, unbekannt"| X["PolicyError<br/>Anfrage abgelehnt"]
```

Die Regel gilt überall, wo Daten in einem LLM-System landen:

| Ort | Beispiel | Regel aus `DATA_POLICY.md` |
| --- | --- | --- |
| Prompt | Abschnitt aus dem Wartungsbericht | Ziel nach Datenklasse |
| Logs | Frage und Antwort im Protokoll | bei `vertraulich` nur Kennzahlen, keine Fragetexte |
| Embeddings, Suchindex | Vektoren der Abschnitte (Lab 1.2) | `geheim` kommt nie in den Index |
| Tool-Aufrufe | Daten an ein anderes System | gleiche Klasse wie die Quelle |

Enthält eine Anfrage mehrere Dokumente, gilt die strengste Klasse. Ergebnis des fertigen Routers für drei Dokumente:

<img src="../assets/images/m02/router-ausgabe.png" alt="Terminal: python router.py zeigt kx4-grenzwerte intern nach cloud, kx5-konzeptstudie geheim abgelehnt, wartungsbericht-2026-03 vertraulich nach local; python -m pytest meldet 3 passed" width="720" />

_Quelle: eigene Aufnahme, Kestrel-Projekt, 10.12.2026._

## EU AI Act in fünf Sätzen

<img src="https://ec.europa.eu/information_society/newsroom/image/document/2021-17/pyramid_7F5843E5-9386-8052-931F5C4E98C6E5F2_75757.jpg" alt="Risikopyramide des EU AI Act mit vier Stufen: Unacceptable risk, High risk, Limited risk mit Transparenzpflichten, Minimal risk" width="460" />

_Quelle: Europäische Kommission, © European Union (https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai), abgerufen am 10.12.2026._

1. Die KI-Verordnung ordnet KI nach Risiko: verbotene Praktiken (Art. 5), Hochrisiko-Systeme (Art. 6 mit Anhang I und III), Transparenzpflichten (Art. 50) und minimales Risiko.
2. Sie gilt für Anbieter und Betreiber mit Sitz in der EU und für Anbieter außerhalb, deren Systeme in der EU genutzt werden (Art. 2 Abs. 1).
3. Art. 4 (KI-Kompetenz) gilt seit 02.02.2025; in der Fassung des Digital Omnibus (in Kraft seit 27.07.2026) ergreifen Anbieter und Betreiber Maßnahmen, die die KI-Kompetenz ihres Personals unterstützen, ohne ein bestimmtes Niveau garantieren zu müssen.
4. Ausgenommen sind KI-Systeme, die **ausschließlich** für militärische Zwecke, Verteidigung oder nationale Sicherheit eingesetzt werden (Art. 2 Abs. 3); zivil nutzbare Systeme wie eine Vermessungsdrohne erfüllen dieses „ausschließlich" nicht (Einordnung des Kurses; Einzelfälle mit Doppelnutzung juristisch prüfen).
5. Die KI-Verordnung lässt die Datenschutz-Grundverordnung (DSGVO) unberührt (Art. 2 Abs. 7): Personenbezogene Daten in Prompts, Logs und Indizes bleiben ein Datenschutzthema.

_Rechtsstand 30.11.2026: VO (EU) 2024/1689 in der Fassung der [VO (EU) 2026/1744](https://eur-lex.europa.eu/eli/reg/2026/1744/oj/deu); Wortlaut im [AI Act Service Desk, Art. 2](https://ai-act-service-desk.ec.europa.eu/de/ai-act/article-2) und [Art. 4](https://ai-act-service-desk.ec.europa.eu/de/ai-act/article-4). Keine Rechtsberatung._

## Typische Fehler

| Symptom | Ursache | Lösung |
| --- | --- | --- |
| `-> TODO: Klasse fehlt in ROUTES` | Klasse nicht in `ROUTES` eingetragen | Aufgabe 2 |
| `Failed: DID NOT RAISE PolicyError` | `route("geheim")` gibt einen Text zurück, statt abzubrechen | Aufgabe 3 |
| `ModuleNotFoundError: No module named 'router'` | pytest nicht im Arbeitsordner gestartet | `cd ~/project/playground` (eigener Rechner: Ordner `project/playground` der Kursunterlagen) |
| Tippfehler wie `"Vertraulich"` landet in der Cloud | Router mit Standardwert `"cloud"` statt Ablehnung | Unbekanntes immer ablehnen |

## Fazit

- Wohin Daten dürfen, entscheidet eine geschriebene Regel und ein Router im Code, nicht das Modell.
- Die Regel gilt für Prompt, Logs, Index und Tool-Aufrufe; Unbekanntes wird abgelehnt.
- Für zivile KI im Unternehmen gilt der AI Act, mindestens mit der Pflicht zur KI-Kompetenz.

In der Übung entsteht der Router samt Tests, den alle weiteren Labs nutzen.

## Übung: Router nach Datenklasse

**Dauer:** ca. 10 Minuten
**Ändert die Kestrel-Projektbasis?** Ja — `DATA_POLICY.md`, `router.py` und `test_router.py` bleiben im Arbeitsordner; alle weiteren Labs nutzen `route()`.

### Vorbereitung

Im Terminal aus dem Vor-Lab weiterarbeiten (Ordner `playground/`, venv aktiv). In einem neuen Terminal zuerst:

```bash
cd ~/project              # Projektordner; auf dem eigenen Rechner: Ordner project/ der Kursunterlagen
source .venv/bin/activate
cd playground
```

Kopiere Datenregel, Router und Tests. `router.py` liest die Kestrel-Doku und zeigt für drei Dokumente das Ziel; `ROUTES` kennt erst die Klasse `oeffentlich`. `python -m pytest` startet pytest aus der aktiven venv (`python -m` startet ein Modul als Programm), `-q` kürzt die Ausgabe, `test_router.py` wählt die Testdatei; `| tail -5` zeigt nur die letzten fünf Zeilen.

```bash
cp ../starters/m02-l03-DATA_POLICY.md DATA_POLICY.md
cp ../starters/m02-l03-router.py router.py
cp ../starters/m02-l03-test_router.py test_router.py
python router.py
python -m pytest -q test_router.py | tail -5
```

Erwartete Ausgabe:

```text
kx4-grenzwerte             intern       -> TODO: Klasse fehlt in ROUTES
kx5-konzeptstudie          geheim       -> TODO: Klasse fehlt in ROUTES
wartungsbericht-2026-03    vertraulich  -> TODO: Klasse fehlt in ROUTES
=========================== short test summary info ============================
FAILED test_router.py::test_intern_darf_in_die_cloud - AssertionError: assert...
FAILED test_router.py::test_vertraulich_bleibt_lokal - AssertionError: assert...
FAILED test_router.py::test_geheim_wird_abgelehnt - Failed: DID NOT RAISE Pol...
3 failed in 0.03s
```

### Aufgaben

#### Aufgabe 1: Datenklassen der Doku ansehen

Zeige die Zeile `data_class` aus den Kopfdaten aller Dokumente (`^` = Zeilenanfang):

```bash
grep "^data_class" ../docs/*.md
```

Erwartete Ausgabe:

```text
../docs/kx4-grenzwerte.md:data_class: intern
../docs/kx4-handbuch-v1.md:data_class: intern
../docs/kx4-handbuch-v2.md:data_class: intern
../docs/kx4-produktblatt.md:data_class: oeffentlich
../docs/kx5-konzeptstudie.md:data_class: geheim
../docs/simtool-doku.md:data_class: intern
../docs/testbericht-flugtests.md:data_class: vertraulich
../docs/wartungsbericht-2026-03.md:data_class: vertraulich
../docs/wartungsbericht-2026-06.md:data_class: vertraulich
../docs/wartungsbericht-2026-09.md:data_class: vertraulich
```

#### Aufgabe 2: Klassen eintragen

Trage in `router.py` im Dictionary `ROUTES` die Klassen `intern` und `vertraulich` laut `DATA_POLICY.md` ein (`TODO(Aufgabe 2)`) und starte den Router:

```bash
python router.py
```

Erwartete Ausgabe:

```text
kx4-grenzwerte             intern       -> cloud
kx5-konzeptstudie          geheim       -> TODO: Klasse fehlt in ROUTES
wartungsbericht-2026-03    vertraulich  -> local
```

#### Aufgabe 3: Geheimes und Unbekanntes ablehnen

Ändere `route()` (`TODO(Aufgabe 3)`): Steht `data_class` nicht in `ROUTES`, löse `PolicyError` mit einer Meldung aus, sonst gib `ROUTES[data_class]` zurück. Starte den Router:

```bash
python router.py
```

Erwartete Ausgabe:

```text
kx4-grenzwerte             intern       -> cloud
kx5-konzeptstudie          geheim       -> abgelehnt: Datenklasse 'geheim' darf an kein Modell (DATA_POLICY.md)
wartungsbericht-2026-03    vertraulich  -> local
```

#### Aufgabe 4: Tests grün

Starte die Tests:

```bash
python -m pytest -q test_router.py
```

Erwartete Ausgabe:

```text
...                                                                      [100%]
3 passed in 0.01s
```

### Checkpoint

- `intern` → `cloud`, `vertraulich` → `local`, `geheim` → `abgelehnt: …`.
- pytest meldet `3 passed`; jeder Punkt in der ersten Zeile steht für einen bestandenen Test.

### Abschlusskriterien

- `router.py` setzt `DATA_POLICY.md` um und lehnt jede Klasse außerhalb von `ROUTES` mit `PolicyError` ab.
- `DATA_POLICY.md`, `router.py` und `test_router.py` liegen in `playground/`.

### Erweiterung

Ergänze in `test_router.py` einen vierten Test `test_unbekannt_wird_abgelehnt`, der für `route("streng geheim")` einen `PolicyError` erwartet, und starte die Tests:

```bash
python -m pytest -q test_router.py
```

Erwartete Ausgabe:

```text
....                                                                     [100%]
4 passed in 0.01s
```

### Fallback

- Die Übung braucht weder Netz noch Modell.
- Fertiger Stand: `cp ../examples/m02-models-security/router.py ../examples/m02-models-security/test_router.py ../examples/m02-models-security/DATA_POLICY.md .`

## Lösung

### Aufgabe 1: Datenklassen der Doku ansehen

<details>
<summary>Lösung Aufgabe 1</summary>

Zehn Dokumente: eines `oeffentlich`, vier `intern`, vier `vertraulich`, eines `geheim`. Die Klasse steht in den Kopfdaten, z. B. in `docs/wartungsbericht-2026-03.md`:

```yaml
---
doc_id: wartungsbericht-2026-03
title: Wartungsbericht März 2026
version: "1.0"
data_class: vertraulich
stand: 2026-03-27
---
```

</details>

### Aufgabe 2: Klassen eintragen

<details>
<summary>Lösung Aufgabe 2</summary>

```python
ROUTES = {
    "oeffentlich": "cloud",
    "intern": "cloud",
    "vertraulich": "local",  # bleibt im eigenen Netz
}
```

`geheim` fehlt absichtlich: Was nicht in `ROUTES` steht, darf nirgendwohin.

</details>

### Aufgabe 3: Geheimes und Unbekanntes ablehnen

<details>
<summary>Lösung Aufgabe 3</summary>

```python
def route(data_class: str) -> str:
    """Endpunkt für eine Datenklasse; 'geheim' und Unbekanntes werden abgelehnt."""
    if data_class not in ROUTES:
        raise PolicyError(f"Datenklasse '{data_class}' darf an kein Modell (DATA_POLICY.md)")
    return ROUTES[data_class]
```

Der Starter nutzte `ROUTES.get(data_class, "TODO …")`: Ein Standardwert würde einen Tippfehler still durchlassen. `raise` bricht ab, und der Aufrufer muss den Fehler behandeln (in `router.py` mit `try`/`except`).

</details>

### Aufgabe 4: Tests grün

<details>
<summary>Lösung Aufgabe 4</summary>

Alle drei Tests bestehen. `python -m pytest` startet pytest aus der aktiven venv; `pytest -q test_router.py` funktioniert genauso. Die Tests halten die Datenregel fest: Ändert jemand später `ROUTES`, meldet pytest sofort, welche Regel verletzt ist.

</details>

### Erweiterung

<details>
<summary>Lösung Erweiterung</summary>

```python
def test_unbekannt_wird_abgelehnt():
    with pytest.raises(PolicyError):
        route("streng geheim")
```

Der Test sichert Regel 3 aus `DATA_POLICY.md` ab: Unbekannte Klassen werden wie `geheim` behandelt.

</details>

## Spickzettel Modul 2

### Befehle

| Befehl | Wirkung |
| --- | --- |
| `ollama show granite4:micro` | Parameterzahl, Quantisierung, Kontext und Lizenz eines lokalen Modells |
| `python compare_models.py` | zwei lokale und zwei Cloud-Modelle messen: Felder, Antwort, Latenz, Tokens/s |
| `python compare_models.py --open-weight` | große Open-Weight-Modelle über OpenRouter messen |
| `LLM_MODE=replay python <skript>.py` | aufgezeichnete Antworten ohne Netz und Schlüssel (Skripte mit `kestrel`) |
| `grep -n "<!--" ../docs/injection/lieferanten-memo.md` | versteckten HTML-Kommentar mit Zeilennummer finden |
| `python assistant.py docs/injection/lieferanten-memo.md` | Dokument zusammenfassen lassen (Pfad relativ zum Projektordner) |
| `python attack_test.py` | drei Testangriffe gegen `assistant.py` laufen lassen |
| `python -c 'from assistant import clean; print(clean("…"))'` | eine Funktion direkt mit eigenem Text prüfen |
| `grep "^data_class" ../docs/*.md` | Datenklassen aller Dokumente anzeigen |
| `python router.py` | Ziel für drei Dokumente nach Datenklasse anzeigen |
| `python -m pytest -q test_router.py` | Tests des Routers ausführen |

### Code

| Stelle | Wirkung |
| --- | --- |
| `from kestrel.llm import chat` | Modellzugang des Projekts |
| `chat(messages, "local", temperature=0)` | Anfrage an einen Endpunkt: `local`, `judge_local`, `cloud`, `cloud_small`, `reasoning` |
| `chat(messages, "cloud", model="openai/gpt-oss-20b")` | anderes Modell am selben Endpunkt |
| `answer.text`, `.completion_tokens`, `.seconds` | Antwort, Ausgabe-Tokens, Laufzeit |
| `f"<dokument>\n{document}\n</dokument>"` | Daten im Prompt begrenzen |
| `re.findall(r"https?://([^/\s)]+)", line)` | Domains aller Links einer Zeile |
| `d.endswith(ALLOWED_DOMAINS)` | Domain gegen Allowlist prüfen |
| `raise PolicyError("…")` | Anfrage mit Begründung ablehnen |
| `with pytest.raises(PolicyError):` | Test erwartet diesen Fehler |

### Datenklassen

| Klasse | Ziel |
| --- | --- |
| `oeffentlich`, `intern` | `cloud` (OpenRouter, `data_collection: deny`) |
| `vertraulich` | `local` (Ollama im eigenen Netz) |
| `geheim`, unbekannt | abgelehnt (`PolicyError`) |
