# Verteilung der Wählerreichweite zwischen Stadtteilen

Fehlende Stadtteilzuordnungen werden ausgeschlossen. Die Kennzahlen beschreiben die Streuung der Reichweiten in 18 bekannten Stadtteilen und nicht die soziale oder tatsächliche Nutzenverteilung.

## Streuung der Stadtteil-Reichweite

| Datensatz | Stadtteile | MES SD | historisch SD | SD-Reduktion | MES Spannweite | historisch | Reduktion | MES P90-P10 | historisch | Reduktion |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Warszawa 2021 | 18 | 1,72 pp | 2,06 pp | +0,34 pp | 7,07 pp | 8,96 pp | +1,88 pp | 3,15 pp | 3,97 pp | +0,82 pp |
| Warszawa 2023 | 18 | 2,42 pp | 2,71 pp | +0,29 pp | 11,25 pp | 12,42 pp | +1,18 pp | 2,96 pp | 4,04 pp | +1,08 pp |

## Gewichtete Streuung

| Datensatz | MES gewichtete SD | historisch gewichtete SD | Reduktion |
|---|---:|---:|---:|
| Warszawa 2021 | 1,28 pp | 1,60 pp | +0,32 pp |
| Warszawa 2023 | 3,16 pp | 3,41 pp | +0,25 pp |

## Interpretation

- In beiden Warszawa-Datensätzen sinken Standardabweichung, Spannweite und P90-P10-Abstand der Stadtteil-Reichweite gegenüber der historischen Auswahl.
- Die Verringerung der Streuung ist moderat; die Reichweite selbst bleibt hoch.
- 2023 ist die gewichtete Streuung größer als die ungewichtete. Größere Stadtteile haben daher einen stärkeren Einfluss auf die gewichtete Gesamtkennzahl.
- Die niedrigste Stadtteil-Reichweite bleibt 2023 mit 87,13 % deutlich niedriger als der Durchschnitt. Ein stadtweiter hoher Mittelwert verdeckt somit weiterhin Unterschiede zwischen Stadtteilen.
- Fehlende Online-Stadtteilzuordnungen werden separat im Assignment-Audit behandelt und nicht in diese Gruppenstreuung eingerechnet.

## Grenzen

- Stadtteile sind die einzige hier verfügbare Gruppenvariable. Aussagen über Alter, Einkommen, soziale Lage oder andere Bevölkerungsgruppen sind nicht möglich.
- Reichweite bedeutet nur, dass ein Stimmzettel mindestens ein ausgewähltes Projekt unterstützt. Sie misst keinen tatsächlichen lokalen Nutzen, keine Projektqualität und keine Repräsentativität der Nichtwählenden.
- Eine geringere Streuung der Reichweite ist ein deskriptiver Befund, kein normativer Fairnessbeweis.

## Reproduktion

```bash
PYTHONPATH=. python scripts/analyze_neighborhood_reach_disparity.py benchmarks/neighborhood_reach_recomputed.csv
```
