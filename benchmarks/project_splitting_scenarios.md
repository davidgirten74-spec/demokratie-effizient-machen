# Projektaufspaltung – synthetischer Test

30 Stimmzettel, vier Projekte und Budget 90. Ein Projekt p1 mit Kosten 26 und sechs Zustimmungen wird in zwei Teilprojekte p1a und p1b zu je 13 aufgeteilt; dieselben sechs Personen stimmen beiden Teilprojekten zu.

| Szenario | Auswahl | Kosten | Restbudget |
|---|---|---:|---:|
| Ursprüngliches p1 | p0, p3, p2 | 82 | 8 |
| p1 aufgeteilt | p0, p3, p1a, p1b | 81 | 9 |

Die Aufspaltung ändert die Zusammensetzung der Auswahl: p2 wird verdrängt und beide Teilprojekte werden ausgewählt. Die Gesamtkosten bleiben ähnlich. Das ist eine Sensitivität gegenüber künstlicher Projektzerlegung, nicht zwingend ein Fehler, wenn die Teilprojekte tatsächlich unabhängig und separat umsetzbar sind.

**Produktanforderung:** Kommunale Projektmoderation muss zusammenhängende oder doppelte Vorhaben erkennen, Projektzusammenhänge offenlegen und gegebenenfalls Teilprojekte als ein gemeinsames Vorhaben behandeln. Solche Zusammenfassungen dürfen nicht allein durch den Algorithmus entschieden werden.

Reproduktion: `PYTHONPATH=. python scripts/project_splitting_scenario.py`.
