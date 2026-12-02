# Zustimmungs-Kantenabdeckung – Projekt- und Quartilsanalyse

Die Analyse berechnet die ausgewählten Zustimmungs-Kanten aus den drei Pabulib-Datensätzen erneut und ordnet Projekte innerhalb jedes Datensatzes nach Unterstützerzahl und Kosten in vier relative Ranggruppen ein. Bei gleichen Werten entscheidet die Projekt-ID stabil.

## Gesamtwerte

| Datensatz | Projekte | Ausgewählt | Kanten | Ausgewählte Kanten | Kantenabdeckung | Reichweite | Top-10-Kantenanteil |
|---|---:|---:|---:|---:|---:|---:|---:|
| Warszawa 2021 | 106 | 64 | 793.661 | 576.470 | 72,63 % | 97,20 % | 35,83 % |
| Warszawa 2023 | 138 | 67 | 648.967 | 377.386 | 58,15 % | 95,59 % | 31,33 % |
| Amsterdam West 2022 | 62 | 30 | 172.658 | 118.551 | 68,66 % | 99,49 % | 31,34 % |

## Auswahl nach Unterstützerquartilen

| Datensatz | Q1 Auswahlrate | Q2 | Q3 | Q4 |
|---|---:|---:|---:|---:|
| Warszawa 2021 | 48,15 % | 57,69 % | 62,96 % | 73,08 % |
| Warszawa 2023 | 42,86 % | 44,12 % | 48,57 % | 58,82 % |
| Amsterdam West 2022 | 0,00 % | 40,00 % | 56,25 % | 100,00 % |

Die Auswahlrate steigt in diesen drei Datensätzen über die Unterstützerquartile hinweg. Das ist mit dem Ziel breiter Zustimmungsabdeckung vereinbar, aber kein eigenständiger Fairnessnachweis.

## Auswahl nach Kostenquartilen

| Datensatz | Q1 günstigste | Q2 | Q3 | Q4 teuerste |
|---|---:|---:|---:|---:|
| Warszawa 2021 | 96,30 % | 80,77 % | 40,74 % | 23,08 % |
| Warszawa 2023 | 91,43 % | 58,82 % | 31,43 % | 11,76 % |
| Amsterdam West 2022 | 87,50 % | 53,33 % | 43,75 % | 6,67 % |

Die Auswahlrate ist in den teuersten Kostenquartilen deutlich geringer. Das ist angesichts des festen Budgets zu erwarten und zeigt einen strukturellen Zielkonflikt zwischen Projektkosten, Zustimmung und Anzahl finanzierbarer Projekte. Es bedeutet nicht automatisch, dass teure Projekte demokratisch weniger wichtig sind.

## Interpretation und Grenzen

- Kantenabdeckung ist der Anteil aller abgegebenen Zustimmungen, die auf ausgewählte Projekte entfallen. Sie ist nicht identisch mit Wählerreichweite.
- Quartile sind relative Ranggruppen innerhalb eines Datensatzes, keine sozialen, geografischen oder demografischen Gruppen.
- Quartilgrenzen hängen von Projektzahl und Verteilung der jeweiligen Daten ab. Bei gleichen Werten entscheidet die Projekt-ID stabil; gleich hohe Werte können daher auf verschiedene Quartile verteilt werden.
- Die Top-10-Projekte tragen in diesen Datensätzen rund 31–36 % aller Zustimmungs-Kanten. Die Auswahl ist also nicht allein auf eine kleine Gruppe von Projekten konzentriert.
- Die Befunde sind deskriptiv. Sie beweisen weder normative Fairness noch die tatsächliche Wirkung der Projekte.

## Reproduktion

```bash
PYTHONPATH=. python scripts/analyze_approval_edge_coverage.py /path/to/Poland_Warszawa_2021.pb /path/to/Poland_Warszawa_2023.pb /path/to/Netherlands_Amsterdam_2022_West.pb
```

Der Runner erzeugt die Gesamt-, Projekt- und Quartils-CSV-Dateien im Ausgabeordner. Die drei Originaldatensätze müssen lokal bereitgestellt werden.
