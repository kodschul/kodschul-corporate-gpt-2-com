# Starter Lab 2.3 – kopieren nach: playground/router.py
"""Lab 2.3: Router "Datenklasse -> Endpunkt" nach DATA_POLICY.md. Alle weiteren Labs nutzen ihn.

Start:  python router.py   (testet drei Dokumente)
"""

ROUTES = {
    "oeffentlich": "cloud",
    # TODO(Aufgabe 2): "intern" und "vertraulich" laut DATA_POLICY.md eintragen
}


class PolicyError(Exception):
    """Die Daten dürfen an kein Modell gehen."""


def route(data_class: str) -> str:
    """Endpunkt für eine Datenklasse; 'geheim' und Unbekanntes werden abgelehnt."""
    # TODO(Aufgabe 3): Ist data_class nicht in ROUTES (z. B. "geheim"), PolicyError auslösen
    return ROUTES.get(data_class, "TODO: Klasse fehlt in ROUTES")


if __name__ == "__main__":
    from kestrel.docs import load_docs

    for doc in load_docs():
        if doc["doc_id"] in ("kx4-grenzwerte", "wartungsbericht-2026-03", "kx5-konzeptstudie"):
            try:
                target = route(doc["data_class"])
            except PolicyError as error:
                target = f"abgelehnt: {error}"
            print(f"{doc['doc_id']:<26} {doc['data_class']:<12} -> {target}")
