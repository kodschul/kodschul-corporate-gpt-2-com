"""Ein Zugang zu allen Modellen über die OpenAI-kompatible API (ab Lab 2.1).

    chat(messages, endpoint="cloud")  -> Answer mit .text, .prompt_tokens, .completion_tokens, .seconds
    embed(["Text", ...])              -> Vektoren vom lokalen Embedding-Modell (Ollama)

Endpunkte (Werte aus .env):
    local        lokales Arbeitsmodell (Ollama, LOCAL_MODEL = granite4:micro)
    judge_local  zweites lokales Modell (Ollama, LOCAL_JUDGE_MODEL = gemma3:1b)
    cloud        Arbeitsmodell der Cloud (OpenRouter, CLOUD_MODEL)
    cloud_small  kleines Cloud-Modell (CLOUD_MODEL_SMALL)
    reasoning    Reasoning-Modell (CLOUD_MODEL_REASONING)

Mit LLM_MODE=replay antwortet statt eines Modells kestrel/replay (offline, ohne Key).
"""

import time
from dataclasses import dataclass, field

from openai import OpenAI

from kestrel.settings import env, replay

ENDPOINTS = {  # Endpunkt: (Variable Adresse, Variable Modell)
    "local": ("LOCAL_BASE_URL", "LOCAL_MODEL"),
    "judge_local": ("LOCAL_BASE_URL", "LOCAL_JUDGE_MODEL"),
    "cloud": ("CLOUD_BASE_URL", "CLOUD_MODEL"),
    "cloud_small": ("CLOUD_BASE_URL", "CLOUD_MODEL_SMALL"),
    "reasoning": ("CLOUD_BASE_URL", "CLOUD_MODEL_REASONING"),
}


# Summe aller chat()-Aufrufe, z. B. für Vergleiche in Lab 7.1
TOTAL = {"tokens": 0, "seconds": 0.0}


@dataclass
class Answer:
    text: str
    model: str
    prompt_tokens: int
    completion_tokens: int
    seconds: float
    tool_calls: list = field(default_factory=list)


def client(endpoint: str = "cloud"):
    """(Client, Modellname) für einen Endpunkt."""
    url_var, model_var = ENDPOINTS[endpoint]
    if replay():
        from kestrel.replay import ReplayClient
        return ReplayClient(endpoint), env(model_var)
    is_local = endpoint in ("local", "judge_local")

    key = "ollama" if is_local else env(
        "CLOUD_API_KEY")  # Ollama prüft den Key nicht
    if not key:
        raise SystemExit(
            "CLOUD_API_KEY fehlt in .env (OpenRouter). Key eintragen oder LLM_MODE=replay setzen.")
    return OpenAI(base_url=env(url_var), api_key=key, timeout=300), env(model_var)


def chat(messages: list[dict], endpoint: str = "cloud", model: str | None = None, **options) -> Answer:
    """Chat-Anfrage senden. options z. B. temperature, response_format, tools.
    model: anderes Modell am selben Endpunkt, z. B. chat(..., "local", model="gemma3:270m")."""
    api, default_model = client("cloud")
    if endpoint not in ("local", "judge_local"):
        # OpenRouter: nur Anbieter nutzen, die Prompts nicht speichern oder zum Training verwenden
        options.setdefault("extra_body", {}).setdefault(
            "provider", {"data_collection": "deny"})
    start = time.perf_counter()
    response = api.chat.completions.create(
        model=model or default_model, messages=messages, **options)
    seconds = getattr(response, "replay_seconds",
                      None) or time.perf_counter() - start
    message = response.choices[0].message
    TOTAL["tokens"] += response.usage.prompt_tokens + \
        response.usage.completion_tokens
    TOTAL["seconds"] += seconds
    return Answer(message.content or "", model or default_model, response.usage.prompt_tokens,
                  response.usage.completion_tokens, round(seconds, 2), list(message.tool_calls or []))


def embed(texts: list[str]) -> list[list[float]]:
    """Texte in Vektoren umwandeln (lokales Embedding-Modell EMBED_MODEL über Ollama)."""
    if replay():
        from kestrel.replay import fake_embed
        return fake_embed(texts)
    api = OpenAI(base_url=env("CLOUD_BASE_URL"),
                 api_key=env("CLOUD_API_KEY"), timeout=300)
    response = api.embeddings.create(
        model=env("CLOUD_EMBED_MODEL"), input=texts)
    return [item.embedding for item in response.data]
