# MES+ADD1U – systematische Sensitivitätsanalyse

## Methodik

- Synthetischer Baseline-Datensatz: 500 Stimmzettel, 30 Projekte, Seed 20261202.
- Baseline-Budget: 9.000 Einheiten; Baseline-Auswahl: 23 Projekte.
- Replikate je Faktorstufe: 10; insgesamt 150 Läufe.
- Unabhängig variierte Faktoren: Projektkostenschätzung (+/- 1/5/10 %), Zustimmungskanten (1/5/10 % der Baseline-Kanten zufällig umgeschaltet), Gesamtbudget (+/- 1/5/10 %).
- Feste Seeds machen alle Varianten reproduzierbar. Jaccard misst die Überschneidung der ausgewählten Projektmengen mit der Baseline.
- Die Läufe sind synthetische Sensitivitätstests, keine Prognose realer Abstimmungen und kein Fairnessbeweis.

## Kernergebnisse

- Bei Kostensteigerungen um 1 %, 5 % und 10 % änderte sich die Auswahl in 100 % der Replikate; bei Kostensenkungen um 1 % und 5 % in keinem Lauf. Bei -10 % lag die Änderungsrate bei 10 %.
- Eine Budgetsenkung um bereits 1 % änderte die Auswahl in allen 10 Replikaten. Budgeterhöhungen um 1 % und 5 % änderten die Auswahl in keinem Lauf; bei +10 % lag die Änderungsrate bei 100 %.
- Bei Zustimmungskanten-Perturbationen lag die Änderungsrate bei 30 % (1 %), 80 % (5 %) und 70 % (10 %). Die nicht monotone Folge ist bei endlichen, diskreten Szenarien und Zufallsstichproben möglich und darf nicht als allgemeines Gesetz interpretiert werden.
- Die Ergebnisse deuten auf Schwellenempfindlichkeit des konkreten synthetischen Ausgangsprofils hin: kleine Änderungen an Kosten oder Gesamtbudget können einzelne Projekte über die Finanzierbarkeitsgrenze bewegen.

## Zusammenfassung

| Faktor | Änderung | Richtung | Auswahländerung | Ø Jaccard | Min. Jaccard | Ø Budgetnutzung | Ø Reichweite |
|---|---:|---|---:|---:|---:|---:|---:|
| approval_edges | 1 % | toggle | 30.0 % | 0.975 | 0.917 | 99.41 % | 99.46 % |
| approval_edges | 5 % | toggle | 80.0 % | 0.933 | 0.917 | 98.78 % | 99.48 % |
| approval_edges | 10 % | toggle | 70.0 % | 0.926 | 0.840 | 98.31 % | 99.58 % |
| project_cost | 1 % | down | 0.0 % | 1.000 | 1.000 | 99.26 % | 99.40 % |
| project_cost | 1 % | up | 100.0 % | 0.917 | 0.917 | 99.44 % | 99.00 % |
| project_cost | 5 % | down | 0.0 % | 1.000 | 1.000 | 97.47 % | 99.40 % |
| project_cost | 5 % | up | 100.0 % | 0.925 | 0.917 | 98.60 % | 99.20 % |
| project_cost | 10 % | down | 10.0 % | 0.996 | 0.958 | 95.33 % | 99.40 % |
| project_cost | 10 % | up | 100.0 % | 0.948 | 0.875 | 96.08 % | 99.22 % |
| total_budget | 1 % | down | 100.0 % | 0.917 | 0.917 | 99.88 % | 99.00 % |
| total_budget | 1 % | up | 0.0 % | 1.000 | 1.000 | 98.84 % | 99.40 % |
| total_budget | 5 % | down | 100.0 % | 0.957 | 0.957 | 95.85 % | 99.20 % |
| total_budget | 5 % | up | 0.0 % | 1.000 | 1.000 | 95.08 % | 99.40 % |
| total_budget | 10 % | down | 100.0 % | 0.913 | 0.913 | 95.25 % | 99.00 % |
| total_budget | 10 % | up | 100.0 % | 0.958 | 0.958 | 98.07 % | 99.40 % |

## Interpretation und Grenzen

- Eine Auswahländerung zeigt Sensitivität gegenüber der jeweiligen Eingabeänderung; sie ist nicht automatisch ein Fehler.
- Kosten- und Budgetänderungen verändern die ökonomische Machbarkeit. Zustimmungskanten-Änderungen verändern das Präferenzprofil.
- Jaccard betrachtet nur die Menge der ausgewählten Projekte; er bewertet weder Projektqualität noch normative Fairness.
- Die Ergebnisse gelten nur für das dokumentierte synthetische Profil und die angegebenen Seeds. Vor einem kommunalen Pilot sind reale, datenschutzkonforme Testprofile und unabhängige fachliche Prüfung erforderlich.
- Detaildaten werden bei Ausführung des Skripts als `benchmarks/parameter_sensitivity_results.csv` erzeugt. Die aggregierten Ergebnisse sind in `parameter_sensitivity_summary.csv` versioniert.

## Reproduktion

```bash
PYTHONPATH=. python scripts/parameter_sensitivity_analysis.py --replicates 10 --seed 20261202
```
