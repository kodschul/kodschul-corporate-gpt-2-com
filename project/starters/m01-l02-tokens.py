# Starter Lab 1.2 – kopieren nach: playground/tokens.py
"""Lab 1.2: Wie Modelle Text in Tokens zerlegen. Jeder Tokenizer zerlegt anders.

Start:  python tokens.py
Die Tokenizer werden beim ersten Start von Hugging Face geladen (danach aus dem Cache).
"""

from tokenizers import Tokenizer

TOKENIZERS = {
    "GPT-OSS": "openai/gpt-oss-20b",
    "Granite 4": "ibm-granite/granite-4.0-micro",
    "Gemma 3": "unsloth/gemma-3-1b-it",  # frei ladbare Kopie von google/gemma-3-1b-it (Original braucht Login)
}
SENTENCES = [
    "Die maximale Startmasse der KX-4 beträgt 6,5 kg.",
    "Windgeschwindigkeit über 12 m/s: Mission abbrechen!",
    "The maximum take-off mass of the KX-4 is 6.5 kg.",
    # TODO(Aufgabe 2): einen eigenen Fachsatz aus dem Arbeitsalltag ergänzen
]

for name, repo in TOKENIZERS.items():
    try:
        tokenizer = Tokenizer.from_pretrained(repo)
    except Exception as error:  # z. B. kein Netz oder gesperrtes Repo
        print(f"{name}: Tokenizer nicht ladbar ({type(error).__name__})\n")
        continue
    print(f"== {name} ({repo})")
    for sentence in SENTENCES:
        ids = tokenizer.encode(sentence, add_special_tokens=False).ids  # Text -> Token-Nummern
        pieces = [tokenizer.decode([i]).replace(" ", "_") for i in ids]  # Nummer -> lesbares Stück, _ = Leerzeichen
        print(f"{len(ids):3d} Tokens | {' · '.join(pieces)}")
    print()
