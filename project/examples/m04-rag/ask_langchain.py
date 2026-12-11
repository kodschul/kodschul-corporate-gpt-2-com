"""Lab 4.2, Variante mit LangChain: dieselbe RAG-Pipeline wie ask.py, gebaut aus LangChain-Bausteinen.

Nutzt denselben Index (chroma/ aus ingest.py), dieselben Filter, denselben Systemprompt und den Router aus Lab 2.3.
Start:  python ask_langchain.py "Wie hoch ist die maximale Startmasse der KX-4?"
Ohne Key: zuerst  python -m kestrel.replay.server &  dann  LLM_MODE=replay python ask_langchain.py "…"
"""

import os
import sys
import time

from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from kestrel.settings import env, replay
from router import route

SYSTEM = ("Du bist KestrelGPT. Beantworte die Frage nur mit den nummerierten Quellen, antworte in ganzen Sätzen und setze die Quelle als [n] ans Satzende. "
          "Steht die Antwort nicht in den Quellen, antworte genau: Steht nicht in der Doku.")
CLASSES = ["oeffentlich", "intern", "vertraulich"]  # von offen nach streng
REPLAY_URL = os.getenv("REPLAY_URL", "http://127.0.0.1:11500/v1")  # Replay-Server statt Ollama/OpenRouter


def llm(endpoint: str) -> ChatOpenAI:
    """Chatmodell als LangChain-Baustein; dieselben Adressen und Modelle wie kestrel.llm."""
    local = endpoint == "local"
    model = env("LOCAL_MODEL" if local else "CLOUD_MODEL")
    if replay():
        return ChatOpenAI(model=model, base_url=REPLAY_URL, api_key="replay", temperature=0)
    if local:
        return ChatOpenAI(model=model, base_url=env("LOCAL_BASE_URL"), api_key="ollama", temperature=0)
    return ChatOpenAI(model=model, base_url=env("CLOUD_BASE_URL"), api_key=env("CLOUD_API_KEY"), temperature=0,
                      extra_body={"provider": {"data_collection": "deny"}})  # OpenRouter: kein Speichern, kein Training


embeddings = OpenAIEmbeddings(model=env("EMBED_MODEL"), base_url=REPLAY_URL if replay() else env("LOCAL_BASE_URL"),
                              api_key="ollama", check_embedding_ctx_length=False)  # Text direkt senden, nicht vorab zerlegen
store = Chroma(collection_name="kestrel", persist_directory="chroma", embedding_function=embeddings)
prompt = ChatPromptTemplate.from_messages([("system", SYSTEM), ("user", "Quellen:\n{sources}\n\nFrage: {question}")])


def answer(question: str, top_k: int = 4) -> dict:
    where = {"$and": [{"data_class": {"$in": CLASSES}}, {"latest": True}]}  # wie ask.py: nur neueste Version
    hits = store.similarity_search(question, k=top_k, filter=where)  # Retriever-Schritt
    sources = "\n\n".join(f"[{n}] {d.metadata['title']}, {d.metadata['section']}\n{d.page_content}"
                          for n, d in enumerate(hits, 1))
    strictest = max((d.metadata["data_class"] for d in hits), key=CLASSES.index, default="oeffentlich")
    endpoint = "local" if route(strictest) == "local" else "cloud"  # Router aus Lab 2.3
    chain = prompt | llm(endpoint)  # LangChain-Kette: Prompt-Vorlage -> Modell
    start = time.perf_counter()
    reply = chain.invoke({"sources": sources, "question": question})
    return {"text": reply.content, "endpoint": endpoint, "seconds": round(time.perf_counter() - start, 2),
            "sources": [f"[{n}] {d.metadata['doc_id']} v{d.metadata['version']} – {d.metadata['section']}"
                        for n, d in enumerate(hits, 1)]}


if __name__ == "__main__":
    result = answer(sys.argv[1] if len(sys.argv) > 1 else "Wie hoch ist die maximale Startmasse der KX-4?")
    print(result["text"])
    print(f"\nQuellen ({result['endpoint']}, {result['seconds']} s, LangChain):")
    print("\n".join(result["sources"]))
