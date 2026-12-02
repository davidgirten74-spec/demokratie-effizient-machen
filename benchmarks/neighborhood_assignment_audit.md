# Audit der Stadtteilzuordnungen – Warszawa 2021/2023

## Datenqualität

| Datensatz | Stimmen | Eindeutige IDs | Duplikate | bekannte Stadtteile | fehlende Zuordnung | Anteil fehlend | unbekannte Projekt-IDs |
|---|---:|---:|---:|---:|---:|---:|---:|
| Warszawa 2021 | 95.899 | 95.899 | 0 | 18 | 618 | 0,6444 % | 0 |
| Warszawa 2023 | 78.904 | 78.904 | 0 | 18 | 609 | 0,7718 % | 0 |

In beiden Datensätzen wurden alle deklarierten Stimmen und Projekte eingelesen. Es gibt keine doppelten Stimmzettel-IDs, keine unbekannten Projekt-IDs und keine unbekannten Stadtteilnamen.

## Reichweite in 18 bekannten Stadtteilen

Fehlende Stadtteilangaben werden aus der Stadtteilgewichtung ausgeschlossen und separat ausgewiesen.

| Datensatz | gewichtete MES-Reichweite | historisch | Differenz | niedrigste Stadtteil-Reichweite | höchste |
|---|---:|---:|---:|---:|---:|
| Warszawa 2021 | 97,28 % | 94,18 % | +3,10 pp | 91,72 % | 98,79 % |
| Warszawa 2023 | 95,77 % | 92,51 % | +3,25 pp | 87,13 % | 98,38 % |

## Fehlende Stadtteilangaben

- Warszawa 2021: 618 von 95.899 Stimmzetteln (0,6444 %).
- Warszawa 2023: 609 von 78.904 Stimmzetteln (0,7718 %).
- In beiden Datensätzen stammen sämtliche fehlenden Zuordnungen aus dem Online-Abstimmungsweg.
- Alle 18 erwarteten Stadtteilnamen sind vorhanden; unbekannte Schreibweisen wurden nicht gefunden.

Die fehlenden Werte werden als eigene Gruppe ausgewiesen, nicht imputiert und nicht als Stadtteil interpretiert. Da die fehlenden Angaben vollständig auf den Online-Abstimmungsweg konzentriert sind, darf man sie nicht als zufällige Stichprobenlücke behandeln. Die zuvor beobachtete hohe Reichweitensteigerung in der Gruppe „ohne Angabe“ ist deshalb kein Beleg für räumliche Fairness.

## Methodische Grenzen

- Die Analyse nutzt die im Pabulib-Datensatz gespeicherte Stadtteilangabe der abstimmenden Person.
- Wählerreichweite bedeutet nur, dass ein Stimmzettel mindestens ein ausgewähltes Projekt unterstützt. Sie misst keinen tatsächlichen lokalen Nutzen.
- Amsterdam West enthält in diesem Datenstand keine vergleichbare Stadtteilspalte und ist nicht Teil dieses Audits.
- Stadtteilreichweite ist keine vollständige Sozialraumanalyse; demografische und räumliche Wirkungen bedürfen gesonderter Prüfung.

## Reproduktion

```bash
PYTHONPATH=. python scripts/audit_neighborhood_assignments.py /path/to/Poland_Warszawa_2021.pb /path/to/Poland_Warszawa_2023.pb
```

Der Runner erzeugt die Audit-CSV und eine neu berechnete Stadtteil-Reichweiten-CSV aus den Originaldateien.
