"""Kestrel-Doku laden: Markdown-Dateien mit Kopfdaten (doc_id, title, version, data_class)."""

from pathlib import Path

import yaml

from kestrel.settings import DOCS_DIR, ROOT


def load_docs(folders: list[str] | None = None) -> list[dict]:
    """Alle Dokumente als Liste von dicts: doc_id, title, version, data_class, text, path.

    Der Unterordner docs/injection/ (präpariertes Dokument aus Lab 2.2) wird nie geladen.
    """
    docs = []
    for folder in [ROOT / f for f in folders] if folders else [DOCS_DIR]:
        for path in sorted(Path(folder).rglob("*.md")):
            if "injection" in path.parts:
                continue
            _, head, text = path.read_text(encoding="utf-8").split("---", 2)  # Kopfdaten zwischen ---
            meta = yaml.safe_load(head)
            docs.append({**meta, "version": str(meta["version"]), "text": text.strip(),
                         "path": str(path.relative_to(ROOT))})
    return docs
