# Kleine Minderheiten – synthetische Szenarien

## Methodik

- 1.000 synthetische Stimmzettel, vier Mehrheitsprojekte, ein oder zwei Minderheitenprojekte, Budget 3.000.
- Minderheitenanteil: 1 %, 2 %, 5 %, 10 %, 20 %, 30 % und 40 %.
- Vier Varianten: Basisprojekt, Fragmentierung in zwei Teilprojekte, doppelte Projektkosten und 5 % Cross-Support aus der Mehrheit.
- In den Basisszenarien unterstützt jede Person genau ein Projekt; die vier Mehrheitsprojekte teilen die Mehrheitsgruppe gleichmäßig auf.
- Alle 28 Szenarien wurden mit MES+ADD1U berechnet.

## Zentrale Ergebnisse

- Bei 1 %, 2 %, 5 %, 10 % und 20 % Minderheitenanteil wurde in der Baseline kein Minderheitenprojekt ausgewählt. Die Minderheitenreichweite lag jeweils bei 0 %.
- Trotzdem lag die gesamte Wählerreichweite bei 60–74,3 %. Ein hoher Gesamtwert kann also eine Gruppe mit 0 % Reichweite verdecken.
- Bei 30 % Minderheitenanteil wurde das Minderheitenprojekt ausgewählt und erreichte 100 % der Minderheit.
- Bei 20 % wurde es im Cross-Support-Szenario ausgewählt, weil zusätzlich 5 % der Mehrheit zustimmten.
- Bei 30 % wurden im Fragmentierungsszenario beide Teilprojekte ausgewählt. Bei höheren Projektkosten sank die Mehrheitsreichweite, weil das Minderheitenprojekt einen größeren Budgetanteil band.

## Ausgewählte Baseline-Ergebnisse

| Minderheitenanteil | Minderheitenprojekt ausgewählt? | Minderheitenreichweite | Mehrheitsreichweite | Gesamt-Reichweite |
|---:|---|---:|---:|---:|
| 1 % | Nein | 0 % | 75,05 % | 74,30 % |
| 5 % | Nein | 0 % | 75,05 % | 71,30 % |
| 10 % | Nein | 0 % | 75,00 % | 67,50 % |
| 20 % | Nein | 0 % | 75,00 % | 60,00 % |
| 30 % | Ja | 100 % | 50,00 % | 65,00 % |
| 40 % | Ja | 100 % | 50,00 % | 70,00 % |

## Interpretation

Das Ergebnis ist kein Nachweis eines Algorithmusfehlers: MES+ADD1U verteilt nach den eingegebenen Zustimmungen und Kosten; kleine Gruppen können bei knappen Budgets ohne ausgewähltes Projekt bleiben. Es ist aber ein demokratisch relevanter Zielkonflikt. Gesamt-Reichweite allein reicht nicht aus, um Minderheitenwirkung sichtbar zu machen.

Mögliche politische Gestaltungsoptionen wie Mindestbudgets, Quoten, territoriale Kontingente oder ein eigener Minderheitenschutz wären zusätzliche Verfahrensregeln. Sie dürfen nicht als Bestandteil des unveränderten MES+ADD1U-Algorithmus dargestellt werden und müssten separat simuliert und politisch beschlossen werden.

## Grenzen

- Konstruiertes synthetisches Profil, keine Prognose realer Wählergruppen.
- Die Gruppen sind künstliche IDs, keine demografischen Kategorien.
- Reichweite misst Zustimmung zu ausgewählten Projekten, nicht realen Nutzen, Gleichheit oder Repräsentativität.
- Eine Auswahlgarantie oder Quote wäre eine eigenständige politische Regel.

## Reproduktion

```bash
PYTHONPATH=. python scripts/minority_group_scenarios.py
```
