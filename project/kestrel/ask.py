"""Lab 4.2: KestrelGPT fragen: Frage einbetten -> ähnlichste Abschnitte -> Antwort mit Quellen.

Start:  python ask.py "Wie hoch ist die maximale Startmasse der KX-4?"
        python ask.py "…" --alle-versionen     (ohne Versionsfilter, zeigt den Versionsfehler)
"""

import sys

import chromadb

from kestrel.llm import chat, embed
from .router import route

SYSTEM = ("Du bist KestrelGPT. Beantworte die Frage nur mit den nummerierten Quellen, antworte in ganzen Sätzen und setze die Quelle als [n] ans Satzende. "
          "Steht die Antwort nicht in den Quellen, antworte genau: Steht nicht in der Doku.")
CLASSES = ["oeffentlich", "intern", "vertraulich"]  # von offen nach streng


def search(question: str, top_k: int = 4, version: str | None = "latest", data_class_max: str = "vertraulich") -> list[dict]:
    """Die top_k ähnlichsten Abschnitte, gefiltert nach Datenklasse und Version."""
    where = {"data_class": {
        "$in": CLASSES[: CLASSES.index(data_class_max) + 1]}}
    if version == "latest":  # nur die neueste Version jedes Dokuments
        where = {"$and": [where, {"latest": True}]}
    collection = chromadb.PersistentClient(
        path="chroma").get_collection("kestrel")
    found = collection.query(query_embeddings=embed(
        [question]), n_results=collection.count(), where=where)

    ranked = sorted(zip(found["distances"][0], found["ids"][0], found["documents"][0], found["metadatas"][0]),
                    # gleicher Abstand: feste Reihenfolge nach Chunk-ID
                    key=lambda hit: (round(hit[0], 6), hit[1]))

    print(ranked)

    return [{"text": text, **meta} for _, _, text, meta in ranked[:top_k]]


def answer(question: str, version: str | None = "latest", data_class_max: str = "vertraulich",
           system: str = SYSTEM, endpoint: str = "cloud", top_k: int = 4) -> dict:
    hits = search(question, top_k, version, data_class_max)

    sources = "\n\n".join(
        f"[{n}] {h['title']}, {h['section']}\n{h['text']}" for n, h in enumerate(hits, 1))
    strictest = max((h["data_class"] for h in hits),
                    key=CLASSES.index, default="oeffentlich")
    if route(strictest) == "local":  # Router aus Lab 2.3: vertraulich bleibt lokal
        endpoint = "local"
    reply = chat([{"role": "system", "content": system},
                  {"role": "user", "content": f"Quellen:\n{sources}\n\nFrage: {question}"}], endpoint, temperature=0)
    return {"text": reply.text, "endpoint": endpoint, "seconds": reply.seconds,
            "tokens": reply.prompt_tokens + reply.completion_tokens, "source_text": hits[0]["text"] if hits else "",
            "sources": [f"[{n}] {h['doc_id']} v{h['version']} – {h['section']}" for n, h in enumerate(hits, 1)]}


if __name__ == "__main__":
    question = sys.argv[1] if len(
        sys.argv) > 1 else "Wie hoch ist die maximale Startmasse der KX-4?"
    version = None if "--alle-versionen" in sys.argv else "latest"
    version = None
    result = answer(question, version=version)
    print(result["text"])
    print(f"\nQuellen ({result['endpoint']}, {result['seconds']} s):")
    print("\n".join(result["sources"]))
