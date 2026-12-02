# MES+ADD1U – Pabulib-Benchmarks

Stand: 2026-12-02. Algorithmus: `MES+ADD1U`, Version `peters-mes-js-port-cpp-1.1.0`.

## Datengrundlage

Die Benchmarks wurden neu aus den unveränderten Pabulib-Dateien berechnet:

- `Poland_Warszawa_2021.pb`
- `Poland_Warszawa_2023.pb`
- `Netherlands_Amsterdam_2022_West.pb`

## Ergebnisse

| Datensatz | Projekte | Stimmen | Auswahl MES | Utilitaristische Ergänzung | Budgetnutzung | Wählerreichweite | Kantenabdeckung | Laufzeit |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Warszawa 2021 | 106 | 95.899 | 64 | 0 | 99,8466 % | 97,1971 % | 72,6343 % | 5,585 s |
| Warszawa 2023 | 138 | 78.904 | 65 | 2 | 99,9398 % | 95,5934 % | 58,1518 % | 5,046 s |
| Amsterdam West 2022 | 62 | 11.519 | 30 | 0 | 98,3560 % | 99,4878 % | 68,6623 % | 0,187 s |

## Vergleich zur historischen Pabulib-Auswahl

Die ursprünglichen Pabulib-Dateien enthalten ein `selected`-Feld aus dem jeweils historischen Auswahlverfahren. Die Überlappung mit MES+ADD1U beträgt:

- Warszawa 2021: 16 von 18 historisch markierten Projekten
- Warszawa 2023: 20 von 22
- Amsterdam West 2022: 22 von 24

Das ist **kein Accuracy-Score**: Es werden unterschiedliche Auswahlverfahren verglichen. MES+ADD1U wählt teils deutlich mehr Projekte aus. Die CSV enthält Precision/Recall/Jaccard nur als Mengenüberlappung, nicht als Qualitätsurteil.

## Reihenfolge-Robustheit

Neun reproduzierbare Perturbationsläufe (zwei Projekt-Reihenfolgen-Permutationen und eine Wähler-/Zustimmungsreihenfolge-Permutation je Datensatz) behielten in allen Fällen die Auswahlmenge und Gesamtausgaben der Baseline bei. Details: [`order_robustness.md`](order_robustness.md), CSV: [`order_robustness.csv`](order_robustness.csv), Runner: [`../backend/scripts/benchmark_order_robustness.py`](../backend/scripts/benchmark_order_robustness.py).

## Reproduzierbarkeit und Grenzen

- 0 unbekannte Projekt-IDs und 0 doppelte Wähler-IDs in den eingelesenen Stimmzetteln je Datensatz.
- Native C++- und Python-Fallback-Ausgabe stimmen auf beiden archivierten Referenz-Fixtures vollständig überein.
- Lokale Testsuite nach Sensitivitäts- und Fixture-Ergänzungen: 28 bestanden (lokaler Arbeitsstand; Remote-CI separat zu prüfen).
- Laufzeiten sind lokale Messungen und keine Render-/Produktionsmessungen.
- Die Ergebnisse sind eine algorithmische Neuberechnung historischer Stimmzettel, keine Aussage über die tatsächliche demokratische Legitimität oder die Realisierbarkeit einzelner Projekte.

Die vollständigen Aggregatwerte und ausgewählten Projekt-IDs stehen in `mes_add1u_pabulib_benchmarks_2026-12-02.csv`. Die vollständige Projektliste wird als separater Export im Arbeitsbereich bereitgestellt.


## Systematische Sensitivitätsanalyse

Ein synthetisches Profil mit 500 Stimmzetteln und 30 Projekten wurde mit 10 festen Replikaten je Stufe untersucht. Variiert wurden Projektkosten (+/- 1/5/10 %), Zustimmungskanten (1/5/10 % zufällige Umschaltungen) und Gesamtbudget (+/- 1/5/10 %). Die Auswahländerungsrate und Jaccard-Überlappung zeigen Schwellenempfindlichkeit des konkreten Ausgangsprofils; sie sind keine allgemeine Eigenschaft aller MES+ADD1U-Instanzen.

