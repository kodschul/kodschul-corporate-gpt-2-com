# Starter Lab 1.3 – kopieren nach: playground/reasoning.py
"""Lab 1.3: Reasoning-Stufen vergleichen. Mehr Denk-Tokens = langsamer und teurer, oft genauer.

Start:  python reasoning.py   (Cloud-Reasoning-Modell aus CLOUD_MODEL_REASONING, OpenRouter)
"""

import os
import sys
import time

from dotenv import find_dotenv, load_dotenv
from openai import OpenAI

load_dotenv(find_dotenv(usecwd=True))
if not os.getenv("CLOUD_API_KEY"):
    sys.exit("CLOUD_API_KEY fehlt in .env. Key von OpenRouter eintragen.")
client = OpenAI(base_url=os.getenv("CLOUD_BASE_URL", "https://openrouter.ai/api/v1"), api_key=os.getenv("CLOUD_API_KEY"))
model = os.getenv("CLOUD_MODEL_REASONING", "openai/gpt-oss-120b")

TASK = ("Eine Drohne braucht im Flug 863 W. Nutzbar sind 288 Wh. Wie viele Minuten fliegt sie, "
        "und wie viele Kilometer schafft sie bei 12 m/s? Antworte mit zwei Zahlen und kurzem Rechenweg.")

for effort in ["low"]:  # TODO(Aufgabe 4): Stufe "high" ergänzen und vergleichen
    start = time.perf_counter()
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": TASK}],
        extra_body={"reasoning": {"effort": effort},          # OpenRouter: Reasoning-Stufe
                    "provider": {"data_collection": "deny"}},  # nur Anbieter ohne Datenspeicherung
    )
    seconds = time.perf_counter() - start
    usage = response.usage
    details = usage.completion_tokens_details
    thinking = details.reasoning_tokens if details and details.reasoning_tokens else 0
    print(f"== Stufe {effort}: {seconds:.1f} s · {usage.completion_tokens} Ausgabe-Tokens, davon {thinking} Denk-Tokens")
    print(response.choices[0].message.content.strip(), "\n")
print("Richtig: 288 Wh / 863 W = 0,3337 h = 20,02 min = 1201 s; 1201 s × 12 m/s = 14 412 m ≈ 14,4 km")
