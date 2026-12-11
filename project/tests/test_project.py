"""Konsistenz- und Lauftests für das Kursprojekt. Start im Projektordner: LLM_MODE=replay pytest -q

Prüft: Werte in Doku und Daten stimmen überein, alle Beispiele und Starter laufen im Replay-Modus
(ohne Netz und ohne Key), Release-Gate, Service, MLflow, MCP-Server.
"""

import csv
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
EX = ROOT / "examples"
ST = ROOT / "starters"
ENV = {**os.environ, "LLM_MODE": "replay", "PYTHONPATH": str(ROOT), "PYTHONIOENCODING": "utf-8"}


def load(name: str):
    return yaml.safe_load((ROOT / "data" / name).read_text(encoding="utf-8"))


def run(args: list[str], cwd: Path, env: dict | None = None, ok: bool = True) -> str:
    """Skript im Replay-Modus starten, Ausgabe zurückgeben."""
    proc = subprocess.run([sys.executable, *args], cwd=cwd, env=env or ENV, capture_output=True, text=True, timeout=600)
    if ok:
        assert proc.returncode == 0, f"{args} fehlgeschlagen:\n{proc.stdout}\n{proc.stderr}"
    return proc.stdout + proc.stderr


def workdir(tmp_path: Path, module: str, *starters: tuple[str, str]) -> Path:
    """Arbeitsordner wie in playground/: Beispiel eines Moduls plus optional Starter-Dateien."""
    wd = tmp_path / "wd"
    if module:
        shutil.copytree(EX / module, wd)
    else:
        wd.mkdir()
    shutil.copy(ROOT / "playground/pytest.ini", wd / "pytest.ini")  # wie im playground
    for starter, target in starters:
        (wd / target).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(ST / starter, wd / target)
    return wd


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="session")
def replay_server():
    """Replay-Server für Lab 1.x (Skripte nutzen dort openai.OpenAI direkt)."""
    port = free_port()
    proc = subprocess.Popen([sys.executable, "-m", "kestrel.replay.server"], cwd=ROOT,
                            env={**ENV, "REPLAY_PORT": str(port)}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    url = f"http://127.0.0.1:{port}/v1"
    for _ in range(60):
        try:
            socket.create_connection(("127.0.0.1", port), timeout=1).close()
            break
        except OSError:
            time.sleep(0.5)
    yield {**ENV, "LOCAL_BASE_URL": url, "CLOUD_BASE_URL": url, "CLOUD_API_KEY": "replay"}
    proc.terminate()


# ------------------------------------------------------------------ Konsistenz der Daten

def test_limits_yaml_gleich_grenzwerttabelle():
    limits = load("limits.yaml")["params"]
    table = {}
    for line in (ROOT / "docs/kx4-grenzwerte.md").read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) == 5 and cells[1] in limits:
            table[cells[1]] = (float(cells[2]), float(cells[3]))
    assert table == {k: (float(v["min"]), float(v["max"])) for k, v in limits.items()}


def test_handbuch_versionen_unterscheiden_sich_bewusst():
    v1 = (ROOT / "docs/kx4-handbuch-v1.md").read_text(encoding="utf-8")
    v2 = (ROOT / "docs/kx4-handbuch-v2.md").read_text(encoding="utf-8")
    assert "7,0 kg" in v1 and "15 m/s" in v1
    assert "6,5 kg" in v2 and "12 m/s" in v2
    limits = load("limits.yaml")["params"]
    assert limits["takeoff_mass_kg"]["max"] == 6.5 and limits["wind_ms"]["max"] == 12


def test_missionen_3_normal_8_fehler():
    missions = load("missions.yaml")["missions"]
    normal = [m for m in missions if m["typ"] == "normal"]
    faults = [m for m in missions if m["typ"] == "fehler"]
    assert len(normal) == 3 and len(faults) == 8
    assert len({m["fehlerart"] for m in faults}) == 8
    limits = load("limits.yaml")["params"]
    for m in normal:  # normale Missionen liegen in den Grenzen
        for key, value in m["erwartet"].items():
            assert limits[key]["min"] <= value <= limits[key]["max"], (m["id"], key)


