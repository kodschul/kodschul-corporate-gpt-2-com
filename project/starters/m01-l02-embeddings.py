# Starter Lab 1.2 – kopieren nach: playground/embeddings.py
"""Lab 1.2: Embeddings. Sätze werden zu Vektoren; ähnliche Bedeutung = ähnliche Richtung.

Start:  python embeddings.py   (braucht Ollama mit dem Modell aus EMBED_MODEL)
"""

import math
import os

from dotenv import find_dotenv, load_dotenv
from openai import OpenAI

load_dotenv(find_dotenv(usecwd=True))
client = OpenAI(base_url=os.getenv("LOCAL_BASE_URL", "http://localhost:11434/v1"), api_key="ollama")
model = os.getenv("EMBED_MODEL", "granite-embedding:278m")

SENTENCES = [
    "Akku leer",
    "Batterie entladen",
    "Wind zu stark für den Start",
    "Böen über dem Grenzwert",
    "Kaffeemaschine defekt",
]


def cosine(a: list[float], b: list[float]) -> float:
    """Kosinus-Ähnlichkeit: 1 = gleiche Richtung, 0 = nichts gemeinsam."""
    # TODO(Aufgabe 4): Skalarprodukt geteilt durch das Produkt der Längen
    #   dot = sum(x * y for x, y in zip(a, b)), Länge = math.sqrt(sum(x * x for x in a))
    return 0.0


response = client.embeddings.create(model=model, input=SENTENCES)
vectors = [item.embedding for item in response.data]
print(f"Modell: {model} · {len(vectors[0])} Zahlen je Satz\n")

# Ähnlichkeitsmatrix: jede Zeile gegen jede Spalte
print(" " * 30 + "".join(f"{i + 1:>7}" for i in range(len(SENTENCES))))
for i, sentence in enumerate(SENTENCES):
    row = "".join(f"{cosine(vectors[i], v):7.2f}" for v in vectors)
    print(f"{i + 1} {sentence:<28}{row}")
