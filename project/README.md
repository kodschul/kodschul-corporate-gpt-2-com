# Kursprojekt KestrelGPT

Python-Projekt des Kurses „Corporate GPT": KestrelGPT ist der Assistent der fiktiven Firma Kestrel Engineering für die Doku der zivilen Vermessungsdrohne KX-4, dazu eine kleine Missions-Toolchain (Anfrage → Parameter → Grenzwerte → Simulation → Bericht). Alle Daten sind erfunden.

## Start

Voraussetzung: Python 3.12, Ollama mit den Kursmodellen, ein OpenRouter-Key. Alle Befehle laufen in der Bash im Projektordner `project/` (in der Kursumgebung `~/project`).

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-finetune.txt   # zweite Datei: Lab 1.3 und Fine-Tuning
pip install -e .                                                # Hilfspaket kestrel
cp .env.example .env                                            # danach CLOUD_API_KEY eintragen
ollama pull granite4:micro && ollama pull gemma3:1b && ollama pull granite-embedding:278m && ollama pull gemma3:270m
python check_env.py                                             # alles ✓?
LLM_MODE=replay pytest -q                                       # Projekt-Tests, ohne Netz und Key
```

Auf Linux ohne GPU zuerst die CPU-Variante von PyTorch installieren, sonst lädt pip mehrere GB CUDA-Bibliotheken: `pip install torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu`.

## Ordner

```text
project/
├── kestrel/       gegebenes Hilfspaket: settings (.env, config.yaml), llm (chat, embed), docs (Doku laden), replay
├── docs/          Kestrel-Doku (Markdown mit Kopfdaten doc_id, title, version, data_class); injection/ nur Lab 2.2
├── data/          Grenzwerte, Missionen, Referenzwerte, Produkt-Tests, Angriffe, Anfrageverläufe, doku-update/
├── tests/         golden_set.yaml (Lab 5.4) und Projekt-Tests
├── finetune/      Datensatz und LoRA-Training (Lab 8.1, optional, braucht requirements-finetune.txt)
├── starters/      Startdateien je Lab: mNN-lNN-<name>, Lücken als TODO(Aufgabe n); PROMPTS.md mit allen Prompts
├── examples/      fertiger Stand des Arbeitsordners nach jedem Modul; m03-skills-agents/ = Skills und Agenten für das Projekt
├── playground/    Arbeitsordner (startet leer)
├── missions-check/ Arbeitsordner für Lab 3.3–3.5, entsteht in Lab 3.3
├── config.yaml    Standard-Konfiguration (wird genutzt, wenn im Arbeitsordner keine liegt)
└── check_env.py   Setup-Check
```

## Arbeitsweise

1. In `playground/` arbeiten: `cd playground`.
2. Starter des Labs hineinkopieren, z. B. `cp ../starters/m02-l03-router.py router.py`. Der Zielname steht in der ersten Zeile des Starters. Jeder Starter läuft sofort und zeigt, was noch fehlt.
3. Lücken `TODO(Aufgabe n)` schließen, Skript mit `python <datei>.py` starten.
4. Mit dem fertigen Stand in `../examples/<modul>/` vergleichen.

**Wiedereinstieg:** innerhalb eines Moduls die Datei aus der Spalte „Wiedereinstieg" kopieren; zu Beginn eines Moduls den ganzen Stand des Vormoduls: `cp -r ../examples/m04-rag/. .` (danach einmal `python ingest.py`, weil der Index `chroma/` nicht mitkopiert wird).

## Lab → Starter → Wiedereinstieg

Prompts und Befehle für Lab 3.3–3.5, 4.1, 4.2, 7.2 und 6.1 in einem Stück: [`starters/PROMPTS.md`](starters/PROMPTS.md).

Befehle im Ordner `playground/`. Starter-Pfade relativ zu `../starters/`, Beispiele relativ zu `../examples/`.

| Lab | Starter (→ Zielname) | Starten | Wiedereinstieg vor dem Lab |
| --- | --- | --- | --- |
| 1.1 | `m01-l01-config.yaml` → `config.yaml`, `m01-l01-hello_llm.py` → `hello_llm.py` | `python hello_llm.py` | – (leerer Ordner) |
| 1.2 | `m01-l02-tokens.py`, `m01-l02-embeddings.py` | `python tokens.py`, `python embeddings.py` | – (eigenständig) |
| 1.3 | `m01-l03-next_token.py`, `m01-l03-attention_map.py`, `m01-l03-reasoning.py` | `python next_token.py 0.3` usw. | – (eigenständig) |
| 2.1 | `m02-l01-compare_models.py` | `python compare_models.py` | – (braucht nur `kestrel`) |
| 2.2 | `m02-l02-assistant.py` (`clean()`-Schleife vorgegeben, zwei Lücken), `m02-l02-attack_test.py` | `python attack_test.py` | – |
| 2.3 | `m02-l03-DATA_POLICY.md`, `m02-l03-router.py`, `m02-l03-test_router.py` | `python router.py`, `pytest -q test_router.py` | – |
| 3.1 | `m03-l01-opencode.json` → `opencode.json` (mit den fünf Lese-/deny-Regeln; Aufgabe 3 ergänzt die zwei `ask`-Regeln), `m03-l01-init.md` → `.opencode/commands/init.md` | `opencode` | `m02-models-security/` (ganzer Ordner) |
| 3.2 | `m03-l02-test-writer-SKILL.md` → `.opencode/skills/test-writer/SKILL.md`, `m03-l02-reviewer.md` → `.opencode/agents/reviewer.md`, `m03-l02-simulate.py` → `simulate.py` | `opencode`, `pytest -q` | `m03-agentic-coding/AGENTS.md`, `opencode.json` |
| 3.3 | Ordner `m03-missions-check/` → `../missions-check/` | `opencode --standalone` im Ordner `missions-check/` | – (eigenständig) |
| 3.4 | `m03-l04-spec.md` → `spec.md` | `pytest -q`, `python mission_check.py 14 5.8` | `m03-missions-check/l03-own-skill/` (ganzer Ordner) |
| 3.5 | Ordner `m03-agent-team/` in `missions-check/` hinein | `opencode --standalone`, `python mission_check.py 10 5.8 12` | `m03-missions-check/l04-mini-spec/` (ganzer Ordner) |
| 4.1 | `m04-l01-ingest.py` | `python ingest.py` | `m03-agentic-coding/` (ganzer Ordner) |
| 4.2 | `m04-l02-ask.py` | `python ask.py "Frage"` | `m04-rag/ingest.py`, dann `python ingest.py` |
| 4.2 Anhang (optional) | – (fertig: `cp ../examples/m04-rag/ask_langchain.py .`) | `python ask_langchain.py "Frage"` | wie 4.2 |
| 4.3 | `m04-l03-prompt.md` → `prompt.md`, `m04-l03-product_tests.py` | `python product_tests.py` | `m04-rag/ask.py` |
| 5.1 | `m05-l01-pipeline.py` | `python pipeline.py` | `m04-rag/` (ganzer Ordner) |
| 5.2 | `m05-l02-checks.py` | `python checks.py`, `python pipeline.py` | `m05-reliability/pipeline.py` |
| 5.3 | `m05-l03-judge.py` | `python judge.py` (Kürzung: `python judge.py --nur cloud`) | `m05-reliability/checks.py` |
| 5.4 | `m05-l04-eval_golden.py`, `m05-l04-test_golden.py`, `m05-l04-test_checks.py` | `python eval_golden.py`, `pytest -q` (ohne Key: zuerst `LLM_MODE=replay python ingest.py`, dann alles mit `LLM_MODE=replay`) | `m05-reliability/judge.py` |
| 6.1 | `m06-l01-track.py` | `python track.py`, `mlflow ui --backend-store-uri sqlite:///mlflow.db --port 5001` | `m05-reliability/eval_golden.py`, `checks.py`, `simulate.py` und `m04-rag/prompt.md` |
| 6.2 | `m06-l02-service.py`, `m06-l02-release.py`, `m06-l02-rollback.py`, `m06-l02-v1.yaml` → `releases/v1.yaml`, `m06-l02-v2.yaml` → `releases/v2.yaml` | `python service.py`, `python release.py v2`, `python rollback.py` | `m05-reliability/` (ganzer Ordner, das Gate braucht `eval_golden.py`, `checks.py`, `simulate.py`, `judge.py`), dann `python ingest.py` |
| 6.3 | `m06-l03-traffic.py`, `m06-l03-report.py` | `python traffic.py week1`, `python report.py` | `m06-llmops/service.py`, `m06-llmops/release.py`, `m05-reliability/judge.py`, `m06-llmops/releases/` |
| 7.1 | `m07-l01-tools.py`, `m07-l01-agent_loop.py` | `python agent_loop.py` | `m06-llmops/` (ganzer Ordner) |
| 7.2 | `m07-l02-kestrel_mcp.py` | `npx -y @modelcontextprotocol/inspector@2.13.0 --cli python kestrel_mcp.py --method tools/list` (Node.js ab 22.19, venv aktiv) | `m07-tools-mcp/tools.py`, `checks.py`, `simulate.py` |
| 8.1 | `m08-l01-finetune_eval.py` | `python finetune_eval.py` (auf CPU 8–15 min, ein Punkt je Fall) | `m07-tools-mcp/` (ganzer Ordner) |
| 9.x | – (Plenum) | – | – |

