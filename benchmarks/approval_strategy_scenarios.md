# Strategische Approval-Ballot-Strategien

Synthetischer 40-Stimmen-Fall mit vier Projekten, Kosten 19/22/15/34 und Budget 73.

| Verhalten | Geänderte Stimmen | Ausgewählte Projekte | Gesamtkosten | Restbudget |
|---|---:|---|---:|---:|
| Ausgangsprofil | 0 | p3, p0, p2 | 68 | 5 |
| Selektive Zustimmung / Zurückhalten von p3 | 4 Stimmen entfernen p3 aus ihrer Zustimmung | p0, p1, p2 | 56 | 17 |
| Überinklusive Zustimmung | 5 Stimmen fügen p1 zusätzlich hinzu | p1, p0, p2 | 56 | 17 |

Änderungen an 4/40 Stimmzetteln (10 %) bzw. zusätzliche Zustimmungen auf 5/40 Stimmzetteln (12,5 %) reichen in diesem konstruierten Profil aus, um die Auswahlmenge zu ändern. Die Budgetauslastung sinkt zugleich von 68/73 auf 56/73.

Das beweist nicht, dass strategische Stimmabgabe immer erfolgreich ist. Es zeigt, dass Approval-Stimmzettel nicht als vollständig wahrheitsgemäße Präferenzangaben vorausgesetzt werden dürfen. Synthetisches Szenario, kein realer Bürgerdatensatz.

Reproduktion: `PYTHONPATH=. python scripts/approval_strategy_scenarios.py`.
