# 1.000-Punkte-Fertigstellungsplan

Verbindliche Roadmap für den Demonstrator und die Vorbereitung eines kommunalen Piloten. Die vollständige Aufgabenliste mit 160 Arbeitspaketen, individuellen Abnahmekriterien und Status liegt zusätzlich in der herunterladbaren Excel-/CSV-Arbeitsmappe des Projektarbeitsbereichs.

## Fortschritt

- Gesamt: **1.000 Punkte**
- Dokumentiert erledigt: **306 Punkte**
- Offen: **694 Punkte**
- Erledigt bedeutet: Ergebnis vorhanden und Abnahmekriterium nachweislich erfüllt. Ein lokaler Test ist nicht automatisch eine Live-Abnahme.
- Arbeitsgrundlage: **MES+ADD1U**. Ein Algorithmuswechsel erfordert einen dokumentierten Beschluss und erneute Vergleichstests.

## Phasen und Gewichtung

| Phase | Bereich | Punkte |
|---|---|---:|
| 01 | Bestand, Zielbild und Reproduzierbarkeit | 45 |
| 02 | MES+ADD1U: Referenztreue und Korrektheit | 80 |
| 03 | Robustheit, Manipulation und strategisches Verhalten | 85 |
| 04 | Verteilung, Fairness und demokratische Wirkung | 75 |
| 05 | Datenimport, Benchmarks und Vergleichbarkeit | 50 |
| 06 | Bürgerprozess, Oberfläche und Bedienbarkeit | 75 |
| 07 | API, Datenmodell und fachliche Integrität | 55 |
| 08 | Sicherheit, Missbrauchsschutz und technische Härtung | 90 |
| 09 | Identität, Teilnahmeberechtigung und Stimmgeheimnis | 45 |
| 10 | Datenschutz, DSGVO und Daten-Governance | 60 |
| 11 | Barrierefreiheit, Sprache und Inklusion | 40 |
| 12 | Persistenz, Zuverlässigkeit und Wiederherstellung | 70 |
| 13 | Deployment, Monitoring und technischer Betrieb | 55 |
| 14 | Transparenz, Audit und Rechenschaft | 55 |
| 15 | Recht, Governance und kommunaler Pilot | 80 |
| 16 | Release, Dokumentation und öffentliche Vorstellung | 40 |
| **Gesamt** | | **1.000** |

## Abnahmeregeln

1. Punkte werden nur nach erfülltem Abnahmekriterium und dokumentiertem Nachweis gutgeschrieben.
2. Synthetische `SIM-`-Stimmen bleiben strikt von manuellen Teststimmen getrennt.
3. Benchmark-Ergebnisse sind keine normative Fairness- oder Genauigkeitsgarantie.
4. Keine echten Bürgerentscheide oder verbindlichen Abstimmungen, bevor Identität, Einmalteilnahme, Stimmgeheimnis, Datenschutz, Sicherheit, Barrierefreiheit und rechtliche Freigabe abgeschlossen sind.
5. Die nächsten Aufgaben werden nach Abhängigkeiten, Risiko und Nutzen ausgewählt.

## Aktueller Arbeitsschritt

**DE-030 – Robustheitsbericht fachlich freigeben.** Der interne Berichtsentwurf ist erstellt; unabhängige fachliche Freigabe und DE-020 bleiben offen. Parallel geht es mit DE-038 zur verständlichen Visualisierung der Verteilungswirkungen weiter.

## Weitere abgeschlossene Arbeitspakete

**DE-017 – Gleichstände deterministisch behandeln: abgeschlossen (8 Punkte).**

- Gleiche MES-Scores werden stabil anhand der eingefrorenen Projekt-Reihenfolge aufgelöst.
- Gleiche Zustimmungszahlen in der utilitaristischen Ergänzung werden ebenfalls stabil aufgelöst.
- Ein Regressionstest bestätigt die Regel und zeigt, dass eine geänderte Projekt-Reihenfolge bei einem echten Gleichstand die Auswahl verändert.
- Native C++-Engine und Python-Fallback wurden für diesen Fall direkt verglichen.
- README erklärt die Regel und weist darauf hin, dass stabile Tie-Auflösung Reproduzierbarkeit, aber keine Fairnessgarantie bedeutet.

**DE-018 – Eingabereihenfolge systematisch variieren: abgeschlossen (8 Punkte).**

