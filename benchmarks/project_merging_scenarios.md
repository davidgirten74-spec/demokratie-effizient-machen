# Projektzusammenlegung – synthetischer Test

35 Stimmzettel, vier Projekte und Budget 45. p0 (Kosten 14, 8 Zustimmungen) und p1 (Kosten 17, 15 Zustimmungen) werden als ein gemeinsames Vorhaben mit Kosten 31 und der Vereinigungsmenge ihrer Unterstützer zusammengeführt.

| Szenario | Auswahl | Kosten | Restbudget |
|---|---|---:|---:|
| p0 und p1 getrennt | p1, p3, p2 | 37 | 8 |
| p0 und p1 zusammengeführt | p3, p0+p1 | 41 | 4 |

Die Zusammenlegung ändert die Auswahl: p0+p1 wird als gemeinsames Projekt ausgewählt, p2 fällt heraus. Die Kosten steigen von 37 auf 41. Die höhere kombinierte Unterstützerzahl kann Reihenfolge und Auswahl beeinflussen.

Synthetischer Sensitivitätstest. Eine Zusammenlegung ist nur dann sachlich richtig, wenn die Projekte tatsächlich ein gemeinsames, nicht unabhängig umsetzbares Vorhaben darstellen. Die Moderation muss fachlich begründen und dokumentieren, wann Projekte zusammengeführt werden.

Reproduktion: `PYTHONPATH=. python scripts/project_merging_scenario.py`.
