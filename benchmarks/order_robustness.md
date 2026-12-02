# MES+ADD1U – Reihenfolge-Robustheit

Neun kontrollierte Perturbationsläufe auf drei unveränderten Pabulib-Originaldatensätzen. **9/9 Varianten** behielten die ausgewählte Projektmenge und Gesamtausgaben der jeweiligen Baseline bei.

| Datensatz | Variante | Gleiche Auswahlmenge | Gleiche Gesamtkosten |
|---|---|---:|---:|
| Warszawa 2021 | Projekt-Reihenfolge, Seed 7 | Ja | Ja |
| Warszawa 2021 | Projekt-Reihenfolge, Seed 19 | Ja | Ja |
| Warszawa 2021 | Wähler-/Zustimmungsreihenfolge, Seeds 31/37 | Ja | Ja |
| Warszawa 2023 | Projekt-Reihenfolge, Seed 7 | Ja | Ja |
| Warszawa 2023 | Projekt-Reihenfolge, Seed 19 | Ja | Ja |
| Warszawa 2023 | Wähler-/Zustimmungsreihenfolge, Seeds 31/37 | Ja | Ja |
| Amsterdam West 2022 | Projekt-Reihenfolge, Seed 7 | Ja | Ja |
| Amsterdam West 2022 | Projekt-Reihenfolge, Seed 19 | Ja | Ja |
| Amsterdam West 2022 | Wähler-/Zustimmungsreihenfolge, Seeds 31/37 | Ja | Ja |

## Reproduktion

Aus dem Backend-Verzeichnis mit installierten Abhängigkeiten:

```bash
PYTHONPATH=. python scripts/benchmark_order_robustness.py \
  /path/to/Poland_Warszawa_2021.pb \
  /path/to/Poland_Warszawa_2023.pb \
  /path/to/Netherlands_Amsterdam_2022_West.pb \
  --output-dir benchmark_order_results
```

Die Auswertung ist ein empirischer Test für genau diese drei Datensätze, kein mathematischer Beweis allgemeiner Reihenfolgeunabhängigkeit. Gleichstände werden absichtlich stabil anhand der eingefrorenen Projekt-Reihenfolge aufgelöst, wie in der Referenzimplementierung.