- Reproduzierbarer Pabulib-Runner ergänzt.
- 9/9 Perturbationsvarianten über drei Originaldatensätze behalten Auswahlmenge und Gesamtkosten.
- Grenzen und Reproduktionsbefehl sind dokumentiert.

**Aktueller dokumentierter Stand: 183 / 1.000 Punkte.**


**DE-019 – Algorithmusversion und Parameter protokollieren: abgeschlossen (8 Punkte).**

Audit-Ergebnis und Snapshot enthalten jetzt Engine-/Compiler-/Runtime-Metadaten sowie Budget, Währung, Eingabereihenfolge und Tie-Breaking-Regel. Lokale API-Tests prüfen die Felder; die Live-Abnahme bleibt separat offen.

**Aktueller dokumentierter Stand: 191 / 1.000 Punkte.**


## Sicherheits- und Manipulationsprüfung

**DE-021 – Strategische Zusatzstimmen simulieren: abgeschlossen (9 Punkte).**

Synthetischer Angriff: 100 Ausgangsstimmen, drei Projektgruppen (40/35/25), Budget 60. Elf zusätzliche künstliche Kennungen für die kleinste Gruppe ändern die Auswahl von p0+p1 auf p0+p2. Die Mittelverwendung bleibt 100 %. Daraus folgt ein zwingender Pilot-Blocker: Identitäts-/Teilnahmeprüfung und Einmalteilnahme müssen vor realem Einsatz umgesetzt werden, ohne das Stimmgeheimnis aufzuheben.

**DE-020 – Unabhängige Code- und Matheprüfung: in Arbeit, nicht gutgeschrieben.** Ein reproduzierbarer Differentialtest stimmt in 100/100 Zufallsfällen mit der archivierten JavaScript-Referenz überein (C++ und NumPy). Eine externe qualifizierte Prüfung steht noch aus.

**Aktueller dokumentierter Stand: 200 / 1.000 Punkte.**


**DE-022 – Approval-Ballot-Strategien untersuchen: abgeschlossen (9 Punkte).**

Ein synthetisches Profil zeigt, dass selektives Zurückhalten von vier Zustimmungen (10 % der Stimmen) und überinklusive Zustimmung durch fünf Stimmen (12,5 %) jeweils die Projektauswahl verändern können. Die Budgetauslastung fällt im Beispiel von 68/73 auf 56/73. Bericht, CSV, Runner und Regressionstest sind im Repository abgelegt.

**Aktueller dokumentierter Stand: 209 / 1.000 Punkte.**


**DE-023 – Koalitions- und Blockverhalten modellieren: abgeschlossen (9 Punkte).**

Ein synthetischer 100-Stimmen-Test zeigt, dass eine koordinierte Verschiebung von nur sechs Zustimmungen (6 % des Elektorats) die Auswahl von p0+p1 auf p0+p2 ändert. Das Ergebnis ist als Sensitivität, nicht als realer Manipulationsnachweis zu verstehen.

**Aktueller dokumentierter Stand: 218 / 1.000 Punkte.**


**DE-024 – Projektaufspaltung untersuchen: abgeschlossen (9 Punkte).**

Ein synthetischer Fall zeigt, dass das Aufteilen eines Projekts (26) in zwei gleich unterstützte Teilprojekte (13 + 13) die Auswahl von p0+p3+p2 auf p0+p3+p1a+p1b ändern kann. Bericht, Runner, CSV und Regressionstest sind abgelegt.

**Aktueller dokumentierter Stand: 227 / 1.000 Punkte.**


**DE-025 – Projektzusammenlegung untersuchen: abgeschlossen (9 Punkte).**

Ein synthetischer Vergleich zeigt, dass das Zusammenführen zweier Projekte samt Kostenaddition und Unterstützervereinigung die Auswahl ändern kann: getrennt p1+p3+p2 (37), zusammengeführt p3+(p0+p1) (41). Moderationsregeln und Begründungspflicht sind als Produktanforderung dokumentiert.

**Aktueller dokumentierter Stand: 236 / 1.000 Punkte.**


**DE-026 – Kostenmanipulation und Kostenschätzung testen: abgeschlossen (8 Punkte).**

Ein synthetischer Sweep zeigt, dass eine Änderung der gemeldeten Kosten von p1 um eine Einheit (22 → 23) die Auswahl von p0+p3+p1 auf p0+p3+p2 ändert. Runner, CSV, Bericht und Regressionstest sind abgelegt.

