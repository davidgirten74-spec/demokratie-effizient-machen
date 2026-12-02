# Wählerreichweite nach Warschauer Stadtteilen

Stand: 2026-12-02. Die Pabulib-Datensätze Warszawa 2021 und 2023 enthalten ein `neighborhood`-Feld. Für jeden Stadtteil wurde berechnet, welcher Anteil der dort erfassten Stimmzettel mindestens ein ausgewähltes Projekt unterstützt.

## Ergebnis

| Datensatz | Gewichteter Reichweitengewinn gegenüber historischer Auswahl | Reichweiten-Spannweite MES+ADD1U | Spannweite historischer Auswahl | Stadtteil mit niedrigster MES-Reichweite |
|---|---:|---:|---:|---|
| Warszawa 2021 | +3,10 Prozentpunkte | 7,07 pp | 8,96 pp | Rembertów (91,72 %) |
| Warszawa 2023 | +3,25 Prozentpunkte | 11,25 pp | 12,42 pp | Białołęka (87,13 %) |

In beiden Datensätzen steigt die Reichweite in jedem der 18 Stadtteile mit vorhandener Stadtteilangabe. Die Spannweite zwischen dem Stadtteil mit der niedrigsten und höchsten Reichweite wird gegenüber den historischen Auswahlmarkierungen etwas kleiner.

## Auffälligkeit: Białołęka 2023

Białołęka hat mit 8.531 Stimmen die niedrigste MES+ADD1U-Reichweite unter den Stadtteilen mit bekannter Zuordnung: 87,13 %. Die historische Auswahl erreicht dort 83,45 %. MES+ADD1U verbessert die Reichweite also um 3,68 Prozentpunkte, beseitigt die Unterdeckung aber nicht.

Das zeigt sich auch bei einzelnen lokal stark unterstützten Projekten: Das Projekt 116 (Parks und Spielplätze) hat 4.639 Zustimmungen aus Białołęka, wurde aber weder historisch noch durch MES+ADD1U ausgewählt. Das Projekt ist teuer (4.218.656 PLN) und hat einen stadtteilübergreifenden Zuschnitt. Das ist ein Hinweis auf einen möglichen Zielkonflikt zwischen stadtweiter proportionaler Verteilung und räumlicher Repräsentation – kein Beweis für eine algorithmische Benachteiligung.

## Methodische Grenzen

- Reichweite bedeutet hier ausschließlich: Ein Stimmzettel enthält mindestens ein ausgewähltes Projekt.
- Das ist keine direkte Messung des tatsächlichen Nutzens, der Projektstandorte oder der individuellen Zufriedenheit.
- Stimmzettel ohne Stadtteilangabe sind in der Stadtteil-Spannweite und im gewichteten Vergleich ausgeschlossen; sie sind in der CSV separat enthalten.
- Stadtteilangaben und Abstimmungsdaten werden so übernommen, wie sie in den Pabulib-Dateien vorliegen.
- Eine stadtteilbezogene Mindestquote oder ein territorialer Ausgleich wäre eine zusätzliche politische Nebenbedingung. Sie ist nicht Bestandteil des hier getesteten MES+ADD1U-Verfahrens und darf nicht stillschweigend in den Algorithmus eingebaut werden.

Vollständige Zahlen pro Stadtteil: `neighborhood_reach_2026-12-02.csv`.
