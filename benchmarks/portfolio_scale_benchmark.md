# Skalierungsbenchmark – synthetische Portfolios

Lokaler Lauf der nativen C++-Engine mit festem Seed. Laufzeiten sind Messungen dieser Arbeitsumgebung, keine Render- oder Produktions-SLAs.

| Szenario | Stimmen | Projekte | Zustimmungs-Kanten | Ausgewählt | Budgetnutzung | Reichweite | Laufzeit |
|---|---:|---:|---:|---:|---:|---:|---:|
| Klein | 100 | 5 | 189 | 3 | 58,43 % | 79,0 % | 0,0035 s |
| Mittel | 1.000 | 50 | 7.622 | 45 | 97,71 % | 99,9 % | 0,0411 s |
| Groß | 5.000 | 250 | 99.880 | 164 | 99,96 % | 100,0 % | 0,4275 s |

Die Engine verarbeitet den großen synthetischen Fall lokal in unter einer halben Sekunde. Das ist ein Algorithmus-/Engine-Benchmark, kein vollständiger API-, Datenbank- oder Weblasttest. Insbesondere Transaktions- und Persistenzkosten sind darin nicht enthalten.

Reproduktion: `PYTHONPATH=. python scripts/portfolio_scale_benchmark.py`.
