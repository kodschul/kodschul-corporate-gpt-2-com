"""Lab 4.1: Doku indexieren: laden -> an Überschriften zerlegen -> einbetten -> in Chroma speichern.

Start:  python ingest.py        (Index im Ordner chroma/ neu aufbauen)
        python ingest.py 100    (andere Chunk-Größe in Tokens, Erweiterung)
"""

import re
import sys

import chromadb

from kestrel.docs import load_docs
from kestrel.llm import embed
from kestrel.settings import load_config


def chunk(text: str, max_tokens: int) -> list[str]:
    """Text an Überschriften (## und ###) zerlegen; zu lange Abschnitte an Leerzeilen teilen."""
    sections = re.split(
        r"\n(?=#{2,3} )", text)  # vor jeder Überschrift trennen
    chunks = []
    for section in sections:
        if len(section) / 4 <= max_tokens:  # grobe Schätzung: 1 Token ≈ 4 Zeichen
            chunks.append(section.strip())
        else:
            chunks.extend(p.strip() for p in section.split(
                "\n\n") if p.strip())  # Tabellen bleiben ganz

    # FILTER

    return chunks


config = load_config()
max_tokens = int(sys.argv[1]) if len(
    sys.argv) > 1 else config.get("chunk_tokens", 400)
docs = load_docs(config.get("folders", ["docs"]))
newest = {}  # neueste Version je doc_id, für den Versionsfilter in Lab 4.2
for doc in docs:
    newest[doc["doc_id"]] = max(newest.get(doc["doc_id"], "0"), doc["version"])

texts, metadatas = [], []
for doc in docs:
    if doc["data_class"] == "geheim":  # DATA_POLICY.md: geheim geht in keinen Index
        print(f"übersprungen (geheim): {doc['doc_id']}")
        continue
    for part in chunk(doc["text"], max_tokens):
        # Titel hilft der Suche
        texts.append(f"{doc['title']} (Version {doc['version']})\n{part}")
        section = part.splitlines()[0].lstrip("# ")
        metadatas.append({"doc_id": doc["doc_id"], "title": doc["title"], "version": doc["version"],
                          "data_class": doc["data_class"], "section": section,
                          "latest": doc["version"] == newest[doc["doc_id"]]})

db = chromadb.PersistentClient(path="chroma")
if "kestrel" in [c.name for c in db.list_collections()]:
    db.delete_collection("kestrel")  # immer komplett neu aufbauen
collection = db.create_collection("kestrel", metadata={"hnsw:space": "cosine"})
collection.add(ids=[f"c{i}" for i in range(len(texts))],
               documents=texts, metadatas=metadatas, embeddings=embed(texts))

print(f"{len(docs)} Dokumente, {len(texts)} Chunks (max. {max_tokens} Tokens) in chroma/ gespeichert\n")
for i in (0, len(texts) // 2, len(texts) - 1):  # drei Beispiel-Chunks
    print(
        f"--- Chunk {i}: {metadatas[i]['doc_id']} v{metadatas[i]['version']} ({metadatas[i]['data_class']})")
    print(texts[i][:200].strip(), "…\n")
