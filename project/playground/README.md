# playground – Arbeitsordner

Hier wird in allen Labs gearbeitet. Der Ordner startet leer (nur diese Datei); Inhalte werden nicht versioniert.

```bash
cd playground
cp ../starters/m01-l01-config.yaml config.yaml      # Lab 1.1: erste zwei Dateien
cp ../starters/m01-l01-hello_llm.py hello_llm.py
python hello_llm.py
```

- **Starter:** Zu jedem Lab liegt in `../starters/` eine Datei `mNN-lNN-<name>`. Sie wird in diesen Ordner kopiert (Zielname steht im Dateikopf) und läuft sofort; Lücken sind mit `TODO(Aufgabe n)` markiert.
- **Wiedereinstieg im Modul:** die fertige Datei aus `../examples/<modul>/` hierher kopieren.
- **Wiedereinstieg zu Modulbeginn:** den ganzen Stand des vorigen Moduls kopieren, z. B. vor Modul 5: `cp -r ../examples/m04-rag/. .`
