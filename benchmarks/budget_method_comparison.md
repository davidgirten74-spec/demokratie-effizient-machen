# Vergleich alternativer Budgetverteilungsverfahren

## Verfahren

Alle Verfahren verwenden dieselben Projektkosten und Zustimmungsprofile der drei Pabulib-Datensätze:

- **MES+ADD1U:** ausgewählter Arbeitsalgorithmus.
- **Greedy: supporters:** Projekte nach absoluter Unterstützerzahl absteigend; ein Projekt wird aufgenommen, wenn es in das Restbudget passt.
- **Greedy: support/cost:** Projekte nach Unterstützerzahl je Kosteneinheit absteigend.
- **Pabulib historical:** die im Originaldatensatz als ausgewählt markierten Projekte.
- **Random:** 100 zufällige Projekt-Reihenfolgen mit greedy feasibility fill; berichtet wird der Mittelwert, die Spannweiten sind in der CSV enthalten.

## Kernergebnisse

| Datensatz | Verfahren | Projekte | Budgetnutzung | Reichweite | Kantenabdeckung |
|---|---|---:|---:|---:|---:|
| Warszawa 2021 | MES+ADD1U | 64 | 99,85 % | 97,20 % | 72,63 % |
| Warszawa 2021 | Greedy: supporters | 18 | 99,99 % | 94,07 % | 48,96 % |
| Warszawa 2021 | Greedy: support/cost | 74 | 99,68 % | 97,40 % | 73,58 % |
| Warszawa 2021 | Pabulib historical | 18 | 99,99 % | 94,07 % | 48,96 % |
| Warszawa 2021 | Random (100) | 37,59 | 99,98 % | 89,40 % | 32,10 % |
| Warszawa 2023 | MES+ADD1U | 67 | 99,94 % | 95,59 % | 58,15 % |
| Warszawa 2023 | Greedy: supporters | 22 | 99,99 % | 92,08 % | 44,82 % |
| Warszawa 2023 | Greedy: support/cost | 86 | 99,91 % | 94,22 % | 60,48 % |
| Warszawa 2023 | Pabulib historical | 22 | 99,99 % | 92,08 % | 44,82 % |
| Warszawa 2023 | Random (100) | 33,23 | 99,99 % | 79,96 % | 20,96 % |
| Amsterdam West 2022 | MES+ADD1U | 30 | 98,36 % | 99,49 % | 68,66 % |
| Amsterdam West 2022 | Greedy: supporters | 25 | 99,96 % | 99,33 % | 62,80 % |
| Amsterdam West 2022 | Greedy: support/cost | 34 | 99,08 % | 99,58 % | 70,06 % |
| Amsterdam West 2022 | Pabulib historical | 24 | 99,36 % | 99,23 % | 61,44 % |
| Amsterdam West 2022 | Random (100) | 19,12 | 99,79 % | 96,29 % | 32,94 % |

## Einordnung

- MES+ADD1U erreicht in allen drei Datensätzen eine höhere Wählerreichweite als die absolute Support-Greedy-Variante und die historische Auswahl.
- Greedy nach Unterstützerzahl/Kosten wählt deutlich mehr Projekte und erzielt in Warszawa 2021 sowie Amsterdam eine etwas höhere Kantenabdeckung; in Warszawa 2023 liegt auch die Reichweite unter MES+ADD1U.
- Damit gibt es keinen einzelnen Sieger über alle Kennzahlen: Projektzahl, Reichweite, Kantenabdeckung und normative Fairness sind unterschiedliche Ziele.
- Die Zufallsbaseline liegt im Mittel bei deutlich geringerer Reichweite und Kantenabdeckung, obwohl sie das Budget fast vollständig ausgibt.

## Grenzen

- Greedy-Verfahren sind transparente Baselines, keine optimalen oder normativ neutralen Verfahren.
- Zufallsauswahlen sind ein Verteilungs-Benchmark, kein sinnvoller demokratischer Vorschlag.
- Die historische Pabulib-Auswahl ist kein Ground Truth und kein Accuracy-Maß.
- Die Metriken messen Zustimmung und Budgetnutzung, nicht Projektqualität, sozialen Nutzen oder Fairness.

## Reproduktion

```bash
PYTHONPATH=. python scripts/compare_budget_allocation_methods.py /path/to/Poland_Warszawa_2021.pb /path/to/Poland_Warszawa_2023.pb /path/to/Netherlands_Amsterdam_2022_West.pb
```
