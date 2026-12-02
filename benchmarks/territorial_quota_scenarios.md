# Territoriale Mindestquote – getrennte Szenariovariante

## Regelvergleich

Verglichen wird die unveränderte MES+ADD1U-Baseline mit einer separaten illustrativen Regel:
1. Zunächst wird je Bezirk das höchstunterstützte Projekt ausgewählt, sofern es in ein Drittel des Gesamtbudgets passt.
2. Danach wird mit der MES+ADD1U-Auswahlreihenfolge aufgefüllt, soweit Budget verbleibt.

Diese Regel ist ausdrücklich **kein Bestandteil von MES+ADD1U**.

## Zentrale Ergebnisse

Im Szenario A70-B20-C10 wählt MES+ADD1U Projekte aus Bezirk A und B, aber keines aus C. Die Reichweite liegt bei 80 % in A, 80 % in B und 0 % in C. Die territoriale Mindestregel hebt C auf 80 %.

Dafür sinkt die Zustimmungs-Kantenabdeckung in diesem Szenario von 71,33 % auf 53,33 %. Die Regel verschiebt also Mittel in ein Gebiet, das in der Baseline nicht erreicht wird, nimmt dafür aber weniger Zustimmungskanten insgesamt mit.

| Bevölkerungsverteilung A/B/C | Baseline Gesamt-Reichweite | Quote Gesamt-Reichweite | Baseline Kantenabdeckung | Quote Kantenabdeckung |
|---|---:|---:|---:|---:|
| 70/20/10 | 72 % | 80 % | 71,33 % | 53,33 % |
| 60/30/10 | 72 % | 80 % | 68,00 % | 53,33 % |
| 50/45/5 | 76 % | 80 % | 67,33 % | 53,33 % |
| 34/33/33 | 80 % | 80 % | 53,33 % | 53,33 % |

In der gleichmäßigen Verteilung 34/33/33 wählt bereits die Baseline ein Projekt aus jedem Bezirk; die Mindestregel verändert die Auswahl nicht.

## Politische und technische Einordnung

- Eine territoriale Mindestquote kann verhindern, dass kleine Bezirke ohne ausgewähltes Projekt bleiben.
- Sie ist nicht kostenneutral im demokratischen Sinn: Die Auswahl kann weniger Zustimmungs-Kanten abdecken und die Verteilung zugunsten räumlicher Mindestversorgung verändern.
- Die Größe der Bezirke, bezirksübergreifende Projekte, Projektkosten, nicht ausgeschöpfte Reserven und die Zahl der garantierten Projekte müssen politisch definiert werden.
- Ein gleiches Budgetdrittel pro Bezirk ist nur ein Demonstrationsbeispiel, keine Empfehlung.
- Die Ergebnisse sind synthetisch und keine Prognose realer Stadtteile.

## Reproduktion

```bash
PYTHONPATH=. python scripts/territorial_quota_scenarios.py
```