- Bericht: [parameter_sensitivity.md](parameter_sensitivity.md)
- Aggregierte Ergebnisse: [parameter_sensitivity_summary.csv](parameter_sensitivity_summary.csv)
- Reproduzierbarer Runner: [parameter_sensitivity_analysis.py](../backend/scripts/parameter_sensitivity_analysis.py)
- Detail-CSV wird bei Ausführung des Runners generiert: `parameter_sensitivity_results.csv`.


## Integrierte Robustheitsbewertung

Die Einzelbefunde zu Reihenfolge, strategischer Stimmabgabe, Koalitionen, Projektdefinitionen, Kostenschätzungen und Sensitivität sind in einem internen Review-Entwurf zusammengeführt: [robustness_assessment.md](robustness_assessment.md). Der Bericht trennt Reproduzierbarkeit von Manipulationsresistenz und dokumentiert die offenen Pilot-Blocker. Eine unabhängige externe Freigabe steht ausdrücklich noch aus.


## Definition und Prüfung der Beteiligungsmetriken

Wählerreichweite und Zustimmungs-Kantenabdeckung sind getrennte Kennzahlen. Ihre Formeln, ein handprüfbares Beispiel und die unabhängigen Regressionstests sind dokumentiert in [participation_metrics.md](participation_metrics.md).


## Zustimmungs-Kantenabdeckung nach Projektgruppen

Die drei Pabulib-Datensätze wurden projektweise ausgewertet und nach Unterstützer- und Kostenquartilen gruppiert. Bericht: [approval_edge_coverage.md](approval_edge_coverage.md); Gesamtwerte: [CSV](approval_edge_coverage_overall.csv); Quartilwerte: [CSV](approval_edge_coverage_groups.csv); reproduzierbarer Runner: [analyze_approval_edge_coverage.py](../backend/scripts/analyze_approval_edge_coverage.py).


## Audit der Stadtteilzuordnungen

Für Warszawa 2021/2023 wurden Vollständigkeit, Eindeutigkeit, unbekannte Labels und fehlende Stadtteilangaben geprüft. Fehlende Angaben konzentrieren sich vollständig auf Online-Stimmzettel und werden nicht imputiert. Bericht: [neighborhood_assignment_audit.md](neighborhood_assignment_audit.md); Auditdaten: [CSV](neighborhood_assignment_audit.csv); reproduzierbarer Runner: [audit_neighborhood_assignments.py](../backend/scripts/audit_neighborhood_assignments.py).


## Verteilung der Stadtteil-Reichweite

Die Streuung der Reichweite zwischen den 18 bekannten Warschauer Stadtteilen wird mit Standardabweichung, Spannweite, P90-P10 und gewichteten Kennzahlen verglichen. Fehlende Online-Zuordnungen werden ausgeschlossen. Bericht: [neighborhood_reach_disparity.md](neighborhood_reach_disparity.md); Kennzahlen: [CSV](neighborhood_reach_disparity.csv); Runner: [analyze_neighborhood_reach_disparity.py](../backend/scripts/analyze_neighborhood_reach_disparity.py).


## Kleine Minderheiten

28 synthetische Szenarien untersuchen Minderheitenanteile von 1–40 %, Projektfragmentierung, höhere Kosten und Cross-Support. Bericht: [minority_group_scenarios.md](minority_group_scenarios.md); Ergebnisse: [CSV](minority_group_scenarios.csv); Runner: [minority_group_scenarios.py](../backend/scripts/minority_group_scenarios.py).


## Territoriale Mindestquote als separate Variante

Eine illustrative Mindestregel je Bezirk wird gegen die unveränderte MES+ADD1U-Auswahl verglichen. Der Bericht zeigt Reichweiten- und Kantenabdeckungs-Trade-offs: [territorial_quota_scenarios.md](territorial_quota_scenarios.md); [Ergebnis-CSV](territorial_quota_scenarios.csv); [Runner](../backend/scripts/territorial_quota_scenarios.py). Die Quote ist ausdrücklich nicht Teil des MES+ADD1U-Kerns.


## Vergleich alternativer Budgetverteilungsverfahren

MES+ADD1U wird gegen zwei Greedy-Baselines, die historische Pabulib-Auswahl und 100 zufällige zulässige Auswahlen verglichen. Bericht: [budget_method_comparison.md](budget_method_comparison.md); Kennzahlen: [CSV](budget_method_comparison_summary.csv); reproduzierbarer Runner: [compare_budget_allocation_methods.py](../backend/scripts/compare_budget_allocation_methods.py).