**Aktueller dokumentierter Stand: 244 / 1.000 Punkte.**


**DE-027 – kleine und große Projektportfolios vergleichen: abgeschlossen (8 Punkte).**

Synthetische lokale C++-Benchmarks: 100×5 in 0,0035 s; 1.000×50 in 0,0411 s; 5.000×250 mit 99.880 Zustimmungs-Kanten in 0,4275 s. Das sind Engine-Messungen, keine Web-/Datenbank-SLAs.

**Aktueller dokumentierter Stand: 252 / 1.000 Punkte.**


**DE-028 – adversariale Testdatensätze aufbauen: abgeschlossen (8 Punkte).**

- Versionierter Fixture-Katalog ergänzt: `backend/tests/fixtures/adversarial_scenarios.json`.
- Sieben Szenariovarianten sind katalogisiert: Sybil-Identitätsinflation, selektives Zurückhalten, überinklusive Zustimmung, koordinierte Bestandskoalition, Projektaufspaltung, Projektzusammenlegung und Kostenschätzungssensitivität.
- Jeder Eintrag verweist auf den ausführbaren Szenario-Runner und den zugehörigen Regressionstest und dokumentiert Budget, Projektkosten, Ausgangs- und manipulierte Auswahl.
- Ein Katalogtest prüft Schema-Version, eindeutige IDs, Abnahmedaten und Verknüpfungen zu Runnern/Regressionstests.
- Lokaler Testlauf nach Ergänzung: **26 bestanden**. Der Testlauf erfolgte im lokalen Arbeitsverzeichnis; eine unabhängige Remote-CI- und Live-Abnahme ist damit nicht behauptet.

**Aktueller dokumentierter Stand: 260 / 1.000 Punkte.**


**DE-029 – Sensitivitätsanalyse durchführen: abgeschlossen (8 Punkte).**

- Neuer reproduzierbarer Runner: `backend/scripts/parameter_sensitivity_analysis.py`.
- Synthetisches Profil: 500 Stimmzettel, 30 Projekte, Budget 9.000, fester Seed 20261202.
- 150 Läufe mit jeweils 10 Replikaten untersuchen Projektkosten (+/- 1/5/10 %), Zustimmungskanten (1/5/10 % zufällige Umschaltungen) und Gesamtbudget (+/- 1/5/10 %).
- Auswertung umfasst Auswahländerungsrate, Jaccard-Überlappung, Budgetnutzung, Wählerreichweite, Kantenabdeckung und Laufzeit.
- Zweiter Lauf mit demselben Seed reproduzierte alle Ergebnisfelder bis auf die naturgemäß variable Laufzeit exakt.
- Lokale Testsuite: **28 bestanden**.
- Bericht: `benchmarks/parameter_sensitivity.md`; aggregierte Daten: `benchmarks/parameter_sensitivity_summary.csv`. Die vollständige Detail-CSV wird durch den Runner erzeugt.

**Aktueller dokumentierter Stand: 268 / 1.000 Punkte.**


**DE-030 – Robustheitsbericht fachlich freigeben: interner Entwurf erstellt, noch nicht abgeschlossen.**

- Integrierter Bericht: `benchmarks/robustness_assessment.md`.
- Verbindet Referenz-/Reihenfolgeprüfungen, Sybil-, Approval-, Koalitions-, Split-/Merge-, Kosten- und Sensitivitätstests.
- Trennt ausdrücklich Reproduzierbarkeit von Manipulationsresistenz und algorithmische Befunde von Verfahrens-/Governance-Risiken.
- Enthält Schutzmaßnahmen, Pilot-Blocker und eine Go/No-Go-Einordnung.
- **Keine Punkte gutgeschrieben:** Eine unabhängige fachliche Freigabe und die noch offene externe Prüfung (DE-020) liegen nicht vor.
- Nächster konkreter Schritt: unabhängige Review-Personen bzw. Fachstellen für Algorithmik, Datenschutz und kommunale Beteiligung gewinnen und die Befunde gegenprüfen lassen.

**Fortschritt bleibt: 268 / 1.000 Punkte.**


**DE-031 – Metriken für Wählerreichweite validieren: abgeschlossen (8 Punkte).**

