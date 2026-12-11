# Missions-Check: fertige Stände

Was in Lab 3.3 bis 3.5 gebaut wird: ein kleines Programm, das vor dem Start sagt, ob eine Mission mit der Drohne KX-4 erlaubt ist.

```text
$ python mission_check.py 6 5.8
Erlaubt
$ python mission_check.py 14 5.8
Nicht erlaubt: Wind 14 m/s über dem Grenzwert 12 m/s
$ python mission_check.py 10 5.8 12          # ab Lab 3.5: dritter Wert = Reisegeschwindigkeit
Nicht erlaubt: Wind 10 m/s zu stark für 12 m/s Reisegeschwindigkeit
```

## Weg von der Idee zum Programm

| Schritt | Wer arbeitet | Auftrag | Ergebnis | Stand |
| --- | --- | --- | --- | --- |
| 1. Skill schreiben | Mensch | Lücken in `SKILL.md` füllen | Anleitung für Mini-Specs | [`l03-own-skill/`](l03-own-skill/) |
| 2. Spec erzeugen | opencode mit Skill `mini-spec` | „Nutze den Skill mini-spec. Idee: …" | `spec.md` mit Regeln und Beispielen | [`l03-own-skill/`](l03-own-skill/) |
| 3. Spec freigeben | Mensch | Zahlen prüfen | gemeinsame `spec.md` | [`l04-mini-spec/`](l04-mini-spec/) |
| 4. Tests schreiben | opencode | ein Test je Beispielzeile | `test_mission_check.py`, rot | [`l04-mini-spec/`](l04-mini-spec/) |
| 5. Code schreiben | opencode | bis alle Tests grün sind | `mission_check.py`, 5 passed | [`l04-mini-spec/`](l04-mini-spec/) |
| 6. Neue Regel testen | Subagent `tester` | fehlende Tests ergänzen | 3 failed, 5 passed | [`l05-agent-team/`](l05-agent-team/) |
| 7. Neue Regel bauen | Subagent `builder` | bis alle Tests grün sind | 8 passed | [`l05-agent-team/`](l05-agent-team/) |
| 8. Prüfen | Subagent `reviewer` | gegen `spec.md` prüfen | [`bericht-reviewer.md`](l05-agent-team/bericht-reviewer.md) | [`l05-agent-team/`](l05-agent-team/) |
| 9. Freigeben | Mensch | Bericht und Tests ansehen | Entscheidung | – |

Alle Prompts im Wortlaut: [`../../starters/PROMPTS.md`](../../starters/PROMPTS.md).

## Dateien

| Datei | Aufgabe |
| --- | --- |
| `grenzwerte.yaml` | erlaubte Werte, die einzige Stelle für Zahlen |
| `AGENTS.md` | Regeln, die opencode in diesem Ordner immer beachtet |
| `opencode.json` | Modell und Rechte: ändern und Befehle nur nach Rückfrage, `pytest` ohne |
| `.opencode/skills/mini-spec/SKILL.md` | Skill: aus einer Idee wird eine Mini-Spec |
| `.opencode/agents/*.md` | die drei Rollen `tester`, `builder`, `reviewer` (nur `l05-agent-team/`) |
| `spec.md` | was gebaut wird, mit Beispielen |
| `spec-ohne-skill.md`, `spec-aufgabe3.md` | aufgezeichnete Ergebnisse ohne Skill und mit unfertigem Skill, beide mit erfundenen Werten (nur `l03-own-skill/`) |

## Aufholen

Im Ordner `missions-check/` den fertigen Stand eines Labs übernehmen, z. B. nach Lab 3.4:

```bash
cp -r ../examples/m03-missions-check/l04-mini-spec/. .
```