## Befehle

| Befehl | Wirkung |
| --- | --- |
| `python check_env.py` | Setup prüfen: Pakete, Ollama-Modelle, OpenRouter-Key, Werkzeuge |
| `LLM_MODE=replay python <skript>.py` | Skript ohne Netz und Key mit aufgezeichneten Antworten |
| `python -m kestrel.replay.server` | Replay-Server unter `http://127.0.0.1:11500/v1` für Lab 1.1–1.3 offline (in `.env` als `LOCAL_BASE_URL`/`CLOUD_BASE_URL` eintragen) |
| `LLM_MODE=replay pytest -q` | alle Projekt-Tests (im Projektordner) |
| `mlflow ui --backend-store-uri sqlite:///mlflow.db --port 5001` | MLflow-Oberfläche unter http://127.0.0.1:5001 (im Arbeitsordner; Port 5000 belegt auf macOS der AirPlay-Empfänger) |
| `python finetune/train_lora.py` | LoRA-Training (Lab 8.1, optional, braucht `requirements-finetune.txt`), schreibt `finetune/output/results.json` (nicht versioniert; `finetune_eval.py` nimmt sie vor der mitgelieferten `finetune/results.json`, die nie überschrieben wird) |
| `set -a && source ../.env && set +a && opencode --standalone` | opencode im Arbeitsordner mit Key und venv aus der aktuellen Shell (ab Lab 3.1) |

