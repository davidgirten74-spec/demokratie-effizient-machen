# Koalitions- und Blockverhalten – synthetischer Test

Ausgangslage: 100 Stimmen in drei disjunkten Gruppen (40/35/25), drei Projekte zu je 30 und Budget 60. Die Baseline wählt p0 und p1.

Ein Teil der 35 Personen aus Gruppe p1 stimmt koordiniert nicht mehr für p1, sondern für p2. Bereits eine Koalition von **6 Personen (6 % des gesamten Elektorats)** verändert die Auswahl von p0+p1 auf p0+p2. Das Budget bleibt vollständig ausgeschöpft.

Das Beispiel misst die Sensitivität gegenüber koordinierter Präferenz-/Stimmabgabe. Es ist ein synthetischer Mechanismustest, kein Nachweis realer Manipulation. Zusammen mit den Approval-Strategietests zeigt es, dass Abstimmungsregeln, Anreize und Gruppenkoordination vor einem Pilotbetrieb untersucht werden müssen.

Reproduktion: `PYTHONPATH=. python scripts/coalition_block_scenarios.py`.
