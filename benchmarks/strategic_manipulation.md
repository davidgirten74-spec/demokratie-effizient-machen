# Strategische Manipulation – Sybil-/Mehrfachstimmen-Test

## Ergebnis

Ein kontrolliertes synthetisches Szenario zeigt, dass zusätzliche Abstimmungsidentitäten die Mittelverteilung deutlich verändern können.

- Ausgangslage: 100 Stimmen in drei disjunkten Gruppen (40 / 35 / 25).
- Drei Projekte kosten jeweils 30 Einheiten; Gesamtbudget: 60.
- Ohne künstliche Stimmen wählt MES+ADD1U **p0 und p1**.
- Werden **11 zusätzliche Stimmen** mit neuen IDs für p2 erzeugt, wechselt die Auswahl zu **p0 und p2**.
- Die Budgetnutzung bleibt in beiden Fällen bei 100 %.

Damit reichen in diesem Szenario 11 zusätzliche Identitäten – 11 % der ursprünglichen Stimmenzahl – aus, um ein anderes Projekt in die Finanzierung zu bringen und p1 zu verdrängen.

## Interpretation

Das ist kein Fehler der MES+ADD1U-Verteilungslogik, sondern ein grundlegendes Integritätsproblem des Abstimmungsprozesses: Der Algorithmus behandelt jeden eindeutigen `voter_key` als eigenständige Stimme. Die Demo prüft keine reale Identität oder Teilnahmeberechtigung. Ein Angreifer kann daher mit verschiedenen Kennungen zusätzliche Stimmen einreichen.

**Pilot-Blocker:** Vor jedem realen Einsatz sind Identitäts-/Teilnahmeprüfung, Einmalteilnahme und ein datenschutzfreundliches Verfahren zur Trennung von Identität und Stimmzettel zwingend erforderlich. Das Stimmgeheimnis darf dabei nicht verloren gehen.

## Reproduktion

```bash
PYTHONPATH=. python scripts/strategic_manipulation_scenarios.py \
  --max-fake-ballots 40 --output benchmarks/strategic_sybil_sweep.csv
```

Der vollständige Sweep von 0 bis 40 zusätzlichen Stimmen ist in `strategic_sybil_sweep.csv` gespeichert. Das Szenario ist synthetisch und illustriert eine technische Angriffsfläche; es ist keine Aussage über reale Wähler oder eine konkrete Kommune.
