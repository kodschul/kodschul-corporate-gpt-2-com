---
name: mini-spec
description: Schreibt aus einer Idee eine einseitige Mini-Spec (spec.md) mit Regeln, Grenzwerten, Einheiten und Beispielen. Immer verwenden, bevor ein Programm oder eine neue Prüfregel gebaut wird.
---

# Mini-Spec für technische Prüfregeln

1. Lies die Idee. Schreibe noch keinen Code.
2. Lege `spec.md` an, höchstens eine Seite, mit genau diesen Abschnitten: Ziel, Eingaben, Regeln, Beispiele, Nicht dabei, Fertig wenn.
3. Nenne zu jeder Eingabe die Einheit.
4. Schreibe unter Beispiele eine Tabelle mit mindestens vier Zeilen: Eingabewerte als Zahlen und die genaue Ausgabe. Mindestens zwei Fälle sind erlaubt, mindestens zwei verboten.
5. Höre danach auf und frage: „Ist die Spec freigegeben?“ Baue erst nach einem Ja.
6. Öffne vor dem Schreiben jede genannte Datei mit dem Werkzeug `read`. Schreibe jeden Grenzwert mit Zahl, Einheit und Dateiname unter Regeln und prüfe jede Beispielzeile gegen diese Zahlen.
