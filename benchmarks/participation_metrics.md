# Validierung der Beteiligungsmetriken

## Definitionen

Für einen eingefrorenen Satz von Stimmzetteln und eine ausgewählte Projektmenge (S) werden zwei unterschiedliche Kennzahlen ausgewiesen.

### Wählerreichweite

Ein Stimmzettel gilt als erreicht, wenn er mindestens ein ausgewähltes Projekt unterstützt:

`Reichweite = eindeutige Stimmzettel mit mindestens einer Zustimmung zu S / alle Stimmzettel`.

Jeder Stimmzettel zählt höchstens einmal. Die Kennzahl misst nicht die Intensität der Unterstützung, den lokalen Nutzen oder die Repräsentativität der nicht teilnehmenden Bevölkerung.

### Zustimmungs-Kantenabdeckung

Eine Zustimmungs-Kante ist eine einzelne Zustimmung einer Person zu einem Projekt:

`Kantenabdeckung = Zustimmungen zu ausgewählten Projekten / alle abgegebenen Zustimmungen`.

Mehrere Zustimmungen desselben Stimmzettels zählen jeweils als eigene Kante. Die Kennzahl ist deshalb nicht identisch mit der Wählerreichweite.

### Ergänzende Kennzahl

`max_selected_projects_on_one_ballot` zählt die höchste Zahl ausgewählter Projekte, die ein einzelner Stimmzettel unterstützt. Sie ist eine deskriptive Obergrenze und kein Fairnessmaß.

## Handprüfbares Beispiel

Vier Stimmzettel unterstützen folgende Projekte:

| Projekt | Unterstützende Stimmzettel |
|---|---|
| pA | v1, v2 |
| pB | v2, v3 |
| pC | v4 |

Es gibt vier Stimmzettel und fünf Zustimmungs-Kanten.

- Nur pA ausgewählt: Reichweite = 2/4 = **50 %**; Kantenabdeckung = 2/5 = **40 %**.
- pA und pB ausgewählt: Reichweite = 3/4 = **75 %**; Kantenabdeckung = 4/5 = **80 %**.
- v2 unterstützt beide ausgewählten Projekte; daher beträgt die maximale Zahl ausgewählter Projekte auf einem Stimmzettel im zweiten Fall **2**.

## Implementierung und Tests

Die unabhängige Referenzberechnung liegt in `backend/app/services/participation_metrics.py`. Sie prüft doppelte Stimmzettel-IDs, doppelte Zustimmungs-Kanten und unbekannte Stimmzettel-IDs.

Regressionstests prüfen:
- die obigen Handrechnungen,
- leere Zustimmungsprofile,
- ungültige doppelte oder unbekannte Zustimmungen,
- Übereinstimmung der Engine-Kennzahlen mit einer unabhängigen Neuberechnung im Python-Fallback und im nativen C++-Pfad.

## Grenzen

Wählerreichweite und Kantenabdeckung sind Verfahrensmetriken. Sie beweisen weder Gleichheit der Ergebnisse noch soziale, räumliche oder politische Fairness. Für solche Fragen sind getrennte Gruppen- und Wirkungsanalysen erforderlich.