- Unabhängige Referenzfunktion ergänzt: `backend/app/services/participation_metrics.py`.
- Wählerreichweite ist als Anteil eindeutiger Stimmzettel definiert, die mindestens ein ausgewähltes Projekt unterstützen.
- Zustimmungs-Kantenabdeckung ist separat als Anteil aller Zustimmungen definiert, die auf ausgewählte Projekte entfallen.
- Handprüfbares Beispiel mit vier Stimmzetteln und fünf Zustimmungs-Kanten ergänzt: Auswahl pA ergibt 50 % Reichweite und 40 % Kantenabdeckung; Auswahl pA+pB ergibt 75 % und 80 %.
- Tests prüfen Python-Fallback und nativen C++-Pfad gegen unabhängige Neuberechnung sowie leere, doppelte und unbekannte Zustimmungsdaten.
- Lokale Testsuite: **36 bestanden**.
- Dokumentation: `benchmarks/participation_metrics.md`.

**Aktueller dokumentierter Stand: 276 / 1.000 Punkte.**


**DE-032 – Zustimmungs-Kantenabdeckung auswerten: abgeschlossen (8 Punkte).**

- Neuer reproduzierbarer Runner: `backend/scripts/analyze_approval_edge_coverage.py`.
- Die drei Pabulib-Originaldatensätze wurden projektweise erneut ausgewertet; Gesamtwerte stimmen mit den bisherigen Benchmarks überein.
- Gesamt-Kantenabdeckung: Warszawa 2021 **72,63 %**, Warszawa 2023 **58,15 %**, Amsterdam West 2022 **68,66 %**.
- Projekte wurden innerhalb jedes Datensatzes in Unterstützer- und Kostenquartile eingeordnet. In allen drei Datensätzen ist die Auswahlrate im teuersten Kostenquartil deutlich geringer als im günstigsten; das illustriert den Budget-Zielkonflikt, nicht automatisch Ungleichbehandlung.
- Top-10-Projekte tragen rund **31–36 %** aller Zustimmungs-Kanten.
- Handprüfbare Quartiltests ergänzt; lokale Testsuite: **38 bestanden**.
- Bericht: `benchmarks/approval_edge_coverage.md`; Gesamt- und Quartil-CSV sind versioniert.

**Aktueller dokumentierter Stand: 268 / 1.000 Punkte.**


**DE-033 – Stadtteil- und Sozialraumdaten prüfen: abgeschlossen (8 Punkte).**

- Neuer Audit-Runner: `backend/scripts/audit_neighborhood_assignments.py`.
- Warszawa 2021: 95.899 Stimmen, 95.899 eindeutige IDs, 106/106 Projekte, 18 bekannte Stadtteile, 0 unbekannte Projekt-IDs oder Stadtteilnamen.
- Warszawa 2023: 78.904 Stimmen, 78.904 eindeutige IDs, 138/138 Projekte, 18 bekannte Stadtteile, 0 unbekannte Projekt-IDs oder Stadtteilnamen.
- Fehlende Stadtteilzuordnung: 618 Stimmen (0,6444 %) in 2021 und 609 (0,7718 %) in 2023; sämtliche fehlenden Zuordnungen stammen aus Online-Stimmzetteln.
- Fehlende Stadtteile werden als eigene Gruppe ausgewiesen, nicht imputiert und nicht als zufällige Stichprobenlücke behandelt.
- Gewichtete Reichweite nur über die 18 bekannten Stadtteile: +3,10 Prozentpunkte (2021) und +3,25 Prozentpunkte (2023).
- Lokale Testsuite: **39 bestanden**.
- Bericht: `benchmarks/neighborhood_assignment_audit.md`; Audit-CSV und reproduzierbarer Runner sind versioniert.

**Aktueller dokumentierter Stand: 276 / 1.000 Punkte.**


**DE-034 – Reichweitenverteilung zwischen Gruppen messen: abgeschlossen (8 Punkte).**

- Neuer Runner: `backend/scripts/analyze_neighborhood_reach_disparity.py`.
- Für die 18 bekannten Stadtteile in Warszawa 2021/2023 wurden ungewichtete und gewichtete Standardabweichung, Spannweite und P90-P10-Abstand berechnet.
- Warszawa 2021: ungewichtete SD sinkt von 2,06 auf 1,72 pp; Spannweite von 8,96 auf 7,07 pp.
- Warszawa 2023: ungewichtete SD sinkt von 2,71 auf 2,42 pp; Spannweite von 12,42 auf 11,25 pp.
- Gewichtete SD sinkt von 1,60 auf 1,28 pp (2021) und von 3,41 auf 3,16 pp (2023).
- Fehlende Online-Stadtteilzuordnungen sind ausgeschlossen und werden separat ausgewiesen.
- Tests prüfen Handrechnung, gewichtete Kennzahlen und den Ausschluss fehlender Gruppen.
- Lokale Testsuite: **42 bestanden**.
- Bericht: `benchmarks/neighborhood_reach_disparity.md`; CSV und Runner sind versioniert.

