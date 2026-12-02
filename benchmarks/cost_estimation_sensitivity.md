# Kostenschätzungs-Sensitivität – synthetischer Test

30 Stimmen, vier Projekte und Budget 90. Die Kosten von p0, p2 und p3 bleiben bei 23, 27 und 32. Nur die gemeldeten Kosten von p1 werden variiert.

| Gemeldete Kosten p1 | Auswahl | Gesamtkosten | Restbudget |
|---:|---|---:|---:|
| 22 | p0, p3, p1 | 77 | 13 |
| 24 | p0, p3, p2 | 82 | 8 |

Eine Kostendifferenz von nur zwei Einheiten zwischen 22 und 24 verändert, welches Projekt ausgewählt wird. Der vollständige Sweep 15–42 steht in der CSV.

**Produktanforderung:** Kostenschätzungen müssen vor der Abstimmung fachlich plausibilisiert werden. Nachträgliche Änderungen brauchen einen dokumentierten Prozess; wenn sich Kosten wesentlich ändern, darf die Anwendung nicht stillschweigend mit alten Stimmen neu rechnen. Es braucht klare Regeln für Nachkalkulation, Projektanpassung und gegebenenfalls erneute Abstimmung.

Reproduktion: `PYTHONPATH=. python scripts/cost_estimation_sensitivity.py`.
