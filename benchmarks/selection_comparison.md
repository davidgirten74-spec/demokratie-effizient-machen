# MES+ADD1U im Vergleich zur historischen Pabulib-Auswahl

Stand: 2026-12-02. Die drei Pabulib-Dateien enthalten ein `selected`-Feld der historischen Auswahl. Die folgende Gegenüberstellung vergleicht diese markierten Mengen mit der neu berechneten MES+ADD1U-Auswahl.

## Aggregatvergleich

| Datensatz | Historisch ausgewählt | MES+ADD1U ausgewählt | Gemeinsame Projekte | Zustimmungskanten historisch | Zustimmungskanten MES+ADD1U | Kosten historisch | Kosten MES+ADD1U |
|---|---:|---:|---:|---:|---:|---:|---:|
| Warszawa 2021 | 18 | 64 | 16 | 388.548 | 576.470 | 24.930.966 PLN | 24.895.168 PLN |
| Warszawa 2023 | 22 | 67 | 20 | 290.845 | 377.386 | 30.336.684 PLN | 30.320.996 PLN |
| Amsterdam West 2022 | 24 | 30 | 22 | 106.084 | 118.551 | 298.073 EUR | 295.068 EUR |

MES+ADD1U übernimmt jeweils 16/18, 20/22 und 22/24 der historisch markierten Projekte. Gleichzeitig werden bei annähernd gleicher Budgetauslastung zusätzliche Projekte ausgewählt und mehr Zustimmungs-Kanten abgedeckt.

## Historisch markierte Projekte, die MES+ADD1U nicht auswählt

### Warszawa 2021
- **449 – Nowe drogi dla rowerów i stojaki rowerowe:** 2.346.500 PLN, 17.343 Zustimmungen
- **1414 – Budowa zaległej infrastruktury dla rowerów:** 4.360.000 PLN, 15.130 Zustimmungen

### Warszawa 2023
- **314 – Rowerem dwukierunkowo po całej Warszawie:** 6.052.800 PLN, 21.597 Zustimmungen
- **1592 – 800 ławek dla Warszawy:** 3.260.000 PLN, 18.319 Zustimmungen

### Amsterdam West 2022
- **44472 – Ontzorgpakket voor mantelzorgers en hun naasten:** 28.800 EUR, 3.175 Zustimmungen
- **44515 – Vergroenen kleine Cremerpleintje:** 29.000 EUR, 3.070 Zustimmungen

## Interpretation – was die Daten zeigen und was nicht

1. **Budgetnutzung bleibt ähnlich hoch.** MES+ADD1U erreicht 98,36–99,94 % Budgetnutzung.
2. **Die Auswahl wird breiter.** Gegenüber den historischen Markierungen wählt MES+ADD1U 6, 45 bzw. 46 zusätzliche Projekte aus.
3. **Mehr Zustimmungs-Kanten werden abgedeckt.** In allen drei Datensätzen steigt die Summe der Zustimmungen zu ausgewählten Projekten.
4. **Hohe Einzelzustimmung garantiert keine Auswahl.** Die sechs nicht übernommenen historischen Projekte haben teils hohe Zustimmungszahlen. Das ist bei proportionaler Budgetverteilung erwartbar möglich, wenn Unterstützergruppen und Projektkosten mitberücksichtigt werden.
5. **Keine Kausalbehauptung ohne Gegenanalyse.** Die Differenz beweist weder, dass MES+ADD1U gerechter ist, noch dass die historische Auswahl schlechter ist. Für eine belastbare Bewertung müssen unter anderem Gruppenrepräsentation, Verteilungseffekte, Kostenstruktur, Robustheit und strategisches Abstimmungsverhalten untersucht werden.

Die Zahlen sind eine algorithmische Neuberechnung historischer Stimmzettel. Die historischen `selected`-Markierungen sind ein Vergleichsmaßstab, keine Ground Truth für MES+ADD1U.


## Reihenfolge-Robustheit

Zusätzliche deterministische Perturbationstests wurden auf allen drei Originaldatensätzen ausgeführt:

- Zwei unabhängige Projekt-Reihenfolgen-Permutationen (Seeds 7 und 19) je Datensatz.
- Eine zusätzliche Permutation der Wählerreihenfolge und der Reihenfolge der Zustimmungslisten je Datensatz.
- Ergebnis: In allen neun kontrollierten Läufen blieb die ausgewählte Projektmenge identisch zur Baseline; Gesamtausgaben blieben ebenfalls gleich.

Das ist ein begrenzter Robustheitstest, kein Beweis allgemeiner Reihenfolgeunabhängigkeit. Er zeigt aber, dass die konkreten Ergebnisse dieser drei Datensätze nicht von den getesteten Eingabereihenfolgen abhängen. Die Läufe sind jetzt mit `backend/scripts/benchmark_order_robustness.py` reproduzierbar; maschinenlesbare Ergebnisse stehen in `benchmarks/order_robustness.csv`, die Auswertung in `benchmarks/order_robustness.md`.