**Aktueller dokumentierter Stand: 284 / 1.000 Punkte.**


**DE-035 – Kleine Minderheiten-Szenarien testen: abgeschlossen (8 Punkte).**

- Neuer Runner: `backend/scripts/minority_group_scenarios.py`.
- 28 synthetische Szenarien mit 1.000 Stimmzetteln und Minderheitenanteilen von 1 %, 2 %, 5 %, 10 %, 20 %, 30 % und 40 %.
- Vier Varianten: Basisprojekt, Fragmentierung in zwei Teilprojekte, doppelte Projektkosten und 5 % Cross-Support aus der Mehrheit.
- In der Baseline wurden bei 1–20 % Minderheitenanteil keine Minderheitenprojekte ausgewählt; bei 30–40 % wurden sie ausgewählt.
- Bei 1 % lag die Gesamt-Reichweite dennoch bei 74,3 %, während die Minderheitenreichweite 0 % betrug. Gesamt-Reichweite allein kann Ausschlüsse verdecken.
- Bei 20 % reichte im konstruierten Cross-Support-Szenario zusätzliche Zustimmung aus der Mehrheit für die Auswahl.
- Lokale Testsuite: **45 bestanden**.
- Bericht und CSV sind versioniert. Die Ergebnisse sind synthetisch und kein Nachweis realer Diskriminierung.

**Aktueller dokumentierter Stand: 292 / 1.000 Punkte.**


**DE-036 – Territoriale Quoten als getrennte Variante modellieren: abgeschlossen (8 Punkte).**

- Neuer Runner: `backend/scripts/territorial_quota_scenarios.py`.
- Vier synthetische Verteilungen (70/20/10, 60/30/10, 50/45/5 und 34/33/33) vergleichen MES+ADD1U mit einer separaten illustrativen Mindestregel: zunächst ein höchstunterstütztes Projekt je Bezirk innerhalb eines Drittels des Budgets, danach Auffüllen nach MES+ADD1U-Reihenfolge.
- Im Szenario 70/20/10 steigt die Gesamt-Reichweite von 72 % auf 80 %; Bezirk C steigt von 0 % auf 80 %.
- Gleichzeitig sinkt die Zustimmungs-Kantenabdeckung von 71,33 % auf 53,33 %.
- Bei gleichmäßiger Verteilung 34/33/33 verändert die Regel die Auswahl nicht.
- Die Mindestquote ist eine separate politische Nebenbedingung, nicht Teil des MES+ADD1U-Kerns.
- Lokale Testsuite: **47 bestanden**.
- Bericht und CSV sind versioniert.

**Aktueller dokumentierter Stand: 299 / 1.000 Punkte.**


**DE-037 – Budgetverteilung gegen alternative Verfahren vergleichen: abgeschlossen (7 Punkte).**

- Neuer Runner: `backend/scripts/compare_budget_allocation_methods.py`.
- Drei Pabulib-Datensätze werden mit MES+ADD1U, Greedy nach absoluter Unterstützerzahl, Greedy nach Unterstützerzahl/Kosten, historischer Pabulib-Auswahl und 100 zufälligen zulässigen Auswahlen verglichen.
- MES+ADD1U erreicht in allen drei Datensätzen eine höhere Wählerreichweite als absolute Support-Greedy und historische Auswahl.
- Greedy nach Unterstützer/Kosten wählt mehr Projekte und erzielt teils höhere Kantenabdeckung; in Warszawa 2023 ist seine Reichweite jedoch niedriger als bei MES+ADD1U.
- Es gibt keinen universellen Sieger über Projektzahl, Reichweite, Kantenabdeckung und normative Fairness.
- Tests prüfen Budgetgrenzen, Handrechnung der Kennzahlen und deterministische Zufallsbaselines.
- Lokale Testsuite: **50 bestanden**.
- Bericht und aggregierte CSV sind versioniert.

**Aktueller dokumentierter Stand: 306 / 1.000 Punkte.**
