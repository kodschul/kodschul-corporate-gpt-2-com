"""Einstellungen: .env (Adressen, Modelle, Key) und config.yaml (Arbeitsordner) laden."""

import os
from pathlib import Path

import yaml
from dotenv import find_dotenv, load_dotenv

ROOT = Path(__file__).resolve().parent.parent  # Projektordner output/project
DOCS_DIR = ROOT / "docs"
DATA_DIR = ROOT / "data"

# Standardwerte, falls .env fehlt (Cloud: OpenRouter, Modell-IDs geprüft am 10.12.2026)
DEFAULTS = {
    "LLM_MODE": "live",
    "LOCAL_BASE_URL": "http://localhost:11434/v1",
    "LOCAL_MODEL": "granite4:micro",
    "LOCAL_JUDGE_MODEL": "gemma3:1b",
    "EMBED_MODEL": "granite-embedding:278m",
    "CLOUD_BASE_URL": "https://openrouter.ai/api/v1",
    "CLOUD_MODEL": "mistralai/mistral-small-2603",
    "CLOUD_MODEL_SMALL": "mistralai/ministral-8b-2512",
    "CLOUD_MODEL_REASONING": "openai/gpt-oss-120b",
}

load_dotenv(find_dotenv(usecwd=True))  # .env vom aktuellen Ordner aufwärts
load_dotenv(ROOT / ".env")  # sonst die .env im Projektordner
os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")  # MLflow-Hinweis beim Import unterdrücken


def env(name: str) -> str:
    """Wert aus .env bzw. Umgebung, sonst Standardwert."""
    return os.getenv(name) or DEFAULTS.get(name, "")


def replay() -> bool:
    """True, wenn LLM_MODE=replay: aufgezeichnete Antworten statt echter Modelle."""
    return env("LLM_MODE").lower() == "replay"


def load_config(path: str = "config.yaml") -> dict:
    """config.yaml aus dem aktuellen Ordner lesen (sonst aus dem Projektordner)."""
    file = Path(path) if Path(path).exists() else ROOT / "config.yaml"
    return yaml.safe_load(file.read_text(encoding="utf-8"))


def load_data(name: str):
    """YAML-Datei aus data/ lesen, z. B. load_data("missions.yaml")."""
    return yaml.safe_load((DATA_DIR / name).read_text(encoding="utf-8"))