## Konfiguration

- `.env` (Projektordner, nicht versioniert): Adressen, Modellnamen und `CLOUD_API_KEY`. Cloud-Anbieter ist OpenRouter; Modell-IDs (Stand 10.12.2026): `CLOUD_MODEL=mistralai/mistral-small-2603`, `CLOUD_MODEL_SMALL=mistralai/ministral-8b-2512`, `CLOUD_MODEL_REASONING=openai/gpt-oss-120b`. Lokale Modelle über Ollama: `granite4:micro`, `gemma3:1b`, `granite-embedding:278m`.
- `config.yaml` (Arbeitsordner): `endpoint` (local, cloud, cloud_small), `temperature`, `system_prompt` (Lab 1.1); ab Lab 4.1 `folders`, `chunk_tokens`, `top_k`, `prompt_file` (stehen schon im Starter von Lab 1.1, bis Lab 4.1 ohne Wirkung).
- Endpunkte in `kestrel.llm.chat(messages, endpoint)`: `local`, `judge_local`, `cloud`, `cloud_small`, `reasoning`. Cloud-Aufrufe senden `provider: {"data_collection": "deny"}`, damit OpenRouter nur Anbieter ohne Datenspeicherung nutzt; ebenso `hello_llm.py` ab Lab 1.1 (`extra_body`, lokal `None`).
- Replay (`LLM_MODE=replay`): deterministische Antworten für Tests und als Notfall ohne Netz; ersetzt auch die Embeddings, deshalb den Index im selben Modus bauen (`LLM_MODE=replay python ingest.py`). Replay-Ausgaben sind keine Messwerte echter Modelle; Laufzeiten sind simuliert.
