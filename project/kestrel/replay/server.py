"""Replay-Server: OpenAI-kompatible Adresse für Lab 1.1–1.3 ohne Netz und ohne Key (Offline-Fallback, Tests).

Start:  python -m kestrel.replay.server           ->  http://127.0.0.1:11500/v1
Danach in .env:  LOCAL_BASE_URL=http://127.0.0.1:11500/v1  bzw.  CLOUD_BASE_URL=... und CLOUD_API_KEY=replay
"""

import os
import time

from fastapi import FastAPI, Request

from kestrel.replay import ReplayClient, fake_embed
from kestrel.settings import env

app = FastAPI(title="KestrelGPT Replay")


def endpoint_for(model: str) -> str:
    """Endpunktname zu einem Modellnamen aus der .env (bestimmt das Replay-Profil)."""
    for name, var in [("cloud", "CLOUD_MODEL"), ("cloud_small", "CLOUD_MODEL_SMALL"), ("reasoning", "CLOUD_MODEL_REASONING"),
                      ("local", "LOCAL_MODEL"), ("judge_local", "LOCAL_JUDGE_MODEL")]:
        if model == env(var):
            return name
    return "cloud"


@app.post("/v1/chat/completions")
async def completions(request: Request) -> dict:
    body = await request.json()
    options = {k: v for k, v in body.items() if k not in ("model", "messages")}
    if "reasoning" in body:  # OpenRouter-Feld, im SDK als extra_body gesendet
        options["extra_body"] = {"reasoning": body["reasoning"]}
    r = ReplayClient(endpoint_for(body["model"])).chat.completions.create(body["model"], body["messages"], **options)
    time.sleep(r.replay_seconds)  # simulierte Laufzeit, damit Latenz und Tokens/s plausibel aussehen
    u, msg = r.usage, r.choices[0].message
    calls = [{"id": c.id, "type": "function", "function": {"name": c.function.name, "arguments": c.function.arguments}}
             for c in msg.tool_calls or []]
    message = {"role": "assistant", "content": msg.content, **({"tool_calls": calls} if calls else {})}
    return {"id": "replay", "object": "chat.completion", "model": body["model"],
            "choices": [{"index": 0, "finish_reason": "tool_calls" if calls else "stop", "message": message}],
            "usage": {"prompt_tokens": u.prompt_tokens, "completion_tokens": u.completion_tokens,
                      "total_tokens": u.prompt_tokens + u.completion_tokens,
                      "completion_tokens_details": {"reasoning_tokens": u.completion_tokens_details.reasoning_tokens}}}


@app.post("/v1/embeddings")
async def embeddings(request: Request) -> dict:
    body = await request.json()
    texts = [body["input"]] if isinstance(body["input"], str) else body["input"]
    return {"object": "list", "model": body["model"],
            "data": [{"object": "embedding", "index": i, "embedding": v} for i, v in enumerate(fake_embed(texts))]}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=int(os.getenv("REPLAY_PORT", "11500")))
