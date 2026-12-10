# Datenregel KestrelGPT

Diese Regel legt fest, welche Daten an welches Modell gehen dürfen. Sie gilt für Prompts, Dokumente, Logs, Embeddings und Tool-Aufrufe.

| Datenklasse | Beispiele | Erlaubtes Ziel | Endpunkt im Code |
| --- | --- | --- | --- |
| oeffentlich | Produktblatt, Pressetexte | Cloud und lokal | `cloud` |
| intern | Betriebshandbuch, Grenzwerte, Kurs-Code | Cloud und lokal | `cloud` |
| vertraulich | Wartungsberichte, Testberichte | nur lokales Modell im eigenen Netz | `local` |
| geheim | Konzeptstudien, Verträge | kein Modell | Anfrage wird abgelehnt (`PolicyError`) |

Regeln:

1. Die Datenklasse steht in den Kopfdaten jedes Dokuments (`data_class`).
2. Enthält eine Anfrage mehrere Dokumente, gilt die strengste Klasse.
3. Unbekannte Klassen werden wie „geheim" behandelt.
4. Logs enthalten bei „vertraulich" keine Fragetexte, nur Kennzahlen.