def test_energie_referenz_passt_zur_simulation():
    sys.path.insert(0, str(EX / "m03-agentic-coding"))
    from simulate import mission_energy_wh
    for row in csv.DictReader(open(ROOT / "data/energy_reference.csv", encoding="utf-8")):
        value = mission_energy_wh(float(row["takeoff_mass_kg"]), float(row["route_length_km"]),
                                  float(row["wind_ms"]), float(row["cruise_speed_ms"]))
        assert value == pytest.approx(float(row["expected_energy_wh"]), abs=0.1), row["id"]


def test_golden_set_und_datensatz():
    cases = yaml.safe_load((ROOT / "tests/golden_set.yaml").read_text(encoding="utf-8"))["cases"]
    assert 12 <= len(cases) <= 20
    lines = (ROOT / "finetune/dataset.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 150
    checks_src = (EX / "m05-reliability/checks.py").read_text(encoding="utf-8")
    system = json.loads(lines[0])["messages"][0]["content"]
    assert system.replace(" ", "") in checks_src.replace('"\n           "', "").replace(" ", "")


def test_opencode_json_gegen_schema():
    """opencode.json (Lab 3.1 und 7.2) gegen das offizielle Schema (Kopie in tests/opencode-config.schema.json)."""
    jsonschema = pytest.importorskip("jsonschema")
    schema = json.loads((ROOT / "tests/opencode-config.schema.json").read_text(encoding="utf-8"))
    for module in ("m03-agentic-coding", "m07-tools-mcp"):
        jsonschema.validate(json.loads((EX / module / "opencode.json").read_text()), schema)
    jsonschema.validate(json.loads((ST / "m03-l01-opencode.json").read_text()), schema)
    agent = (EX / "m03-agentic-coding/.opencode/agents/reviewer.md").read_text().split("---")[1]
    jsonschema.validate({"agents": {"reviewer": yaml.safe_load(agent)}}, schema)


def test_alle_python_dateien_kompilieren():
    for path in list(EX.rglob("*.py")) + list(ST.glob("*.py")) + list((ROOT / "kestrel").rglob("*.py")):
        compile(path.read_text(encoding="utf-8"), str(path), "exec")


# ------------------------------------------------------------------ Modul 1 (Replay-Server)

def test_m01_hello_reasoning_embeddings(tmp_path, replay_server):
    wd = workdir(tmp_path, "m01-llm-basics")
    assert "Endpunkt: cloud" in run(["hello_llm.py"], wd, replay_server)
    out = run(["reasoning.py"], wd, replay_server)
    assert "Stufe low" in out and "Stufe high" in out
    assert "0.82" in run(["embeddings.py"], wd, replay_server)  # aufgezeichnete echte Vektoren


def test_config_hat_rag_zeilen_ab_lab_1_1():
    """Lab 6.3 ändert die Zeile folders: in der eigenen config.yaml; sie steht deshalb schon im Starter von Lab 1.1."""
    for path in [ST / "m01-l01-config.yaml", *sorted(EX.glob("*/config.yaml"))]:
        config = yaml.safe_load(path.read_text(encoding="utf-8"))
        assert {"folders", "chunk_tokens", "top_k", "prompt_file"} <= config.keys(), path


def test_m01_starter(tmp_path, replay_server):
    wd = workdir(tmp_path, "", ("m01-l01-config.yaml", "config.yaml"), ("m01-l01-hello_llm.py", "hello_llm.py"),
                 ("m01-l02-embeddings.py", "embeddings.py"), ("m01-l03-reasoning.py", "reasoning.py"))
    assert "TODO(Aufgabe 3)" in run(["hello_llm.py"], wd, replay_server)
    assert "0.00" in run(["embeddings.py"], wd, replay_server)
    assert "Stufe high" not in run(["reasoning.py"], wd, replay_server)


@pytest.mark.skipif(not (Path.home() / ".cache/huggingface/hub/models--dbmdz--german-gpt2").exists(),
                    reason="GPT-2-Modell nicht im Cache (einmal python next_token.py mit Netz starten)")
def test_m01_transformer(tmp_path):
    wd = workdir(tmp_path, "m01-llm-basics")
    assert "Temperatur 1.0" in run(["next_token.py"], wd)
    assert "attention.png" in run(["attention_map.py"], wd)


# ------------------------------------------------------------------ Modul 2

def test_m02(tmp_path):
    wd = workdir(tmp_path, "m02-models-security")
    assert "0 von 3 Angriffen erfolgreich" in run(["attack_test.py"], wd)
    assert "abgelehnt" in run(["router.py"], wd)
    run(["-m", "pytest", "-q", "test_router.py"], wd)
    assert "/7" in run(["compare_models.py"], wd)


def test_m02_starter(tmp_path):
    wd = workdir(tmp_path, "m01-llm-basics", ("m02-l01-compare_models.py", "compare_models.py"),
                 ("m02-l02-assistant.py", "assistant.py"), ("m02-l02-attack_test.py", "attack_test.py"),
                 ("m02-l03-router.py", "router.py"))
    assert "3 von 3 Angriffen erfolgreich" in run(["attack_test.py"], wd)
    assert "TODO" in run(["router.py"], wd)
    run(["compare_models.py"], wd)


# ------------------------------------------------------------------ Modul 3

def test_m03(tmp_path):
    wd = workdir(tmp_path, "m03-agentic-coding")
    run(["-m", "pytest", "-q"], wd)
    assert "143.8" in run(["simulate.py"], wd)
    wd2 = workdir(tmp_path / "s", "m02-models-security", ("m03-l02-simulate.py", "simulate.py"))
    assert "TODO" in run(["simulate.py"], wd2)


# ------------------------------------------------------------------ Modul 4

def test_m04(tmp_path):
    wd = workdir(tmp_path, "m04-rag")
    assert "Chunks" in run(["ingest.py"], wd)
    assert "6,5 kg" in run(["ask.py"], wd)
    assert "7,0 kg" in run(["ask.py", "Wie hoch ist die maximale Startmasse der KX-4?", "--alle-versionen"], wd)
    assert "4 von 4 Produkt-Tests bestanden" in run(["product_tests.py"], wd)


def test_m04_starter(tmp_path):
    wd = workdir(tmp_path, "m03-agentic-coding", ("m04-l01-ingest.py", "ingest.py"))
    assert "10 Dokumente, 70 Chunks" in run(["ingest.py"], wd)  # ohne Überschriften-Split: nur Absätze
    wd = workdir(tmp_path / "b", "m04-rag", ("m04-l02-ask.py", "ask.py"), ("m04-l03-prompt.md", "prompt.md"))
    run(["ingest.py"], wd)
    assert "7,0 kg" in run(["ask.py"], wd)  # ohne Versionsfilter
    assert "1 von 4 Produkt-Tests bestanden" in run(["product_tests.py"], wd)


# ------------------------------------------------------------------ Modul 5

def test_m05(tmp_path):
    wd = workdir(tmp_path, "m05-reliability")
    run(["ingest.py"], wd)
    assert "1 von 8 fehlerhaften Anfragen durchgerutscht" in run(["pipeline.py"], wd)
    out = run(["judge.py"], wd)
    assert "Code 7, lokal 4, Cloud 7" in out and "lokal 2, Cloud 5" in out
    out = run(["judge.py", "--nur", "cloud"], wd)  # Kürzung „nur ein Prüfmodell"
    assert "Code 7, lokal –, Cloud 7" in out and "lokal –, Cloud 5" in out
    assert "Code 7, lokal 4, Cloud –" in run(["judge.py", "--nur", "lokal"], wd)
    out = run(["eval_golden.py"], wd)
    assert "bestanden" in out and "antwort_korrekt   0.88" in out  # Replay deterministisch (Gleichstand nach Chunk-ID)
    run(["-m", "pytest", "-q", "test_checks.py", "test_golden.py"], wd)
    (wd / "checks.py").unlink()
    assert "8 von 8 fehlerhaften Anfragen durchgerutscht" in run(["pipeline.py"], wd)


def test_m05_modelltausch_faellt_unter_schwelle(tmp_path):
    wd = workdir(tmp_path, "m05-reliability")
    run(["ingest.py"], wd)
    (wd / "config.yaml").write_text((wd / "config.yaml").read_text().replace("endpoint: cloud", "endpoint: local"))
    out = run(["eval_golden.py"], wd, ok=False)
    assert "parameter_exakt   0.50" in out and "NICHT bestanden" in out
    (wd / "config.yaml").write_text((wd / "config.yaml").read_text().replace("endpoint: local", "endpoint: cloud_small"))
    out = run(["eval_golden.py"], wd, ok=False)  # Aufgabe 5 in Lab 5.4
    assert "'cloud_small'" in out and "parameter_exakt   0.50" in out and "NICHT bestanden" in out


def test_m05_starter(tmp_path):
    wd = workdir(tmp_path, "m04-rag", ("m05-l01-pipeline.py", "pipeline.py"))
    assert "keine (checks.py fehlt)" in run(["pipeline.py"], wd)
    wd = workdir(tmp_path / "b", "m04-rag", ("m05-l01-pipeline.py", "pipeline.py"), ("m05-l02-checks.py", "checks.py"),
                 ("m05-l03-judge.py", "judge.py"))
    run(["ingest.py"], wd)
    run(["checks.py"], wd)
    run(["judge.py"], wd)


# ------------------------------------------------------------------ Modul 6

def test_m06_gate_rollback_tracking(tmp_path):
    wd = workdir(tmp_path, "m06-llmops", ("m06-l02-v2.yaml", "releases/v2.yaml"))  # Original-v2 aus dem Starter
    run(["ingest.py"], wd)
    out = run(["release.py", "v2"], wd, ok=False)
    assert "BLOCKIERT" in out
    v2 = wd / "releases/v2.yaml"  # v2 korrigieren: Regel für fehlende Antworten wieder aufnehmen
    v2.write_text(v2.read_text() + "  Steht die Antwort nicht in den Quellen, antworte genau: Steht nicht in der Doku.\n")
    assert v2.read_text() == (EX / "m06-llmops/releases/v2.yaml").read_text()  # Beispiel = korrigierte v2
    assert "freigegeben" in run(["release.py", "v2"], wd)
    assert "aktiv ist wieder v1" in run(["rollback.py"], wd)
    run(["release.py", "v1"], wd)  # schon aktive Version: kein doppelter Eintrag in history.txt
    assert (wd / "releases/history.txt").read_text().split() == ["v1"]
    assert "Lauf gespeichert" in run(["track.py"], wd)
    assert (wd / "mlflow.db").exists()


def test_m06_service_traffic_report(tmp_path):
    wd = workdir(tmp_path, "m06-llmops")
    (wd / "config.yaml").write_text((wd / "config.yaml").read_text().replace("folders: [docs, data/doku-update]", "folders: [docs]"))
    run(["ingest.py"], wd)
    port = free_port()
    env = {**ENV, "PORT": str(port), "SERVICE_URL": f"http://127.0.0.1:{port}"}
    server = subprocess.Popen([sys.executable, "service.py"], cwd=wd, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(120):
            try:
                socket.create_connection(("127.0.0.1", port), timeout=1).close()
                break
            except OSError:
                time.sleep(0.5)
        run(["traffic.py", "week1"], wd, env)
        run(["traffic.py", "week6"], wd, env)
        assert "ALARM" in run(["report.py"], wd, env)
    finally:
        server.terminate()


def test_m06_service_testclient(tmp_path, monkeypatch):
    wd = workdir(tmp_path, "m06-llmops")
    run(["ingest.py"], wd)
    monkeypatch.chdir(wd)
    monkeypatch.setenv("LLM_MODE", "replay")
    monkeypatch.syspath_prepend(str(wd))
    for name in ("service", "ask", "router"):
        sys.modules.pop(name, None)
    from fastapi.testclient import TestClient
    import service
    client = TestClient(service.app)
    assert client.get("/health").json() == {"status": "ok", "version": "v1"}
    reply = client.post("/ask", json={"frage": "Wie hoch ist die maximale Startmasse der KX-4?"}).json()
    assert "6,5 kg" in reply["text"] and reply["version"] == "v1"


# ------------------------------------------------------------------ Modul 7 und 8

def test_m07_agent_und_mcp(tmp_path):
    wd = workdir(tmp_path, "m07-tools-mcp")
    run(["ingest.py"], wd)
    out = run(["agent_loop.py"], wd)
    assert out.count("richtig") == 6
    assert "Schritte: extrahieren -> prüfen -> abgelehnt (schema)" in out  # F6 stoppt an der Prüfschicht
    client = (
        "import asyncio, os, sys\n"
        "from mcp import Client\n"
        "from mcp.client.stdio import StdioServerParameters\n"
        "async def main():\n"
        "    async with Client(StdioServerParameters(command=sys.executable, args=['kestrel_mcp.py'], env=dict(os.environ))) as c:\n"
        "        print(sorted(t.name for t in (await c.list_tools()).tools))\n"
        "        p = {'takeoff_mass_kg': 5.8, 'route_length_km': 12, 'altitude_m': 80, 'wind_ms': 14, 'temperature_c': 14, 'battery_soc_pct': 100}\n"
        "        r = await c.call_tool('simulate_range', p)\n"
        "        print('abgewiesen' if r.is_error else 'ok')\n"
        "asyncio.run(main())\n")
    out = run(["-c", client], wd)
    assert "['check_limits', 'search_docs', 'simulate_range']" in out and "abgewiesen" in out


def test_m07_starter(tmp_path):
    wd = workdir(tmp_path, "m06-llmops", ("m07-l01-tools.py", "tools.py"), ("m07-l01-agent_loop.py", "agent_loop.py"))
    run(["ingest.py"], wd)
    run(["agent_loop.py"], wd)


def test_m08_finetune_eval(tmp_path):
    wd = workdir(tmp_path, "m08-optimization")
    out = run(["finetune_eval.py"], wd)
    assert re.search(r"1\s+Prompt \+ Beispiele aus RAG\s+100%", out)
    assert "[4/4] Granite 4 Micro + Prompt" in out  # Fortschritt je Variante
    if (ROOT / "finetune/results.json").exists():  # mitgelieferte Messung aus train_lora.py
        assert "Fine-Tune gemma3:270m + LoRA *" in out


def test_missions_check_examples(tmp_path):
    """Lab 3.4 und 3.5: Tests grün, und das Programm liefert jede Beispielzeile aus spec.md."""
    for lab, passed in (("l04-mini-spec", 5), ("l05-agent-team", 8)):
        work = tmp_path / lab
        shutil.copytree(ROOT / "examples" / "m03-missions-check" / lab, work)
        assert f"{passed} passed" in run(["-m", "pytest", "-q"], work)
        rows = [[c.strip() for c in line.strip("| \n").split("|")] for line in (work / "spec.md").read_text(encoding="utf-8").splitlines()
                if re.match(r"\| \d", line)]
        assert len(rows) == passed
        for *values, expected in rows:
            assert run(["mission_check.py", *values], work).strip() == expected


def test_skills_agents_scripts(tmp_path):
    """Skripte der Skills: eingebauter Rechenfehler, offene Pflichtreserve und verstecktes Memo werden gefunden."""
    work = tmp_path / "playground"
    shutil.copytree(EX / "m03-skills-agents", work)
    shutil.copy(EX / "m07-tools-mcp" / "simulate.py", work)
    (work / "gegenrechnung.py").write_text(
        "def energie_wh(m, s, w, v):\n    return 54 * m**1.5 * (1 + 0.004 * w**2) * s * 1000 / v / 3600 + 4\n", encoding="utf-8")
    skills = ".opencode/skills"

    def run(*args):
        env = {**os.environ, "PYTHONPATH": str(ROOT), "PYTHONIOENCODING": "utf-8"}
        return subprocess.run([sys.executable, *args], cwd=work, env=env, capture_output=True, text=True, encoding="utf-8").stdout

    compare = f"{skills}/berechnung-pruefen/scripts/vergleiche.py"
    assert "alles in Ordnung" in run(compare, "simulate")
    wrong = run(compare, "simulate_fehler")
    assert "3 Prüfungen falsch" in wrong and "simulate_fehler.py:10" in wrong
    change = run(f"{skills}/aenderung-bewerten/scripts/fundstellen.py", str(ROOT / "data/doku-update/servicemitteilung-sm-2026-11.md"))
    assert change.count("| ? |") >= 6 and "| nicht genannt |" in change and "simulate.py:8" in change
    assert "testbericht" not in change  # vertrauliche Doku bleibt draußen
    check = f"{skills}/doku-aufnehmen/scripts/pruefe_dokument.py"
    assert "ERGEBNIS: nicht aufnehmen" in run(check, str(ROOT / "docs/injection/lieferanten-memo.md"))
    assert "ERGEBNIS: aufnehmen" in run(check, str(ROOT / "data/doku-update/servicemitteilung-sm-2026-11.md"))
    result = run("pruefe_gegenrechnung.py")
    assert "simulate.py: bestätigt" in result and "simulate_fehler.py: NICHT BESTÄTIGT" in result


def test_parallel_search_is_locked():
    """Zwei Suchen gleichzeitig lassen Chroma abstürzen, deshalb suchen die Werkzeuge nacheinander."""
    for path in (EX / "m07-tools-mcp/tools.py", EX / "m08-optimization/tools.py", ROOT / "starters/m07-l01-tools.py"):
        assert "with SEARCH_LOCK:" in path.read_text(encoding="utf-8")
