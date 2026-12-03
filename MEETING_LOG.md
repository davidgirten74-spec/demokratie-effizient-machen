# Entwicklungstagebuch – Demokratie effizient machen

## 2026-12-03 – DE-020: Manuelle Testschlüssel kanonisieren

### Rollenreview
- **Software Engineer:** Der manuelle Ballot-Endpunkt prüfte das reservierte Präfix `SIM-` und die Eindeutigkeit auf dem rohen Schlüssel. Umgebende Leerzeichen konnten denselben sichtbaren Schlüssel unter einer zweiten Kennung speichern oder das reservierte Präfix verdecken.
- **Implementierungsentwickler:** Pydantic normalisiert den Schlüssel nun vor der Endpunktlogik mit `strip()`. Damit laufen Präfixprüfung und Datenbank-Unique-Constraint auf demselben kanonischen Wert. MES+ADD1U, synthetische Kennungen und die Trennung der Quellen bleiben unverändert.
- **Produktentwickler:** Die Demo soll keine doppelten manuellen Testkennungen durch versehentliche Leerzeichen erzeugen. Die UI/API nimmt den Schlüssel weiterhin als pseudonyme Testkennung an; das ist ausdrücklich keine Identitätsprüfung.

### Entscheidung
Ein einzelner Härtungsschritt: äußere Leerzeichen bei manuellen Testschlüsseln vor Reservierungs- und Duplikatprüfung entfernen. Keine Änderung am Verteilungsalgorithmus.

### Änderungen
- `backend/app/schemas/process.py`: `BallotCreate.voter_key` wird getrimmt.
- `backend/tests/test_api.py`: Regressionstest für getrimmte Speicherung, Duplikaterkennung und das abgepolsterte `SIM-`-Präfix.
- `README.md`: Normalisierungsverhalten dokumentiert.

### Prüfung
- Vorherige Main-CI: GitHub Actions Run 47100581842, Backend pytest erfolgreich.
- Neue Regression und vollständige Suite: **nicht ausgeführt**. Für PR #9 liefert die GitHub-Integration weder einen Pull-Request- noch einen Push-Workflow-Run; der vorhandene Run 47100581842 gehört zum vorherigen Main-Commit `9162c41` und validiert diese Änderung nicht. Der Repository-Workflow ist offenbar nicht für PR-/Branch-Commits verfügbar bzw. die Integration kann ihn nicht abrufen. Deshalb keine Testergebnisse erfunden und nicht gemergt.

### Commit und Deployment
- Branch: `fix/normalize-manual-voter-keys`.
- PR #9: https://github.com/davidgirten74-spec/demokratie-effizient-machen/pull/9 (offen); Branch-Head `4481d15184b5060098eefad90bafbebc720081ab`.
- Render: aktueller Live-Deploy `dep-dc8livjrjlhs73fn8aj0` auf Commit `9162c41`, Status `live`. Kein neuer Deploy, da die PR-Änderung nicht durch die Tests verifiziert wurde.

### Nächster konkreter Schritt
CI für Branch-/PR-Commits aktivieren oder einen ausführbaren lokalen Checkout/Testlauf bereitstellen; danach `PYTHONPATH=. pytest -q` vollständig ausführen. Erst bei grünem Test mergen und den Render-Auto-Deploy verifizieren.

---


## 2026-12-02 – Autonomer Entwicklungsschritt

### Rollenreview
- **Software Engineer:** Im Remote-Repository war die Dashboard-/Simulationsoberfläche vorhanden, aber die Engine- und Auditdateien fehlten. Ohne Backend-Integration durfte die Oberfläche keine Budgetverteilung suggerieren. Zusätzlich mussten die Ganzzahl-Anforderungen der MES+ADD1U-Referenz bereits bei der Eingabe validiert werden.
- **Implementierungsentwickler:** Die lokale Projektbasis enthält einen versionierten MES+ADD1U-Adapter mit C++-Pfad und NumPy-Fallback sowie API-Tests. Diese Engine wurde in das Remote-Repository übertragen und mit nativer Quelldatei ergänzt.
- **Produktentwickler:** Der Ablauf muss im Browser vollständig sein: Projekte erfassen, Stimmen einzeln oder gebündelt simulieren, Abstimmung schließen, Verteilung berechnen und Auditresultat einsehen.

### Entscheidung
MES+ADD1U wird erst nach Schließen des Abstimmungsprozesses auf dem eingefrorenen Stimmensatz berechnet. Ergebnisse werden je Prozess einmalig gespeichert. Eingabesnapshot und Ergebnis erhalten SHA-256-Prüfsummen. Manuelle Teststimmen und SIM-markierte synthetische Stimmen bleiben im Dashboard unterscheidbar.

### Änderungen
- `backend/app/services/mes_add1u.py`: versionierter Engine-Adapter hinzugefügt.
- `backend/app/native/mes_add1u.cpp`: native C++-Ausführungsquelle hinzugefügt.
- `backend/app/models.py`: unveränderlicher AuditRun-Datensatz ergänzt.
- `backend/app/routers/processes.py`: `POST /result` und `GET /audit` ergänzt.
- `backend/app/schemas/process.py`: ganzzahlige Währungseinheiten für Budget und Projektkosten validiert.
- `backend/app/static/index.html`: Dashboard mit MES+ADD1U-Berechnung und Ergebnisanzeige verbunden.
- `backend/tests/test_mes_add1u.py`: Referenz-Fixtures für Auswahl, ADD1-Runde, utilitaristische Ergänzung und Eingabevalidierung ergänzt.
- `backend/tests/test_api.py`: End-to-End-Test für Massensimulation, getrennte Stimmen, MES+ADD1U-Auswertung und Audit ergänzt.
- `apt-packages`: g++ für die native Engine im Render-Build angefordert.
- `README.md`: Bedienablauf, API, Algorithmusgrenzen und Hostinggrenzen dokumentiert.

### Lokale Prüfung
- `PYTHONPATH=. pytest -q`: **12 bestanden** (lokaler Projektstand).
- Synthetischer Performance-Test, 1.000 Stimmen × 40 Projekte / 9.999 Zustimmungs-Kanten: **0,0268 s** für die lokale native Engine.
- Synthetischer Performance-Test, 5.000 Stimmen × 40 Projekte / 50.448 Zustimmungs-Kanten: **0,0824 s** für die lokale native Engine.
- C++-Quelldatei mit `g++ -O3 -DNDEBUG -std=c++17` kompiliert: **erfolgreich**.
- Hinweis: Der vollständige Remote-Stand muss nach dem nächsten Render-Deploy separat per Smoke-Test geprüft werden.

### Deployment
- Render-Service: Free, Frankfurt, Auto-Deploy bei Commits aktiviert.
- Deploy-Status der neu hinzugefügten Engine-/Auditänderungen: noch nicht bestätigt. Render meldet `autoDeploy=yes`, aber nach den neuen GitHub-Commits ist bislang kein weiterer Deploy/Event sichtbar. Deshalb wurde kein manueller Deploy gegen die aktivierte Auto-Deploy-Konfiguration ausgelöst.

### Nächste Aufgaben
1. Render-Auto-Deploy-Ereignis abwarten/klären und Smoke-Test der Root-Seite, Health-Route und OpenAPI.
2. Einen isolierten End-to-End-Prozess im Live-Service anlegen, Massensimulation ausführen, schließen, MES+ADD1U rechnen und Audit-Hashes prüfen.
3. Testfälle auch im Remote-Repository vollständig ausführen; Native Engine im Render-Build verifizieren.
4. Datenpersistenz prüfen und PostgreSQL-Option für dauerhafte Demo-Daten vorbereiten.


## 2026-12-02 – MES+ADD1U-Neuberechnung auf drei Originaldatensätzen

### Rollenreview
- **Software Engineer:** Die Engine wurde gegen vollständige Pabulib-Datensätze geprüft. Der native C++-Pfad verarbeitet auch die großen Warschauer Datensätze in wenigen Sekunden; kein zusätzlicher Skalierungsengpass reproduzierbar.
- **Implementierungsentwickler:** Native C++-Engine und NumPy-Fallback liefern für beide archivierten Referenz-Fixtures identische vollständige Resultate. Die gesamte lokale Testsuite besteht weiterhin.
- **Produktentwickler:** Aggregatwerte und vollständige Projektauswahl müssen getrennt exportiert werden. Der Vergleich mit den Pabulib-Originalmarkierungen ist ein Vergleich mit dem dortigen historischen Auswahlverfahren, kein Genauigkeitsmaß für MES+ADD1U.

### Neu berechnete Originaldatensätze
| Datensatz | Projekte | Stimmen | MES-Projekte | Utilitaristische Ergänzung | Budget genutzt | Reichweite | Zustimmungs-Kanten abgedeckt | Laufzeit |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Warszawa 2021 | 106 | 95.899 | 64 | 0 | 99,8466 % | 97,1971 % | 72,6343 % | 5,585 s |
| Warszawa 2023 | 138 | 78.904 | 65 | 2 | 99,9398 % | 95,5934 % | 58,1518 % | 5,046 s |
| Amsterdam West 2022 | 62 | 11.519 | 30 | 0 | 98,3560 % | 99,4878 % | 68,6623 % | 0,187 s |

### Gegenüberstellung mit den Pabulib-Originalmarkierungen
- Warszawa 2021: 18 Original-markierte Projekte, davon 16 auch in der MES+ADD1U-Auswahl.
- Warszawa 2023: 22 Original-markierte Projekte, davon 20 auch in der MES+ADD1U-Auswahl.
- Amsterdam West 2022: 24 Original-markierte Projekte, davon 22 auch in der MES+ADD1U-Auswahl.
- Diese Überlappung ist ausdrücklich **kein Accuracy-Score**: Die Pabulib-Markierung dokumentiert die historische Auswahl und nicht die Ausgabe von MES+ADD1U. Die abweichenden Auswahlmengen sind Gegenstand der politischen und algorithmischen Bewertung.

### Integritäts- und Laufzeitprüfung
- Eingabedateien: die drei unveränderten Pabulib-Originaldateien aus dem Projekt-Datensatzordner.
- Unbekannte Projekt-IDs in Stimmzetteln: 0 in allen drei Datensätzen.
- Doppelte Wähler-IDs übersprungen: 0 in allen drei Datensätzen.
- Native C++- und Python-Fallback-Ausgabe stimmen auf beiden archivierten Referenz-Fixtures vollständig überein.
- `PYTHONPATH=. pytest -q`: **12 bestanden**.
- Die frühere Gesamtbenchmark-Ausführung brach im Tool-Zeitlimit ab; separate kontrollierte Läufe aller drei Datensätze wurden danach erfolgreich abgeschlossen. Es lag kein nachgewiesener dauerhafter Algorithmusfehler vor.

### Artefakte
- `benchmarks/mes_add1u_pabulib_benchmarks_2026-12-02.csv`: Aggregatwerte und ausgewählte Projekt-IDs.
- Vollständige Projekt-für-Projekt-Ausgabe wurde zusätzlich als separate CSV im Arbeitsbereich exportiert.

### Nächste Aufgaben
1. Den aktuellen GitHub-HEAD nach dem Dokumentationsupdate deployen und den API-Smoke-Test für `/health`, `/docs` sowie einen vollständigen Prozessablauf durchführen.
2. Ergebnis-Differenzen zur historischen Pabulib-Auswahl anhand konkreter Projektlisten fachlich interpretieren, nicht nur als aggregierte Prozentwerte.
3. Vor öffentlicher Nutzung Persistenz und Identitäts-/Missbrauchsschutz ergänzen; aktueller Stand bleibt Demo-Prototyp.


## 2026-12-02 – Render-Runtimeprüfung

- Render-Deploy `dep-dc88m3mq1p3s73cvu8cg` ist **live** und wurde erfolgreich gebaut.
- Render-Logs zeigen erfolgreichen App-Start und `GET /` mit HTTP 200.
- Die Build-/Runtime-Dokumentation von Render bestätigt, dass `g++` im nativen Python-Runtime-Image bereits enthalten ist. Daher ist keine zusätzliche Paketliste erforderlich; die versehentlich ergänzte `apt-packages`-Datei wurde entfernt.
- Die Web-Ansicht konnte `/health` und `/docs` nicht direkt abrufen. Ein vollständiger HTTP-API-Smoke-Test ist daher noch offen.
- Das Deployment läuft auf Commit `1608778`; die danach hinzugefügten Benchmark-Dokumentationscommits sind noch nicht als deployed bestätigt.


## 2026-12-02 – Fachliche Auswertung der Auswahlunterschiede

- MES+ADD1U wählt bei annähernd gleicher Budgetauslastung deutlich mehr Projekte aus als die historischen Pabulib-Markierungen: 64 statt 18 (Warszawa 2021), 67 statt 22 (Warszawa 2023), 30 statt 24 (Amsterdam West 2022).
- Die gemeinsame Auswahl beträgt 16/18, 20/22 und 22/24 historisch markierte Projekte.
- Die Summe der Zustimmungen zu ausgewählten Projekten steigt von 388.548 auf 576.470 (Warszawa 2021), von 290.845 auf 377.386 (Warszawa 2023) und von 106.084 auf 118.551 (Amsterdam).
- Je Datensatz bleiben zwei historisch markierte Projekte unberücksichtigt. Die konkreten Projekt-IDs, Kosten und Zustimmungszahlen wurden in `benchmarks/selection_comparison.md` dokumentiert.
- Fachliche Einschränkung: Diese Kennzahlen zeigen breitere Auswahl und höhere Kantenabdeckung, beweisen für sich allein aber keine normative Überlegenheit oder Fairness. Weitere Robustheits- und Verteilungsanalysen bleiben erforderlich.


## 2026-12-02 – Reihenfolge-Robustheit

- Alle drei Pabulib-Datensätze wurden mit zwei Projekt-Reihenfolge-Permutationen (Seeds 7 und 19) erneut ausgewertet.
- Zusätzlich wurde je Datensatz die Reihenfolge der Wähler und Zustimmungslisten permutiert.
- In allen neun kontrollierten Varianten blieb die ausgewählte Projektmenge identisch zur Baseline; die Gesamtausgaben blieben gleich.
- Das Ergebnis ist ein begrenzter empirischer Robustheitstest und kein allgemeiner mathematischer Beweis der Reihenfolgeunabhängigkeit.
- Dokumentation: `benchmarks/selection_comparison.md`.


## 2026-12-02 – Stadtteilbezogene Reichweitenanalyse

- Für Warszawa 2021 und 2023 wurde die Reichweite nach 18 Stadtteilen mit vorhandener Zuordnung berechnet und mit den historischen Pabulib-Auswahlmarkierungen verglichen.
- Gewichteter Reichweitengewinn: +3,10 Prozentpunkte (2021) und +3,25 Prozentpunkte (2023).
- Die Reichweiten-Spannweite zwischen den Stadtteilen schrumpft leicht: 8,96 auf 7,07 Prozentpunkte (2021) und 12,42 auf 11,25 Prozentpunkte (2023).
- Białołęka bleibt 2023 der Stadtteil mit niedrigster Reichweite (87,13 %), liegt aber 3,68 Prozentpunkte über der historischen Auswahl.
- Diese Kennzahl misst nur, ob ein Stimmzettel mindestens ein ausgewähltes Projekt unterstützt; sie misst nicht den realen lokalen Nutzen. Eine territoriale Mindestquote wäre eine eigenständige politische Nebenbedingung und nicht Teil des MES+ADD1U-Kerns.
- Artefakte: `benchmarks/neighborhood_reach.md`, `benchmarks/neighborhood_reach_2026-12-02.csv`.

## 2026-12-02 – 1.000-Punkte-Plan: MES+ADD1U-Randfälle (DE-016)

### Rollenreview
- **Software Engineer:** Leere Projektportfolios müssen vor dem nativen Engine-Aufruf abgewiesen werden. Ein formal gültiger Lauf ohne Projekte wäre fachlich irreführend und kann je nach Engine-Pfad unterschiedliche Fehlerbilder erzeugen.
- **Implementierungsentwickler:** Eingabevalidierung um den Guard „mindestens ein Projekt“ ergänzt und Regressionstests für leere Projekte, leere Stimmzettel, Nullbudget, keine Zustimmungs-Kanten und Projekte oberhalb des Budgets hinzugefügt.
- **Produktentwickler:** Bei einem gültigen Stimmensatz ohne Zustimmungs-Kanten wird die utilitaristische Ergänzung als solche ausgewiesen; Reichweite und Kantenabdeckung bleiben korrekt bei null.

### Umsetzung
- `backend/app/services/mes_add1u.py`: leeres Projektportfolio wird vor der Engine-Ausführung mit einem klaren Validierungsfehler abgewiesen.
- `backend/tests/test_mes_add1u.py`: fünf neue Grenzfalltests ergänzt.

### Prüfung
- Lokaler Projektstand: `PYTHONPATH=. pytest -q` → **17 bestanden**.
- Die neuen Tests decken leere Projekte, leere Stimmzettel, Nullbudget, null Zustimmungs-Kanten und nicht finanzierbare Projekte ab.
- Die Remote-Commits wurden geschrieben; eine separate CI-/Render-Ausführung des Remote-HEAD ist noch nicht bestätigt.

### 1.000-Punkte-Plan
- Arbeitspaket **DE-016 – Randfälle für leere und triviale Eingaben prüfen** abgeschlossen: **8 Punkte**.
- Dokumentierter Planfortschritt: **167 / 1.000 Punkte** (vorher 159).
- Nächster offener Punkt in Phase 2: Gleichstände deterministisch behandeln und durch gezielte Regressionstests absichern.



## 2026-12-02 – 1.000-Punkte-Plan: deterministische Gleichstände (DE-017)

### Rollenreview
- **Software Engineer:** Native C++-Engine und Python-Fallback nutzen stabile Sortierung. Bei identischen MES-Scores gewinnt damit das zuerst in der eingefrorenen Prozessreihenfolge stehende Projekt; die utilitaristische Ergänzung nutzt dieselbe stabile Reihenfolgelogik bei gleicher Zustimmungszahl.
- **Implementierungsentwickler:** Regressionstest mit zwei gleich teuren Projekten und identischem Unterstützerkreis ergänzt. Das Ergebnis kippt nachvollziehbar mit der ausdrücklich geänderten Projekt-Reihenfolge; bei identischem Snapshot bleibt es deterministisch.
- **Produktentwickler:** Tie-Breaking muss offengelegt werden, weil Projekt-Reihenfolge sonst als unsichtbarer Einfluss auf das Ergebnis wirken könnte. Die Regel wird in der Methodendokumentation erklärt und als Teil des Audit-Snapshots eingefroren.

### Umsetzung und Prüfung
- Regressionstest in `backend/tests/test_mes_add1u.py` ergänzt.
- README dokumentiert stabile Tie-Auflösung und grenzt sie ausdrücklich von einer Fairnessregel ab.
- Lokaler Testlauf: `PYTHONPATH=. pytest -q` → **18 bestanden**.
- Native C++-Engine und Python-Fallback liefern im gezielten Gleichstandsfall dieselbe Auswahl.
- Remote-Commits liegen auf `main`; Remote-CI und Live-Abnahme bleiben separat zu verifizieren.

### 1.000-Punkte-Plan
- **DE-017 – Gleichstände deterministisch behandeln:** abgeschlossen, **8 Punkte**.
- Dokumentierter Planfortschritt: **175 / 1.000 Punkte**.
- Nächster offener Punkt: DE-018 – Eingabereihenfolge systematisch variieren; bestehende Pabulib-Permutationstests sind als Basis vorhanden und müssen als automatisierte, reproduzierbare Regression abgesichert werden.


## 2026-12-02 – 1.000-Punkte-Plan: automatisierte Reihenfolge-Perturbation (DE-018)

### Rollenreview
- **Software Engineer:** Die bisherige Reihenfolge-Robustheit war nur als Ergebnistext festgehalten. Für reproduzierbare Prüfungen wird ein Runner benötigt, der Pabulib-Dateien einliest, Baseline und feste Seed-Perturbationen berechnet und maschinenlesbare Resultate schreibt.
- **Implementierungsentwickler:** Runner `backend/scripts/benchmark_order_robustness.py` erstellt. Je Datensatz werden Projekt-Reihenfolge mit Seeds 7 und 19 sowie Wähler-/Zustimmungsreihenfolge mit Seeds 31/37 perturbiert.
- **Produktentwickler:** Bericht unterscheidet ausdrücklich reproduzierbare Stabilität in diesen Datensätzen von einem mathematischen Beweis oder einer allgemeinen Fairnessgarantie.

### Ergebnisse
- Warszawa 2021: 3/3 Varianten behalten Auswahlmenge und Gesamtkosten.
- Warszawa 2023: 3/3 Varianten behalten Auswahlmenge und Gesamtkosten.
- Amsterdam West 2022: 3/3 Varianten behalten Auswahlmenge und Gesamtkosten.
- Gesamt: **9/9 Varianten bestanden**.

### Artefakte
- `backend/scripts/benchmark_order_robustness.py`
- `benchmarks/order_robustness.csv`
- `benchmarks/order_robustness.md`
- Ergänzende Verweise in `benchmarks/README.md` und `benchmarks/selection_comparison.md`.

### 1.000-Punkte-Plan
- **DE-018 – Eingabereihenfolge systematisch variieren:** abgeschlossen, **8 Punkte**.
- Dokumentierter Planfortschritt: **183 / 1.000 Punkte**.
- Nächster Punkt: DE-019 – Algorithmusversion und Parameter vollständig protokollieren; Engine-Pfad, Compiler-/Fallback-Nutzung und Eingabeparameter sollen in Auditdaten nachvollziehbar sein.


## 2026-12-02 – 1.000-Punkte-Plan: Engine- und Parameterprotokoll (DE-019)

### Rollenreview
- **Software Engineer:** Algorithmus-ID und -Version waren bereits gespeichert, aber der tatsächlich gewählte Ausführungspfad und Runtime-Umgebung fehlten im Audit-Ergebnis.
- **Implementierungsentwickler:** `get_execution_metadata()` ergänzt Compiler/Engine-Pfad, Compiler-Version, Python-/NumPy-Version, Fallback-Limit und Geldrepräsentation. Audit-Snapshot enthält jetzt Algorithmusreferenz und die expliziten Budget-, Währungs-, Projektordnungs-, Stimmzettelordnungs- und Tie-Breaking-Parameter.
- **Produktentwickler:** Audit-Export soll offenlegen, mit welcher technischen Umgebung und welchen Regeln ein Ergebnis berechnet wurde. Die Tie-Breaking-Regel wird sichtbar statt implizit gehalten.

### Prüfung
- API-Regressionstest prüft Engine-Metadaten und Parameter im Ergebnis sowie im gehashten Snapshot.
- Lokaler Projektstand: `PYTHONPATH=. pytest -q` → **18 bestanden**.
- Remote-Commits geschrieben; Remote-CI und Live-Abnahme noch nicht bestätigt.

### 1.000-Punkte-Plan
- **DE-019 – Algorithmusversion und Parameter protokollieren:** abgeschlossen, **8 Punkte**.
- Dokumentierter Planfortschritt: **191 / 1.000 Punkte**.
- Nächster Punkt: DE-020 – unabhängige Code- und Matheprüfung abschließen. Dazu wird ein reproduzierbares Prüfpaket aus Spezifikation, Referenzfällen, Differentialtests und Audit-Export vorbereitet.


## 2026-12-02 – 1.000-Punkte-Plan: strategische Zusatzstimmen / Sybil-Angriff (DE-021)

### Rollenreview
- **Software Engineer:** Der Algorithmus nimmt eindeutige `voter_key`-Werte als getrennte Stimmzettel an. Ohne vorgelagerte Identitäts-/Teilnahmeprüfung kann ein Angreifer mehrere Kennungen verwenden.
- **Implementierungsentwickler:** Synthetisches Angriffsszenario mit 100 Ausgangsstimmen, drei disjunkten Gruppen (40/35/25), drei Projekten zu je 30 und Budget 60 umgesetzt. Ein Sweep von 0 bis 40 zusätzlichen Kennungen wurde berechnet.
- **Produktentwickler:** Die technische Demo darf nicht als abstimmungssicher dargestellt werden. Identitätsprüfung und Einmalteilnahme sind zwingende Pilot-Blocker; die Identität darf dabei nicht mit dem konkreten Stimmzettel verknüpft werden.

### Ergebnis
- Ohne Zusatzstimmen: Auswahl **p0 + p1**.
- Mit **11 zusätzlichen künstlichen Stimmen** für p2: Auswahl wechselt zu **p0 + p2**.
- Das Budget bleibt in beiden Fällen vollständig ausgeschöpft.
- Der Test zeigt eine konkrete Integritätslücke der Demo, nicht einen mathematischen Fehler von MES+ADD1U.

### Artefakte und Prüfung
- `backend/scripts/strategic_manipulation_scenarios.py`
- `benchmarks/strategic_manipulation.md`
- `benchmarks/strategic_sybil_sweep.csv`
- Regressionstest ergänzt: verschiedene neue `voter_key`-Werte können im aktuellen Modell als zusätzliche Stimmen gezählt werden.
- Lokaler Testlauf: **19 bestanden**.

### Unabhängige Referenzprüfung (DE-020 – in Arbeit)
- Ein zusätzlicher Runner vergleicht native C++-Engine und NumPy-Fallback gegen die archivierte JavaScript-Referenz.
- **100/100** deterministisch erzeugte Zufallsfälle stimmen bei Auswahl und Gesamtkosten überein.
- Das ersetzt keine externe unabhängige Code-/Matheprüfung; DE-020 bleibt offen, bis eine qualifizierte externe Prüfung vorliegt.

### 1.000-Punkte-Plan
- **DE-021 – Strategische Zusatzstimmen simulieren:** abgeschlossen, **9 Punkte**.
- Dokumentierter Planfortschritt: **200 / 1.000 Punkte**.
- Nächster Punkt: DE-022 – Approval-Ballot-Strategien untersuchen (selektive vs. überinklusive Zustimmung).


## 2026-12-02 – 1.000-Punkte-Plan: Approval-Ballot-Strategien (DE-022)

### Rollenreview
- **Software Engineer:** Approval-Ballots enthalten nur Zustimmungslisten; die Verteilungsregel kann daher auf strategisches Zurückhalten oder zusätzliche Zustimmungen reagieren.
- **Implementierungsentwickler:** Ein festes synthetisches Profil mit 40 Stimmen und vier Projekten wird in drei Varianten ausgewertet: Ausgangsprofil, selektives Zurückhalten und überinklusive Zustimmung.
- **Produktentwickler:** Bürger müssen die Wirkung der Abstimmungsform verstehen. Strategische Anreize und Budgetreste sind transparent zu machen; der Befund ist kein Beweis allgemeiner Manipulierbarkeit in jeder Situation.

### Ergebnis
- Ausgangsprofil: Auswahl **p3, p0, p2**, Kosten 68, Restbudget 5.
- Vier von 40 Stimmen (10 %) halten Zustimmung für p3 zurück: Auswahl wechselt zu **p0, p1, p2**, Kosten 56, Restbudget 17.
- Fünf von 40 Stimmen (12,5 %) fügen p1 zusätzlich hinzu: Auswahl wechselt zu **p1, p0, p2**, Kosten 56, Restbudget 17.
- Das sind synthetische strategische Beispiele, keine realen Abstimmungsdaten.

### Artefakte und Prüfung
- `backend/scripts/approval_strategy_scenarios.py`
- `benchmarks/approval_strategy_scenarios.md`
- `benchmarks/approval_strategy_results.csv`
- Regressionstest ergänzt.
- Lokaler Testlauf: **20 bestanden**.

### 1.000-Punkte-Plan
- **DE-022 – Approval-Ballot-Strategien untersuchen:** abgeschlossen, **9 Punkte**.
- Dokumentierter Planfortschritt: **209 / 1.000 Punkte**.
- DE-020 bleibt mit 100/100 Referenz-Differentialfällen vorbereitet, aber bis zur externen unabhängigen Prüfung nicht gutgeschrieben.
- Nächster Punkt: DE-023 – Koalitions- und Blockverhalten modellieren.


## 2026-12-02 – 1.000-Punkte-Plan: Koalitions- und Blockverhalten (DE-023)

### Rollenreview
- **Software Engineer:** Koordinierte Stimmabgabe durch bestehende, eindeutig gezählte Personen ist von Sybil-/Mehrfachidentitäten zu unterscheiden. Sie ist nicht durch einfache Duplikatserkennung lösbar.
- **Implementierungsentwickler:** Sweep mit 100 Stimmen in drei disjunkten Gruppen (40/35/25), drei gleich teuren Projekten und Budget 60 ergänzt. Mitglieder der p1-Gruppe verschieben koordiniert ihre Zustimmung zu p2.
- **Produktentwickler:** Das Ergebnis muss als Sensitivitätsanalyse und nicht als Manipulationsnachweis dargestellt werden. Bürgerinformation muss erklären, wie Approval-Zustimmungen aggregiert werden.

### Ergebnis
- Baseline wählt p0+p1.
- Ab einer koordinierten Gruppe von **6 Personen (6 % des Elektorats)** wechselt die Auswahl zu p0+p2.
- Das Budget bleibt vollständig genutzt.
- Synthetisches Beispiel; keine realen Abstimmungsdaten.

### Artefakte und Prüfung
- `backend/scripts/coalition_block_scenarios.py`
- `benchmarks/coalition_block_scenarios.md`
- `benchmarks/coalition_block_sweep.csv`
- Regressionstest ergänzt.
- Lokaler Testlauf: **21 bestanden**.

### 1.000-Punkte-Plan
- **DE-023 – Koalitions- und Blockverhalten modellieren:** abgeschlossen, **9 Punkte**.
- Dokumentierter Planfortschritt: **218 / 1.000 Punkte**.
- DE-020 bleibt offen bis zur externen unabhängigen Prüfung; 100/100 Referenz-Differentialfälle sind reproduzierbar dokumentiert.
- Nächster Punkt: DE-024 – Projektaufspaltung untersuchen.


## 2026-12-02 – 1.000-Punkte-Plan: Projektaufspaltung (DE-024)

### Rollenreview
- **Software Engineer:** Projekt-IDs und Kosten sind für den Algorithmus eigenständige Vorhaben. Ohne fachliche Gruppierung können künstlich zerlegte Teilprojekte die Verteilungsentscheidung verändern.
- **Implementierungsentwickler:** Ein reproduzierbarer Fall mit 30 Stimmen, vier Projekten und Budget 90 vergleicht ein Projekt p1 (Kosten 26) mit zwei Teilprojekten (je 13), die dieselben sechs Zustimmungen erhalten.
- **Produktentwickler:** Die Kommune braucht Moderationsregeln, um Dubletten, zusammenhängende Vorhaben und echte unabhängig umsetzbare Teilprojekte zu unterscheiden. Der Algorithmus soll diese politische/administrative Einordnung nicht selbst treffen.

### Ergebnis
- Ursprüngliche Projekte: Auswahl p0, p3, p2; Kosten 82.
- Nach Aufteilung von p1: Auswahl p0, p3, p1a, p1b; Kosten 81.
- Die Aufspaltung verdrängt p2 und bringt beide Teilprojekte in die Auswahl.
- Synthetischer Sensitivitätstest, kein Beweis, dass jede Aufspaltung vorteilhaft ist.

### Artefakte und Prüfung
- `backend/scripts/project_splitting_scenario.py`
- `benchmarks/project_splitting_scenarios.md`
- `benchmarks/project_splitting_results.csv`
- Regressionstest ergänzt.
- Lokaler Testlauf: **22 bestanden**.

### 1.000-Punkte-Plan
- **DE-024 – Projektaufspaltung untersuchen:** abgeschlossen, **9 Punkte**.
- Dokumentierter Planfortschritt: **227 / 1.000 Punkte**.
- Nächster Punkt: DE-025 – Projektzusammenlegung untersuchen.


## 2026-12-02 – 1.000-Punkte-Plan: Projektzusammenlegung (DE-025)

### Rollenreview
- **Software Engineer:** Das Zusammenführen zweier Projekte ändert sowohl Kosten als auch die Menge der zustimmenden Personen. Es ist daher nicht nur eine UI-Kosmetik, sondern verändert den Algorithmusinput.
- **Implementierungsentwickler:** Synthetischer Vergleich mit 35 Stimmen, Budget 45 und zwei getrennten Projekten (Kosten 14 und 17) gegenüber einem gemeinsamen Projekt (Kosten 31, Unterstützervereinigung).
- **Produktentwickler:** Die Verwaltung muss nachvollziehbare Kriterien für Zusammenlegung veröffentlichen und Änderungen vor Abstimmungsbeginn transparent machen.

### Ergebnis
- Getrennt: Auswahl p1, p3, p2; Kosten 37; Restbudget 8.
- Zusammengeführt: Auswahl p3, p0+p1; Kosten 41; Restbudget 4.
- Die Zusammenlegung ändert die Auswahl und erhöht die Gesamtkosten der ausgewählten Projekte.
- Nur tatsächlich zusammenhängende, nicht unabhängig umsetzbare Vorhaben sollten zusammengelegt werden; Moderationsentscheidung dokumentieren.

### Artefakte und Prüfung
- `backend/scripts/project_merging_scenario.py`
- `benchmarks/project_merging_scenarios.md`
- `benchmarks/project_merging_results.csv`
- Regressionstest ergänzt.
- Lokaler Testlauf: **23 bestanden**.

### 1.000-Punkte-Plan
- **DE-025 – Projektzusammenlegung untersuchen:** abgeschlossen, **9 Punkte**.
- Dokumentierter Planfortschritt: **236 / 1.000 Punkte**.
- Nächster Punkt: DE-026 – Kostenmanipulation und Kostenschätzung testen.


## 2026-12-02 – 1.000-Punkte-Plan: Kostenmanipulation und Kostenschätzung (DE-026)

### Rollenreview
- **Software Engineer:** Projektkosten sind unmittelbarer Input der Budgetverteilung. Kleine Abweichungen können eine andere Kombination finanzierter Projekte erzeugen.
- **Implementierungsentwickler:** Kosten von p1 wurden in einem festen synthetischen Profil von 15 bis 42 Einheiten variiert; alle anderen Eingaben blieben konstant.
- **Produktentwickler:** Kosten müssen vor Abstimmung plausibilisiert werden. Nachträgliche Änderungen erfordern eine nachvollziehbare Regel und dürfen alte Stimmen nicht stillschweigend auf neue Projektkosten anwenden.

### Ergebnis
- Bei gemeldeten Kosten p1 = 22 wird p1 ausgewählt (p0, p3, p1; Gesamtkosten 77).
- Bei Kosten p1 = 23 wird stattdessen p2 ausgewählt (p0, p3, p2; Gesamtkosten 82).
- Eine Änderung um **eine einzige Kosteneinheit** verändert damit die Projektauswahl.
- Synthetischer Sensitivitätstest, keine reale Kostenschätzung.

### Artefakte und Prüfung
- `backend/scripts/cost_estimation_sensitivity.py`
- `benchmarks/cost_estimation_sensitivity.md`
- `benchmarks/cost_estimation_sensitivity.csv`
- Regressionstest ergänzt.
- Lokaler Testlauf: **24 bestanden**.

### 1.000-Punkte-Plan
- **DE-026 – Kostenmanipulation und Kostenschätzung testen:** abgeschlossen, **8 Punkte**.
- Dokumentierter Planfortschritt: **244 / 1.000 Punkte**.
- Nächster Punkt: DE-027 – kleine und große Projektportfolios vergleichen.


## 2026-12-02 – 1.000-Punkte-Plan: kleine, mittlere und große Portfolios (DE-027)

### Rollenreview
- **Software Engineer:** Für die Skalierung müssen Voterzahl, Projektzahl und Zustimmungs-Kanten getrennt betrachtet werden. Algorithmuslaufzeit ist nicht gleich API-/Datenbanklaufzeit.
- **Implementierungsentwickler:** Drei deterministische synthetische Szenarien wurden mit der nativen C++-Engine gemessen: 100×5, 1.000×50 und 5.000×250 Stimmen×Projekte.
- **Produktentwickler:** Die Demo soll auch größere Bürgerbudgets verarbeiten können; Berichte müssen Reichweite und Budgetnutzung neben Laufzeit zeigen.

### Ergebnisse (lokale Engine-Messung)
- Klein: 100 Stimmen, 5 Projekte, 189 Kanten, 0,0035 s.
- Mittel: 1.000 Stimmen, 50 Projekte, 7.622 Kanten, 0,0411 s.
- Groß: 5.000 Stimmen, 250 Projekte, 99.880 Kanten, 0,4275 s.
- Großer Fall: 164 Projekte ausgewählt, 599.767 von 600.000 Budgeteinheiten verwendet, 100 % Wählerreichweite.
- Laufzeiten sind keine Render-/Produktions-SLAs und enthalten keine API-/Datenbanklast.

### Artefakte und Prüfung
- `backend/scripts/portfolio_scale_benchmark.py`
- `benchmarks/portfolio_scale_benchmark.md`
- `benchmarks/portfolio_scale_benchmark.csv`
- Reproduzierbarer Medium-Scale-Test ergänzt.
- Lokaler Testlauf: **25 bestanden**.

### 1.000-Punkte-Plan
- **DE-027 – kleine und große Projektportfolios vergleichen:** abgeschlossen, **8 Punkte**.
- Dokumentierter Planfortschritt: **252 / 1.000 Punkte**.
- Nächster Punkt: DE-028 – adversariale Testdatensätze aufbauen.


## 2026-12-02 – 1.000-Punkte-Plan: DE-028 adversariale Testdatensätze

### Rollenreview
- **Software Engineer:** Die sechs Manipulationsrunner und zugehörigen Regressionstests lagen verteilt in Scripts und Testcode. Ein zentraler versionierter Katalog verbessert Auffindbarkeit und Nachvollziehbarkeit, ohne synthetische Profile als reale Wahlbeobachtung auszugeben.
- **Implementierungsentwickler:** Ein JSON-Fixture-Katalog mit Schema-Version, Szenario-ID, Budget, Projektkosten, Manipulationsbeschreibung, erwarteten Baseline-/Angriffsauswahlen sowie Runner-/Testverweisen wurde ergänzt.
- **Produktentwickler:** Die Szenarien zeigen, dass Verfahrensregeln zu Identität, Projektmoderation und Kostenschätzung neben der Verteilungslogik als eigene Schutzschichten behandelt werden müssen.

### Umsetzung
- Neu: `backend/tests/fixtures/adversarial_scenarios.json`.
- Katalog enthält sieben Einträge: Sybil-Identitätsinflation, selektives Zurückhalten, überinklusive Zustimmung, koordinierte Bestandskoalition, Projektaufspaltung, Projektzusammenlegung und Kostenschätzungssensitivität.
- Regressionstest prüft Schema-Version, Vollständigkeit, eindeutige Szenario-IDs, positive Budgets/Kosten, veränderte erwartete Auswahlen sowie Existenz der referenzierten Runner und Testnamen.
- Neue Commits:
  - Fixture-Katalog: `5231b1aa953ee46813921c907c2c91ffedf491eb`
  - Katalog-Regressionstest: `061b1ae1343d5fe8be4e9e559277462a18e89bdb`
  - Roadmap-Fortschreibung: `0cc93c6365208a35e35ac90657c02a75ec38d48e`

### Prüfung
- Lokaler Lauf: `PYTHONPATH=. pytest -q` – **26 bestanden**.
- Die sechs Szenariogruppen wurden separat in der adversarialen Suite ausgeführt.
- Einschränkung: Lokale Tests bestätigen nicht automatisch den Remote-CI- oder Render-Live-Stand.

### 1.000-Punkte-Plan
- **DE-028 – adversariale Testdatensätze aufbauen:** abgeschlossen, **8 Punkte**.
- Dokumentierter Planfortschritt: **260 / 1.000 Punkte**.
- Nächster Punkt: **DE-029 – Sensitivitätsanalyse durchführen** (systematische Variation von Stimmenprofilen, Projektkosten und Portfolio-Parametern).


## 2026-12-02 – 1.000-Punkte-Plan: DE-029 systematische Sensitivitätsanalyse

### Rollenreview
- **Software Engineer:** Eine deterministische, reproduzierbare Sensitivitätsanalyse ergänzt die Einzelbeispiele. Feste Seeds und separate Faktoren verhindern, dass zufällige Änderungen unbemerkt vermischt werden.
- **Implementierungsentwickler:** Ein Runner variiert Projektkostenschätzungen, Zustimmungskanten und Gesamtbudget unabhängig voneinander und misst Auswahlüberlappung (Jaccard), Auswahländerungsrate, Budgetnutzung, Reichweite, Kantenabdeckung und Laufzeit.
- **Produktentwickler:** Die Ergebnisse zeigen, wie kleine Änderungen bei Kostenschätzung oder verfügbarem Budget die Auswahl beeinflussen können. Die Befunde sind ein Anlass für transparente Kostenprüfung und Szenarioerklärungen, nicht für eine automatische Fairnessbehauptung.

### Umsetzung
- Neu: `backend/scripts/parameter_sensitivity_analysis.py`.
- Neu: `backend/tests/test_sensitivity_analysis.py` mit Reproduzierbarkeits- und Jaccard-Tests.
- Neu: `benchmarks/parameter_sensitivity.md` und `benchmarks/parameter_sensitivity_summary.csv`.
- Benchmark-Index `benchmarks/README.md` ergänzt.
- Synthetisches Profil: 500 Stimmzettel, 30 Projekte, Budget 9.000, Seed 20261202.
- 150 Läufe: 10 Replikate je Kosten-, Zustimmungskanten- und Budgetvariation.

### Befunde
- Kostensteigerungen um 1/5/10 % änderten die Auswahl in 100 % der Replikate; Kostensenkungen um 1/5 % in 0 %, um 10 % in 10 %.
- Eine Budgetsenkung um 1/5/10 % änderte die Auswahl in 100 % der Replikate; Budgeterhöhungen um 1/5 % in 0 %, um 10 % in 100 %.
- Zustimmungskanten-Perturbationen ergaben Auswahländerungsraten von 30 % (1 %), 80 % (5 %) und 70 % (10 %). Die nicht monotone Folge ist für endliche diskrete Szenarien möglich und keine allgemeine Gesetzmäßigkeit.
- Ein zweiter Lauf mit demselben Seed reproduzierte alle Kennzahlen und Auswahlwerte exakt; nur Laufzeitwerte variierten erwartungsgemäß.

### Prüfung
- `PYTHONPATH=. pytest -q`: **28 bestanden** (lokaler Arbeitsstand).
- 150 Sensitivitätsläufe erfolgreich.
- Remote-CI und Render-Live-Test sind damit nicht automatisch bestätigt.

### 1.000-Punkte-Plan
- **DE-029 – Sensitivitätsanalyse durchführen:** abgeschlossen, **8 Punkte**.
- Dokumentierter Planfortschritt: **268 / 1.000 Punkte**.
- Nächster Punkt: **DE-030 – Robustheitsbericht fachlich freigeben**.


## 2026-12-02 – 1.000-Punkte-Plan: DE-030 integrierter Robustheitsbericht

### Rollenreview
- **Software Engineer:** Reproduzierbarkeit bei gleicher Eingabe ist strikt von Resistenz gegen veränderte oder manipulierte Eingaben zu unterscheiden. Die Reihenfolge-Tests zeigen nur erstere Eigenschaft.
- **Implementierungsentwickler:** Die verfügbaren Runner, Differentialtests und Sensitivitätsmessungen wurden in einem gemeinsamen Bericht mit den jeweiligen Aussagegrenzen zusammengeführt.
- **Produktentwickler:** Ein demokratisches Verfahren benötigt neben dem Algorithmus verbindliche Regeln für Teilnahme, Projektmoderation, Kostenprüfung, Beschwerden und öffentliche Nachvollziehbarkeit.

### Ergebnis
- Neu: `benchmarks/robustness_assessment.md`.
- Benchmark-Index verlinkt den Bericht.
- Der Bericht ordnet Sybil-/Mehrfachstimmen, strategische Approval-Ballots, Koalitionsverhalten, Projektaufspaltung/-zusammenlegung, Kostenschätzungen und systematische Sensitivität ein.
- Schutzmaßnahmen und Pilot-Blocker sind benannt: datenschutzfreundliche Einmalteilnahme, Stimmgeheimnis, Moderationsregeln, Kostenprüfung, Auditierbarkeit, Datenschutz, Sicherheit, Persistenz und kommunalrechtliche Governance.

### Abnahmeentscheidung
- Interner Review-Entwurf erstellt.
- **DE-030 bleibt offen und erhält keine Punkte**, bis eine unabhängige fachliche Freigabe vorliegt.
- **DE-020 (externe Code-/Matheprüfung) bleibt ebenfalls offen.** Interne Tests sind keine externe Zertifizierung.
- Aktueller dokumentierter Fortschritt bleibt **268 / 1.000 Punkte**.

### Nächster Schritt
Unabhängige fachliche Review-Kapazität organisieren; parallel die nächsten Fairness- und Verteilungsmetriken vorbereiten, ohne den Robustheitsbericht als freigegeben auszugeben.


## 2026-12-02 – 1.000-Punkte-Plan: DE-031 Wählerreichweite validieren

### Rollenreview
- **Software Engineer:** Die Kennzahlen müssen unabhängig vom MES+ADD1U-Auswahlcode nachrechenbar sein, damit C++- und Python-Pfade nicht ihre eigene Berechnung bestätigen.
- **Implementierungsentwickler:** Eine separate Referenzfunktion berechnet Reichweite, Zustimmungs-Kantenabdeckung und maximale Zahl ausgewählter Projekte je Stimmzettel.
- **Produktentwickler:** Reichweite und Kantenabdeckung sind unterschiedliche Aussagen und müssen im Dashboard mit klaren Definitionen erklärt werden. Keine der Kennzahlen darf als allgemeiner Fairness-Score bezeichnet werden.

### Umsetzung
- Neu: `backend/app/services/participation_metrics.py`.
- Neu: `backend/tests/test_participation_metrics.py`.
- Neu: `benchmarks/participation_metrics.md`; Benchmark-Index ergänzt.
- Handprüfbares Beispiel: vier Stimmzettel, fünf Zustimmungs-Kanten. Auswahl pA ergibt 50 % Wählerreichweite und 40 % Kantenabdeckung; Auswahl pA+pB ergibt 75 % und 80 %.
- Regressionstests vergleichen die Engine-Ausgabe sowohl im Python-Fallback als auch im nativen C++-Pfad mit der unabhängigen Referenzberechnung.

### Prüfung
- `PYTHONPATH=. pytest -q`: **36 bestanden** (lokaler Arbeitsstand).
- Leere Zustimmungsprofile, doppelte Stimmzettel-IDs, doppelte Zustimmungs-Kanten und unbekannte Stimmzettel-IDs werden getestet.
- Keine automatische Aussage über soziale oder territoriale Fairness; diese Analysen bleiben eigene Arbeitspakete.

### 1.000-Punkte-Plan
- **DE-031 – Metriken für Wählerreichweite validieren:** abgeschlossen, **8 Punkte**.
- Dokumentierter Planfortschritt: **276 / 1.000 Punkte**.
- DE-030 bleibt bis zur unabhängigen fachlichen Freigabe offen.


## 2026-12-02 – 1.000-Punkte-Plan: DE-032 Zustimmungs-Kantenabdeckung auswerten

### Rollenreview
- **Software Engineer:** Die Kennzahl wurde direkt aus den Projekt-Unterstützerlisten neu aggregiert und gegen die bekannten Gesamtbenchmarks abgeglichen.
- **Implementierungsentwickler:** Ein Runner berechnet Gesamt-, Projekt- und Quartilswerte; Quartile werden stabil nach Kennzahl und Projekt-ID gebildet.
- **Produktentwickler:** Die Quartile zeigen einen deutlichen Budgeteffekt: teure Projekte werden seltener ausgewählt. Das muss als Zielkonflikt zwischen Projektkosten, Zustimmung und Anzahl finanzierbarer Projekte erklärt werden, nicht als automatischer Fairnessbeweis.

### Ergebnisse der Originaldatensätze
- Warszawa 2021: 576.470 von 793.661 Zustimmungs-Kanten ausgewählt (**72,63 %**); Wählerreichweite **97,20 %**.
- Warszawa 2023: 377.386 von 648.967 Kanten (**58,15 %**); Reichweite **95,59 %**.
- Amsterdam West 2022: 118.551 von 172.658 Kanten (**68,66 %**); Reichweite **99,49 %**.
- Die Top-10-Projekte bündeln je Datensatz rund 31–36 % aller Zustimmungs-Kanten.
- In allen drei Datensätzen sinkt die Auswahlrate deutlich vom günstigsten zum teuersten Kostenquartil. Beispiel Warszawa 2023: 91,43 % im günstigsten Quartil gegenüber 11,76 % im teuersten.
- Die Auswahlrate steigt über die Unterstützerquartile in allen drei Datensätzen; das ist deskriptiv und kein Beweis normativer Fairness.

### Umsetzung und Prüfung
- Neu: `backend/scripts/analyze_approval_edge_coverage.py`.
- Neu: `backend/tests/test_approval_edge_analysis.py`.
- Neu: `benchmarks/approval_edge_coverage.md`, `approval_edge_coverage_overall.csv` und `approval_edge_coverage_groups.csv`.
- Der Runner erzeugt zusätzlich Projekt-für-Projekt-Details aus den Original-Pabulib-Dateien.
- Lokale Testsuite: **38 bestanden**.
- Die Quartile sind relative Ranggruppen, keine demografischen oder geografischen Gruppen.

### 1.000-Punkte-Plan
- **DE-032 – Zustimmungs-Kantenabdeckung auswerten:** abgeschlossen, **8 Punkte**.
- Dokumentierter Planfortschritt: **268 / 1.000 Punkte**.
- DE-030 bleibt bis zur unabhängigen fachlichen Freigabe offen.
- Nächster Arbeitsschritt: **DE-033 – Stadtteil- und Sozialraumdaten prüfen**.


## Fortschrittsabgleich des 1.000-Punkte-Plans

- Beim Abgleich der 160 Arbeitspakete mit den tatsächlich als abgeschlossen dokumentierten Punkten wurde eine zwischenzeitliche Überzählung von 16 Punkten festgestellt.
- Die autoritative Summe aus den Arbeitspaketstatus beträgt **268 / 1.000 Punkte**, nicht 284.
- Die Excel- und CSV-Arbeitsliste wurde auf denselben Stand gebracht: DE-021 bis DE-029 sowie DE-031 und DE-032 ergänzt; DE-030 bleibt wegen fehlender unabhängiger Freigabe offen.
- Künftige Fortschrittsmeldungen werden aus den abgeschlossenen Arbeitspaketen und ihren Punktwerten abgeleitet, nicht aus manuell fortgeschriebenen Summen.


## 2026-12-02 – 1.000-Punkte-Plan: DE-033 Stadtteilzuordnungen auditieren

### Rollenreview
- **Software Engineer:** Die Stadtteilspalte muss gegen die erwarteten 18 offiziellen Namen geprüft werden. Fehlende Werte dürfen nicht still imputiert oder in einen Stadtteil hineingezählt werden.
- **Implementierungsentwickler:** Ein Runner liest die VOTES-Metadaten der Pabulib-Dateien erneut ein, prüft deklarierte und tatsächliche Zeilen, eindeutige Wähler-IDs, unbekannte Projekt-IDs und Stadtteilnamen und berechnet die Reichweite erneut.
- **Produktentwickler:** Die fehlenden Stadtteilangaben sind vollständig auf Online-Stimmzettel konzentriert. Die Gruppe „ohne Angabe“ darf daher nicht als 19. Stadtteil oder als zufällige Stichprobenlücke interpretiert werden.

### Befunde
- Warszawa 2021: 95.899/95.899 Stimmen, 106/106 Projekte, 18 bekannte Stadtteile, 0 doppelte Wähler-IDs, 0 unbekannte Projekt-IDs oder Stadtteilnamen.
- Warszawa 2023: 78.904/78.904 Stimmen, 138/138 Projekte, 18 bekannte Stadtteile, 0 doppelte Wähler-IDs, 0 unbekannte Projekt-IDs oder Stadtteilnamen.
- Fehlende Zuordnung: 618 (0,6444 %) in 2021 und 609 (0,7718 %) in 2023; sämtliche Fälle aus dem Online-Abstimmungsweg.
- Gewichtete Reichweite nur für die 18 bekannten Stadtteile: +3,10 pp (2021) und +3,25 pp (2023).
- Die zuvor berichtete höhere Reichweitenänderung in der Gruppe „ohne Angabe“ wird nicht als räumlicher Fairnessbefund gewertet.

### Umsetzung und Prüfung
- Neu: `backend/scripts/audit_neighborhood_assignments.py`.
- Neu: `backend/tests/test_neighborhood_assignment_audit.py`.
- Neu: `benchmarks/neighborhood_assignment_audit.md` und `neighborhood_assignment_audit.csv`.
- Lokale Testsuite: **39 bestanden**.
- Amsterdam West besitzt in diesem Datensatz keine vergleichbare Stadtteilspalte und wurde deshalb nicht in den Stadtteil-Audit aufgenommen.

### 1.000-Punkte-Plan
- **DE-033 – Stadtteil- und Sozialraumdaten prüfen:** abgeschlossen, **8 Punkte**.
- Dokumentierter Planfortschritt: **276 / 1.000 Punkte**.
- Nächster Arbeitsschritt: **DE-034 – Reichweitenverteilung zwischen Gruppen messen**.


## 2026-12-02 – 1.000-Punkte-Plan: DE-034 Reichweitenverteilung zwischen Gruppen

### Rollenreview
- **Software Engineer:** Streuungsmaße werden aus den 18 bekannten Stadtteilgruppen berechnet; fehlende Online-Zuordnungen werden nicht in die Stadtteilverteilung eingerechnet.
- **Implementierungsentwickler:** Ein Runner berechnet ungewichtete und gewichtete Mittelwerte/Standardabweichungen, Spannweite sowie P90-P10-Abstand. Tests decken Handrechnung und Ausschluss fehlender Gruppen ab.
- **Produktentwickler:** Die Unterschiede zwischen Stadtteilen werden kleiner, aber nicht aufgehoben. Ein hoher stadtweiter Mittelwert darf die niedrigste Stadtteil-Reichweite nicht verdecken.

### Ergebnisse
- Warszawa 2021: ungewichtete Standardabweichung 2,06 → 1,72 pp; Spannweite 8,96 → 7,07 pp; P90-P10 3,97 → 3,15 pp.
- Warszawa 2023: ungewichtete Standardabweichung 2,71 → 2,42 pp; Spannweite 12,42 → 11,25 pp; P90-P10 4,04 → 2,96 pp.
- Gewichtete Standardabweichung: 1,60 → 1,28 pp (2021) und 3,41 → 3,16 pp (2023).
- Die Verringerung ist moderat und kein normativer Fairnessbeweis. Stadtteilreichweite misst keine soziale Lage und keinen realen lokalen Nutzen.

### Umsetzung und Prüfung
- Neu: `backend/scripts/analyze_neighborhood_reach_disparity.py`.
- Neu: `backend/tests/test_neighborhood_reach_disparity.py`.
- Neu: `benchmarks/neighborhood_reach_disparity.md` und `neighborhood_reach_disparity.csv`.
- Lokale Testsuite: **42 bestanden**.

### 1.000-Punkte-Plan
- **DE-034 – Reichweitenverteilung zwischen Gruppen messen:** abgeschlossen, **8 Punkte**.
- Dokumentierter Planfortschritt: **284 / 1.000 Punkte**.
- DE-030 bleibt bis zur unabhängigen fachlichen Freigabe offen.
- Nächster Arbeitsschritt: **DE-035 – Kleine Minderheiten-Szenarien testen**.


## 2026-12-02 – 1.000-Punkte-Plan: DE-035 kleine Minderheiten-Szenarien

### Rollenreview
- **Software Engineer:** Gruppenreichweite wird getrennt von Gesamt-Reichweite berechnet, damit ein guter Aggregatwert nicht automatisch als gleichmäßige Abdeckung interpretiert wird.
- **Implementierungsentwickler:** 28 deterministische Szenarien variieren Minderheitenanteil, Projektfragmentierung, Kosten und Cross-Support.
- **Produktentwickler:** Die Ergebnisse machen einen demokratischen Zielkonflikt sichtbar: Kleine Gruppen können bei knappen Budgets ohne ausgewähltes Projekt bleiben. Eine Quote oder Mindestversorgung wäre eine eigenständige politische Regel, keine implizite Eigenschaft des Algorithmus.

### Befunde
- Bei 1–20 % Minderheitenanteil wurde in der Baseline kein Minderheitenprojekt ausgewählt; bei 30–40 % wurde es ausgewählt.
- Bei 1 % lag die Gesamt-Reichweite bei 74,3 %, während die Minderheitenreichweite 0 % betrug.
- Bei 20 % reichte im konstruierten Cross-Support-Fall die zusätzliche Zustimmung von 5 % der Mehrheit, um das Minderheitenprojekt auszuwählen.
- Fragmentierung und höhere Projektkosten verändern die Auswahl und die Reichweite der Gruppen.

### Umsetzung und Prüfung
- Neu: `backend/scripts/minority_group_scenarios.py`.
- Neu: `backend/tests/test_minority_group_scenarios.py`.
- Neu: `benchmarks/minority_group_scenarios.md` und `minority_group_scenarios.csv`.
- **45 Tests bestanden** (lokaler Arbeitsstand).
- Alle Szenarien sind synthetisch und keine Prognose realer Bevölkerungsgruppen.

### 1.000-Punkte-Plan
- **DE-035 – Kleine Minderheiten-Szenarien testen:** abgeschlossen, **8 Punkte**.
- Dokumentierter Planfortschritt: **292 / 1.000 Punkte**.
- Nächster Arbeitsschritt: **DE-036 – Territoriale Quoten als getrennte Variante modellieren**.
- DE-030 bleibt bis zur unabhängigen fachlichen Freigabe offen.


## 2026-12-02 – 1.000-Punkte-Plan: DE-036 territoriale Mindestquote als separate Variante

### Rollenreview
- **Software Engineer:** Die territoriale Regel wird als separate Post-Processing-Variante implementiert. Der MES+ADD1U-Kern bleibt unverändert.
- **Implementierungsentwickler:** Vier synthetische Verteilungen vergleichen Baseline und eine Regel, die zunächst ein höchstunterstütztes Projekt je Bezirk innerhalb eines Drittels des Budgets sichert und danach mit der MES+ADD1U-Auswahlreihenfolge auffüllt.
- **Produktentwickler:** Die Regel verbessert in ungleich verteilten Szenarien die Reichweite des kleinsten Bezirks, kann aber weniger Zustimmungs-Kanten abdecken. Das ist eine politische Abwägung und keine rein technische Optimierung.

### Ergebnisse
- Im Szenario 70/20/10 steigt die Gesamt-Reichweite von 72 % auf 80 %; der kleinste Bezirk C steigt von 0 % auf 80 %.
- Gleichzeitig fällt die Kantenabdeckung von 71,33 % auf 53,33 %.
- Bei 34/33/33 wählt die Baseline bereits ein Projekt je Bezirk; die Mindestregel verändert die Auswahl nicht.
- Gleiches Budgetdrittel ist nur eine illustrative Regel, keine Empfehlung.

### Umsetzung und Prüfung
- Neu: `backend/scripts/territorial_quota_scenarios.py`.
- Neu: `backend/tests/test_territorial_quota_scenarios.py`.
- Neu: `benchmarks/territorial_quota_scenarios.md` und `territorial_quota_scenarios.csv`.
- Lokale Testsuite: **47 bestanden**.

### 1.000-Punkte-Plan
- **DE-036 – Territoriale Quoten als getrennte Variante modellieren:** abgeschlossen, **7 Punkte**.
- Dokumentierter Planfortschritt: **299 / 1.000 Punkte**.
- Nächster Arbeitsschritt: **DE-037 – Budgetverteilung gegen alternative Verfahren vergleichen**.
- DE-030 bleibt bis zur unabhängigen fachlichen Freigabe offen.


## Fortschrittsabgleich DE-036

- DE-036 liegt in der zweiten Hälfte der Phase 4 und hat gemäß 75-Punkte-Phasenverteilung **7**, nicht 8 Punkte.
- Die Fortschrittssumme wurde deshalb von 300 auf **299 / 1.000 Punkte** korrigiert.
- Die Excel-/CSV-Arbeitsliste stimmt mit dieser Summe überein.


## 2026-12-02 – 1.000-Punkte-Plan: DE-037 Vergleich alternativer Budgetverteilungsverfahren

### Rollenreview
- **Software Engineer:** Alle Baselines verwenden dieselben Projektkosten und Zustimmungsprofile. Zufallsvergleiche erhalten feste Seeds und werden über 100 Wiederholungen gemittelt.
- **Implementierungsentwickler:** Verglichen werden MES+ADD1U, Greedy nach absoluter Unterstützerzahl, Greedy nach Unterstützer/Kosten, historische Pabulib-Auswahl und zufällige zulässige Projektauswahlen.
- **Produktentwickler:** Kein Verfahren ist auf allen Kennzahlen überlegen. Die Auswahl der Kennzahl ist eine politische Zielentscheidung; Reichweite, Kantenabdeckung, Projektzahl und Fairness dürfen nicht vermischt werden.

### Ergebnisse
- MES+ADD1U erreicht in allen drei Datensätzen höhere Reichweite als absolute Support-Greedy und die historische Auswahl.
- Greedy nach Unterstützer/Kosten wählt deutlich mehr Projekte und erzielt teils höhere Kantenabdeckung; in Warszawa 2023 ist seine Reichweite jedoch niedriger als bei MES+ADD1U.
- Zufallsauswahlen liegen im Mittel bei deutlich geringerer Reichweite und Kantenabdeckung trotz nahezu vollständiger Budgetnutzung.
- Die historische Pabulib-Auswahl ist kein Ground Truth und kein Accuracy-Maß.

### Umsetzung und Prüfung
- Neu: `backend/scripts/compare_budget_allocation_methods.py`.
- Neu: `backend/tests/test_budget_method_comparison.py`.
- Neu: `benchmarks/budget_method_comparison.md` und `budget_method_comparison_summary.csv`.
- Lokale Testsuite: **50 bestanden**.
- Die Baselines sind bewusst einfach und transparent, aber keine normativ neutralen Alternativen.

### 1.000-Punkte-Plan
- **DE-037 – Budgetverteilung gegen alternative Verfahren vergleichen:** abgeschlossen, **7 Punkte**.
- Dokumentierter Planfortschritt: **306 / 1.000 Punkte**.
- Nächster Arbeitsschritt: **DE-038 – Verteilungswirkungen verständlich visualisieren**.
- DE-030 bleibt bis zur unabhängigen fachlichen Freigabe offen.


## 2026-12-03 00:11 CET – Review: Stimmenquellen vor Ergebnisberechnung

### Ausgangsprüfung
- GitHub main steht bei Commit d2bfd5a627b6d6d23174814a1c7d9f674c325794 (DE-037).
- backend/app/routers/processes.py lädt in calculate_result sämtliche Ballots gemeinsam und übergibt sie an MES+ADD1U. Eine Prüfung gegen gemischte manuelle und SIM-Stimmen fehlt.
- backend/tests/test_api.py prüft getrennte Dashboard-Zählung und das reservierte SIM-Präfix, aber keinen Mixed-source-Fall für POST /result.
- README kennzeichnet das Produkt korrekt als Demo ohne Identitäts-/Wahlberechtigungsprüfung.
- Render läuft auf main mit Auto-Deploy bei Commit. Letzter bestätigter Deploy dep-dc88m3mq1p3s73cvu8cg ist live auf Commit 160877877dc7f0403d2de03faa69c2dc0862c8e6. Der aktuelle GitHub-HEAD ist nicht als deployed bestätigt.

### Rollenreview
- Software Engineer: Dashboard-Zählung trennt Quellen, die Berechnung jedoch nicht. Gemischte Quellen müssen vor dem Engine-Aufruf mit HTTP 409 abgewiesen werden.
- Implementierungsentwickler: MES+ADD1U bleibt unverändert. Kleinster sicherer Patch: Guard auf eingefrorenem Ballot-Satz, Tests für manuell-only, SIM-only und mixed; Audit-Snapshot um Quellklasse ergänzen.
- Produktentwickler: Ein Demo-Lauf soll entweder ausschließlich manuelle Teststimmen oder ausschließlich synthetische Simulationsstimmen enthalten. Gemischte Daten dürfen nicht als ein Verteilungslauf dargestellt werden.

### Gemeinsame Entscheidung
Priorität ist die serverseitige Erzwingung einer einheitlichen Stimmenquelle pro MES+ADD1U-Lauf. Algorithmus und ADD1U bleiben unverändert. Keine echte Identitäts- oder Wahlberechtigungsprüfung wird behauptet.

### Umsetzung und Blockade
- Kein Code wurde verändert: In dieser Ausführungsumgebung ist kein beschreibbarer Checkout des aktuellen GitHub-HEAD verfügbar.
- Daher konnten weder Tests auf aktuellem HEAD ausgeführt noch neue Regressionstests sicher ergänzt werden. Es wurde bewusst kein ungetesteter API-Patch veröffentlicht.
- Diese Meeting-Notiz ist die einzige Änderung dieses Durchlaufs.

### Tests
- backend/tests/test_api.py geprüft; der Mixed-source-Regressionstest fehlt.
- Tests auf aktuellem Remote-HEAD: nicht ausgeführt, da kein beschreibbarer Checkout bzw. Remote-CI-Ausführungszugriff verfügbar war.
- Keine früheren lokalen Testergebnisse als aktuelle Remote-Tests ausgegeben.

### Commit und Deployment
- Commit: wird mit dieser Dokumentationsänderung erstellt.
- Kein Deploy ausgelöst. Letzter bestätigter Live-Deploy bleibt dep-dc88m3mq1p3s73cvu8cg auf dem älteren Commit 1608778.

### Nächster konkreter Schritt
1. Beschreibbaren Checkout von aktuellem main oder GitHub Actions/CI-Ausführung bereitstellen.
2. calculate_result muss gemischte Quellen vor MES+ADD1U mit HTTP 409 zurückweisen.
3. Tests für manuell-only, SIM-only und mixed ergänzen; Audit-Snapshot um ballot_source und getrennte Zähler erweitern.
4. Gesamte Testsuite ausführen, erst danach Code committen und Auto-Deploy/Live-Status prüfen.


## 2026-12-03 01:05 CET – Automatisches Review-Meeting

### Ausgangsprüfung
- GitHub-Default-Branch `main`: HEAD `a1bd31f1791b5e51ca86cfd68f4614df4195c60a` (Commit: „Document mixed ballot source review and implementation blocker“, 2026-12-02 23:11:46 UTC).
- Letzter Render-Deploy: `dep-dc88m3mq1p3s73cvu8cg`, Status `live`, Commit `160877877dc7f0403d2de03faa69c2dc0862c8e6` (2026-12-02 21:19 UTC). Damit ist der aktuelle GitHub-HEAD nicht live.
- Render-Service: Auto-Deploy bei Commits aktiviert, Branch `main`, Runtime Python, Build `pip install -e ./backend`, Start `cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
- Backend-API-Testdatei vorhanden: `backend/tests/test_api.py`. Sie deckt den gemischten Fall derzeit nicht ab: Der vorhandene End-to-End-Test legt 250 SIM-Ballots und danach einen manuellen Ballot im selben Prozess an, schließt den Prozess und erwartet eine erfolgreiche MES+ADD1U-Auswertung mit 251 Stimmen. Die aktuelle Route `POST /{process_id}/result` liest sämtliche Ballots gemeinsam ein. Das ist ein konkreter Widerspruch zur geforderten strikten Quellen-Trennung.
- Workflow-Ausführung für HEAD `a1bd31f`: keine GitHub Actions Runs gefunden. Die erwarteten Test-/Requirements-Dateien unter den geprüften Pfaden waren nicht vorhanden; ein vollständiger Checkout oder Remote-Test-Runner steht in dieser Ausführung nicht zur Verfügung.

### Rollenreview
- **Software Engineer (Architektur/API/Sicherheit):** Die Ergebnisroute aggregiert aktuell alle Ballots, ohne Quelle zu trennen. Die Unterscheidung im Dashboard ist keine serverseitige Integritätsgrenze. Risiko: synthetische Simulationsdaten können gemeinsam mit manuellen Teststimmen als ein Abstimmungsergebnis ausgewertet werden. Empfehlung: Quellenklassifikation als persistentes Feld statt alleiniger Präfix-Konvention; bis zur Migration muss der Mischfall fail-closed abgewiesen werden.
- **Implementierungsentwickler (Code/Algorithmus/Tests/Performance):** MES+ADD1U selbst bleibt unverändert. Der aktuelle API-Test bestätigt unbeabsichtigt gerade das Mischen. Empfehlung: Tests für manual-only, SIM-only und mixed; Mischfall muss vor Engine-Aufruf mit HTTP 409 enden. Der SIM-only-Demo-Pfad darf als ausdrücklich synthetischer Lauf bestehen bleiben.
- **Produktentwickler (Bürgerprozess/UX/Anforderungen):** Ein Prozesslauf braucht eine eindeutig ausgewiesene Datenquelle. Empfehlung: UI zeigt vor Berechnung den Modus und die Zahl der manuellen bzw. synthetischen Stimmen; Mischprozesse können nicht als ein Ergebnis dargestellt werden. Das Produkt bleibt ausdrücklich Demo ohne Identitäts- oder Wahlberechtigungsprüfung.

### Gemeinsame Entscheidung
Höchste Priorität ist die serverseitige Quellen-Trennung am Berechnungsendpunkt. Der bestehende MES+ADD1U-Algorithmus wird nicht verändert oder angenähert. Der Demo-Modus muss weiterhin synthetische Tests erlauben, aber ein gemeinsamer Lauf aus manuellen und synthetischen Stimmen ist zu blockieren.

### In diesem Durchlauf abgeschlossener Schritt
- Dieses Review und der reproduzierbare Befund wurden in `MEETING_LOG.md` dokumentiert.
- Keine Code- oder Testdatei wurde verändert: Ohne beschreibbaren Checkout und ausführbare Testumgebung wäre eine sichere Änderung mit anschließender Testausführung nicht belegbar.

### Testergebnisse
- Repository-Testbestand wurde geprüft, aber in diesem Durchlauf **nicht ausgeführt**.
- Für HEAD `a1bd31f` wurden keine GitHub Actions Runs gefunden.
- Daher gibt es keine neue Testpass-/Fail-Aussage. Der vorhandene Test, der manuelle und SIM-Stimmen gemeinsam berechnet, ist als zu ändernder Regressionstest identifiziert.

### Commit und Deployment
- Dokumentationsänderung: folgt mit diesem Commit.
- Kein Deployment ausgelöst: Es wurde kein Anwendungscode geändert und der letzte Live-Deploy ist älter als der aktuelle `main`-HEAD.

### Nächster konkreter Schritt
Beschreibbaren Checkout/CI-Ausführung für `main` herstellen; danach `calculate_result` so ändern, dass manuelle und synthetische Ballots vor dem MES+ADD1U-Aufruf klassifiziert werden und gemischte Quellen HTTP 409 erhalten. Den bestehenden End-to-End-Test auf getrennte Prozesse umstellen und Tests für manual-only, SIM-only und mixed ausführen. Erst nach erfolgreichem vollständigem Testlauf committen und anschließend Render-Deploy samt API-Smoke-Test verifizieren.


## 2026-12-03 02:11 CET – PR-Review zur Trennung manueller und synthetischer Stimmen

### Ausgangsprüfung
- GitHub `main`: HEAD `8d93c83d6b75597218e770f1f26319c54f74fe85` (letzter Commit: Review-Protokoll).
- Offener PR #1: „Enforce strict separation of manual and synthetic ballot sources“; Branch `automation/ballot-source-separation-20261202`.
- Render-Service: Auto-Deploy bei Commits auf `main`; letzter Deploy `dep-dc88m3mq1p3s73cvu8cg`, Status `live`, Build erfolgreich, deployed Commit `160877877dc7f0403d2de03faa69c2dc0862c8e6`. Der PR-Branch ist nicht live.
- GitHub Actions: Für den geprüften main-HEAD und die verfügbare PR-Ausführung wurden keine Workflow-Runs gefunden.
- Die Remote-Testdatei im PR-Branch enthält weiterhin den alten End-to-End-Test `test_full_demo_flow_with_bulk_simulation_and_audited_allocation`: Er erzeugt 250 synthetische SIM-Stimmen und danach eine manuelle Teststimme im selben Prozess und erwartet anschließend HTTP 200 für `POST /result`. Die neue Route im selben Branch weist genau diese Mischung vorher mit HTTP 409 ab. Damit widersprechen sich Test und Implementierung; die im PR-Text genannten 35 bestandenen Tests sind durch keinen GitHub-Actions-Lauf dieses Branches bestätigt.

### Rollenreview
- **Software Engineer (Architektur/API/Sicherheit):** Positiv: `calculate_result` klassifiziert die Quellen vor dem Engine-Aufruf und blockiert gemischte Bestände mit HTTP 409. Audit-Snapshot und Ergebnis enthalten Quelltyp und getrennte Zähler. Risiko: Die Klassifikation basiert weiterhin auf dem reservierten `SIM-`-Präfix statt einem persistierten Quellfeld; für den ausdrücklich begrenzten Demo-Betrieb ist das dokumentiert, aber keine belastbare Identitätskontrolle. Vorschlag: Später persistentes `source`-Attribut ergänzen, nicht in diesem Schritt.
- **Implementierungsentwickler (Code/Algorithmus/Tests/Performance):** Der MES+ADD1U-Aufruf selbst bleibt unverändert. Kritischer Befund: Der bestehende End-to-End-Test auf dem PR-Branch ist jetzt logisch inkompatibel mit der neuen Sperre und muss in zwei getrennte Prozesse aufgeteilt werden. Zusätzlich fehlt ein expliziter erfolgreicher manual-only Allocation-Test. Vorschlag: Simulation-only Test beibehalten, manual-only Erfolg ergänzen, mixed 409 ohne Audit nachweisen; dann vollständige Suite in CI ausführen.
- **Produktentwickler (Bürgerprozess/UX/Anforderungen):** Ein Prozess darf nur eine Quellart für eine Ergebnisberechnung enthalten. Nutzer benötigen getrennte Demo-Prozesse für manuelle Teststimmen und synthetische Simulation. UI-Hinweise müssen klarstellen, dass auch manuelle Stimmen keine echten Bürgerstimmen sind.

### Gemeinsame Entscheidung
PR #1 ist inhaltlich der richtige Entwicklungsschritt, aber noch nicht merge- oder deploy-fähig. Vorrang hat die Korrektur des widersprüchlichen End-to-End-Tests und die Ergänzung eines manual-only Regressionstests. MES+ADD1U bleibt unverändert. Das Produkt bleibt Demo ohne echte Identitäts- oder Wahlberechtigungsprüfung.

### In diesem Durchlauf abgeschlossener Schritt
- PR #1 wurde fachlich geprüft; eine Änderung an Anwendungscode wurde bewusst nicht vorgenommen.
- Ein Review mit `REQUEST_CHANGES` wurde eingereicht und fordert die Trennung des alten gemischten E2E-Flows in manual-only und synthetic-only sowie den zusätzlichen manual-only Erfolgstest.
- Dieser Reviewbefund wurde in diesem Protokoll festgehalten.

### Testergebnisse
- Kein Testlauf in dieser Ausführung: Es steht kein beschreibbarer lokaler Checkout/Remote-Runner zur Verfügung.
- Kein GitHub Actions Workflow-Run für den geprüften PR-Stand gefunden.
- Statischer Testbefund: Der vorhandene PR-End-to-End-Test erwartet 200 für einen gemischten Prozess, während die implementierte Route 409 zurückgibt. PR-Tests sind daher bis zur Korrektur als nicht freigegeben zu behandeln.

### Commit und Deployment
- Dieser Protokollnachtrag wird auf `main` committed.
- Kein Deployment ausgelöst: Es wurde kein Anwendungscode geändert; Render bleibt auf `1608778`.

### Nächster konkreter Schritt
1. PR-Test `test_full_demo_flow_with_bulk_simulation_and_audited_allocation` auf einen rein synthetischen Prozess umstellen.
2. Separaten manual-only Prozess mit erfolgreicher MES+ADD1U-Auswertung und Audit-Klassifikation testen.
3. Mixed-Test auf HTTP 409 ohne Audit-Datensatz beibehalten.
4. Gesamte Suite auf dem PR-Branch in einer reproduzierbaren CI-Umgebung ausführen.
5. Erst nach grüner CI PR mergen und Render-Deploy/Live-Smoke-Test verifizieren.


## 2026-12-03 03:06 CET – Review zur Stimmenquellen-Trennung

### Ausgangsprüfung
- GitHub `main`: HEAD `d67ff4536223df1515219dec39c6dd3f3c4d3abb`.
- Verfügbare Branches: `main` und `automation/ballot-source-separation-20261202`.
- Letzter Render-Deploy: `dep-dc88m3mq1p3s73cvu8cg`, Status `live`; deployed Commit `160877877dc7f0403d2de03faa69c2dc0862c8e6`. Build und Deploy-Ereignisse waren erfolgreich. Render Auto-Deploy steht auf Commits nach `main`.
- GitHub Actions für Push auf den geprüften HEAD: keine Workflow-Runs zurückgegeben.
- Der vorherige PR-Review dokumentiert einen Konflikt: Ein E2E-Test mischt 250 SIM-Stimmen und eine manuelle Teststimme und erwartet HTTP 200, während die neue Berechnungsroute gemischte Quellen mit HTTP 409 ablehnen soll.
- Der Remote-Code der Berechnungsroute klassifiziert weiterhin anhand des reservierten `SIM-`-Präfixes. Das ist nur Demo-Klassifikation, keine Identitäts- oder Wahlberechtigungsprüfung.

### Rollenreview
- **Software Engineer (Architektur/API/Sicherheit):** Die Sperre muss vor dem MES+ADD1U-Aufruf liegen. Der Präfixmechanismus ist für die Demo transparent, aber keine belastbare Authentifizierung. Empfehlung: Im nächsten Schritt die vorhandene Sperre durch explizite API-Tests absichern; persistente Quellenfelder erst separat planen.
- **Implementierungsentwickler (Code/Algorithmus/Tests/Performance):** Der Testkonflikt ist konkret und weiterhin ungelöst. Erforderlich sind getrennte manual-only und synthetic-only Erfolgsfälle sowie ein mixed-Fall mit HTTP 409 und ohne Audit-Datensatz. MES+ADD1U darf nicht verändert oder angenähert werden.
- **Produktentwickler (Bürgerprozess/UX/Anforderungen):** Manuelle Teststimmen sind keine echten Bürgerstimmen. Demo-Prozesse müssen eine eindeutige Stimmenquelle haben; synthetische und manuelle Stimmen dürfen nicht gemeinsam ein Verteilungsergebnis erzeugen.

### Gemeinsame Entscheidung
Höchste Priorität bleibt die Korrektur des widersprüchlichen Integrationstests im Branch `automation/ballot-source-separation-20261202` und die Ergänzung eines erfolgreichen manual-only Berechnungs-/Audit-Tests. Der synthetic-only Fall bleibt separat. Der gemischte Fall muss HTTP 409 liefern und darf keinen Audit-Datensatz erzeugen.

### Umsetzung und Blockade in diesem Durchlauf
- Es wurde keine Anwendungscodeänderung vorgenommen.
- Die verfügbare GitHub-Integration kann Dateien lesen und bestehende Dateien ersetzen, stellt in diesem Durchlauf aber keinen ausführbaren Checkout/Test-Runner bereit. Ohne Tests auszuführen wäre ein Code-Commit entgegen der Freigaberegel unsicher.
- Für den geprüften Main-HEAD wurden keine GitHub-Actions-Runs gefunden. Daher sind weder die PR-Aussage zu 35 bestandenen Tests noch der aktuelle Teststatus unabhängig bestätigt.
- Ein sicherer, abgeschlossener Code-/Testschritt war unter diesen Bedingungen nicht möglich. Es wurde deshalb kein spekulativer Code geändert und kein Deployment ausgelöst.

### Testergebnisse
- GitHub Actions: keine Runs für Push auf `d67ff4536223df1515219dec39c6dd3f3c4d3abb`.
- Lokale/Remote-Tests in diesem Durchlauf: nicht ausführbar, da kein Checkout/Test-Runner bereitgestellt wurde.
- Statischer Befund: Der dokumentierte gemischte E2E-Test widerspricht der HTTP-409-Sperre.

### Commit und Deployment
- Nur dieses Meeting-Protokoll wird aktualisiert; kein Anwendungscode-Commit.
- Render bleibt auf Deploy `dep-dc88m3mq1p3s73cvu8cg` / Commit `1608778`. Kein neues Deployment ausgelöst.

### Nächster konkreter Schritt
1. Schreibbaren Checkout des Branches `automation/ballot-source-separation-20261202` in einer CI- oder lokalen Python-Umgebung bereitstellen.
2. Den bisherigen gemischten E2E-Test in getrennte synthetic-only und manual-only Prozesse aufteilen.
3. Manual-only Berechnung und Audit, synthetic-only Berechnung sowie mixed HTTP 409 ohne Audit mit Regressionstests absichern.
4. Gesamte Testsuite ausführen und Ergebnisse im PR veröffentlichen.
5. Erst nach grünen Tests committen/mergen; danach Render-Build, Deploy und Live-Smoke-Test verifizieren.


## 2026-12-03 04:07 CET – Review: Stimmenquellen-Trennung und Remote-Testkonflikt

### Ausgangsprüfung
- GitHub `main` HEAD vor diesem Review: `b96b228f0bddc051e44d5850f27518a9fc20cf89`.
- Branch `automation/ballot-source-separation-20261202` existiert und enthält bereits einen Schutz in `backend/app/routers/processes.py`: gemischte manuelle und SIM-markierte Ballots werden vor dem MES+ADD1U-Aufruf mit HTTP 409 abgewiesen; Quellentyp und getrennte Zähler werden im Audit/Ergebnis abgelegt.
- Der aktuelle `main`-Stand enthält diesen Schutz noch nicht. `main`s `calculate_result` führt derzeit alle gespeicherten Ballots gemeinsam der Engine zu.
- Der PR-Branch-Test `test_full_demo_flow_with_bulk_simulation_and_audited_allocation` legt 250 synthetische und eine manuelle Stimme an und erwartet weiterhin HTTP 200. Das widerspricht dem Schutz im PR-Branch.
- Weitere PR-Branch-Tests prüfen bereits mixed → HTTP 409 ohne Audit und synthetic-only → erfolgreich, im Audit als `synthetic_simulation` markiert. Ein expliziter manual-only Erfolgs-/Audit-Test fehlt.
- Render-Service ist mit GitHub `main` verbunden, Auto-Deploy bei Commits ist aktiv. Letzter Deploy: `dep-dc88m3mq1p3s73cvu8cg`, Status `live`, Build erfolgreich; deployed Commit `160877877dc7f0403d2de03faa69c2dc0862c8e6`. Kein neuerer Deploy für den aktuellen GitHub-HEAD.
- Im verfügbaren Render-Eventfenster ist kein neuer Build/Deploy für die nachfolgenden Commits sichtbar. Für den geprüften aktuellen HEAD wurden keine GitHub-Actions-Runs vorgelegt.

### Rollenreview
- **Software Engineer (Architektur/API/Sicherheit):** Die Schutzlogik ist im PR-Branch bereits an der richtigen Stelle vor dem Algorithmusaufruf. Der aktuelle Hauptbranch ist jedoch weiterhin ungeschützt. Das `SIM-`-Präfix ist lediglich eine Demo-Klassifikation, keine Identitäts- oder Wahlberechtigungsprüfung. Empfehlung: PR-Testkonflikt beheben, CI ausführen, erst dann mergen.
- **Implementierungsentwickler (Code/Algorithmus/Tests/Performance):** Der MES+ADD1U-Kern bleibt unangetastet. Konkreter Testfehler: Der alte E2E-Test erwartet bei gemischten Quellen weiterhin 200. Er muss zu einem synthetic-only Erfolgsfall werden; ein manual-only Erfolgs-/Audit-Test muss ergänzt werden. Der Mixed-Test muss HTTP 409 und fehlenden Audit-Datensatz bestätigen. Ohne ausführbare Testumgebung darf kein Testpass behauptet werden.
- **Produktentwickler (Bürgerprozess/UX/Anforderungen):** Manuelle Eingaben sind ausschließlich Teststimmen; SIM-Stimmen sind synthetische Simulation. Beide Prozessarten sollen getrennt vorgeführt und im Ergebnis klar bezeichnet werden. Es gibt keine echte Identitäts- oder Teilnahmeberechtigungsprüfung.

### Gemeinsame Entscheidung
Vorrangig wird der PR-Testbestand konsistent mit der bereits implementierten Quellenregel gemacht: synthetic-only und manual-only jeweils separat erfolgreich testen; mixed weiterhin mit HTTP 409 ohne Audit ablehnen. MES+ADD1U bleibt die alleinige Verteilungsgrundlage und wird nicht verändert.

### Umsetzung und Blockade
- In diesem Durchlauf wurde keine Anwendungscode- oder Testdatei geändert: Die verfügbare GitHub-Integration kann Dateien lesen und committen, bietet hier aber keinen ausführbaren Checkout oder Test-Runner. Ein Commit ohne geforderte Testausführung wäre nicht sicher.
- Als abgeschlossener Schritt wurde dieser aktuelle Remote-Befund samt präziser Testinkonsistenz, Rollenentscheidungen und nächstem Schritt in diesem Meeting-Protokoll festgehalten.

### Testergebnisse
- Keine Tests in diesem Durchlauf ausgeführt.
- Kein grüner CI-Run für den geprüften HEAD verifiziert.
- Statischer Befund: Der bestehende PR-E2E-Test mischt Stimmenquellen und erwartet 200, obwohl die PR-Implementierung für genau diesen Fall 409 vorsieht. Der PR-Teststand ist daher nicht freigabefähig.

### Commit und Deployment
- Nur `MEETING_LOG.md` wird auf `main` aktualisiert; kein Anwendungscode-Commit.
- Kein Deployment ausgelöst. Render bleibt auf `dep-dc88m3mq1p3s73cvu8cg` / Commit `1608778`.

### Nächster konkreter Schritt
1. Einen beschreibbaren Checkout von `automation/ballot-source-separation-20261202` in CI oder einer Python-Umgebung mit Backend-Abhängigkeiten bereitstellen.
2. Den bisherigen gemischten E2E-Test in synthetic-only und manual-only Prozesse aufteilen.
3. Manual-only Berechnung/Audit ergänzen; mixed → HTTP 409 und Audit-404 beibehalten.
4. `PYTHONPATH=. pytest -q -p no:cacheprovider` vollständig ausführen.
5. Erst nach grünen Tests committen und PR #1 aktualisieren; danach Merge, Render-Build und Live-Smoke-Test separat verifizieren.


## 2026-12-03 05:09 CET – Review: PR-Testkonflikt und nicht freigegebener Quellen-Schutz

### Ausgangsprüfung
- GitHub `main` HEAD vor diesem Review: `110443bf170606ff60795c62f677c1ef08aaea7a` (jüngster Commit: Dokumentation).
- Offener PR #1: `automation/ballot-source-separation-20261202` → `main`.
- PR-Branch `backend/app/routers/processes.py`: enthält bereits die Prüfung vor `run_mes_add1u`; gemischte manuelle und SIM-markierte Ballots werden mit HTTP 409 abgewiesen. Quellenklassifikation und getrennte Zähler werden im Audit-Snapshot und Ergebnis abgelegt.
- PR-Branch `backend/tests/test_api.py`: der bestehende Test `test_full_demo_flow_with_bulk_simulation_and_audited_allocation` legt 250 synthetische und eine manuelle Stimme an und erwartet anschließend HTTP 200. Das widerspricht der Implementierung im selben Branch. Ein eigener manual-only Erfolgs-/Audit-Test fehlt.
- Im PR-Branch sind bereits ein Mixed-Test (409 und Audit-404) sowie ein Synthetic-only-Audit-Test vorhanden.
- `main` enthält den neuen Quellen-Schutz noch nicht; sein `calculate_result` leitet die gespeicherten Ballots weiterhin gemeinsam an MES+ADD1U weiter.
- Render-Deploy `dep-dc88m3mq1p3s73cvu8cg`: Status `live`, deployed Commit `160877877dc7f0403d2de03faa69c2dc0862c8e6`; kein neuerer Deploy für den aktuellen GitHub-HEAD nachgewiesen.
- Für den geprüften HEAD wurde in diesem Durchlauf kein erfolgreicher CI-Testlauf verifiziert.

### Rollenreview
- **Software Engineer (Architektur/API/Sicherheit):** Die Sperre muss vor dem Engine-Aufruf bleiben. Der PR implementiert das im Backend korrekt, aber der Hauptbranch ist bis zum Merge ungeschützt. Das `SIM-`-Präfix ist ausschließlich eine Demo-Klassifikation, keine Identitäts- oder Wahlberechtigungsprüfung. Vorschlag: PR-Testkonflikt beheben, CI abwarten, erst danach mergen.
- **Implementierungsentwickler (Code/Algorithmus/Tests/Performance):** Der MES+ADD1U-Kern ist im PR-Branch unverändert. Konkreter Konflikt: der gemischte E2E-Test erwartet 200, obwohl die Route 409 liefert. Der Test muss in synthetic-only und manual-only getrennt werden; der Mixed-Test muss 409 und fehlendes Audit bestätigen. Ohne ausführbare Testumgebung darf kein Testpass behauptet werden.
- **Produktentwickler (Bürgerprozess/UX/Anforderungen):** Manuelle Eingaben sind ausschließlich Teststimmen, SIM-Stimmen sind synthetische Simulationen. Für Demonstrationen sind getrennte Prozesse und eindeutige Quellenlabels erforderlich. Keine echte Bürgerbeteiligung oder Wahlprüfung wird behauptet.

### Gemeinsame Entscheidung
Höchste Priorität ist die Korrektur des PR-Integrationstests: Synthetic-only und manual-only jeweils separat erfolgreich testen; Mixed muss HTTP 409 liefern und darf keinen Audit-Datensatz erzeugen. MES+ADD1U bleibt unverändert und ist die festgelegte Verteilungsgrundlage.

### Umsetzung und Blockade
- Ein sicherer Code-/Testschritt konnte in dieser Ausführung nicht abgeschlossen werden: Die verfügbaren GitHub-Funktionen erlauben Remote-Dateizugriff und Datei-Commits, stellen hier aber keinen beschreibbaren Checkout mit ausführbarem Python-/pytest-Runner bereit.
- Deshalb wurde keine Testdatei geändert und kein ungetesteter Anwendungscode committed.
- Als genau ein abgeschlossener Schritt wurde dieser verifizierte Reviewbefund samt Rollenbeiträgen, Entscheidung und Blockade in `MEETING_LOG.md` dokumentiert.

### Testergebnisse
- Tests in diesem Durchlauf: nicht ausgeführt; kein neuer Testpass behauptet.
- Statischer Befund: PR-Implementierung gibt bei gemischten Quellen 409 zurück, während der alte gemischte End-to-End-Test 200 erwartet.
- GitHub Actions: kein erfolgreicher Lauf für den geprüften aktuellen HEAD verifiziert.

### Commit und Deployment
- Nur `MEETING_LOG.md` wurde aktualisiert; Anwendungscode unverändert.
- Kein Deployment ausgelöst, da keine Anwendungscodeänderung und keine bestandene Build-/Testpipeline vorliegen.
- Render bleibt auf Deploy `dep-dc88m3mq1p3s73cvu8cg` / Commit `160877877dc7f0403d2de03faa69c2dc0862c8e6` (`live`).

### Nächster konkreter Schritt
1. Schreibbaren Checkout des PR-Branches `automation/ballot-source-separation-20261202` in CI oder einer Python-Umgebung bereitstellen.
2. Den gemischten E2E-Test in synthetic-only und manual-only Prozesse aufteilen.
3. Manual-only Berechnung und Audit explizit testen; Mixed → HTTP 409 und Audit-404 beibehalten.
4. Vollständige Testsuite mit `PYTHONPATH=. pytest -q -p no:cacheprovider` ausführen.
5. Nur bei grünen Tests PR aktualisieren/mergen; danach Render-Build, Deploy und Live-Smoke-Test verifizieren.



## 2026-12-03 06:06 CET – Review: Stimmenquellen-Schutz und PR-Testkonflikt

### Ausgangsprüfung
- GitHub `main` vor diesem Review: `3f27112a6ccd272377dcf2679c679f051a46d26e` (jüngster Commit: Review-Protokoll vom 03.12.).
- Verfügbare Branches: `main` und `automation/ballot-source-separation-20261202`.
- `main` enthält in `backend/app/routers/processes.py` weiterhin keine serverseitige Sperre gegen gemischte manuelle und synthetische Ballots. Der Route `POST /{process_id}/result` führt derzeit alle gespeicherten Ballots gemeinsam an MES+ADD1U weiter.
- Der PR-Branch enthält dagegen bereits eine Prüfung vor `run_mes_add1u`: gemischte Quellen führen zu HTTP 409; Quellklassifikation und getrennte Zähler werden im Audit-Snapshot und Ergebnis gespeichert.
- PR-Branch `backend/tests/test_api.py`: Der alte Test `test_full_demo_flow_with_bulk_simulation_and_audited_allocation` legt 250 synthetische und eine manuelle Stimme im selben Prozess an und erwartet HTTP 200. Das widerspricht der Sperre im selben Branch. Zusätzlich existieren ein Mixed-Test (409 und Audit-404) sowie ein Synthetic-only-Audit-Test. Ein erfolgreicher Manual-only-Berechnungs-/Audit-Test fehlt weiterhin.
- GitHub Combined Status für `main` HEAD: keine Statuschecks zurückgegeben. GitHub Actions Push-Runs für diesen Commit: leere Liste.
- Render-Service `demokratie-effizient-machen`: Branch `main`, Auto-Deploy bei Commit aktiviert, Service nicht suspendiert. Letzter Deploy `dep-dc88m3mq1p3s73cvu8cg` ist `live`, Build beendet; deployed Commit `160877877dc7f0403d2de03faa69c2dc0862c8e6`. Damit läuft weiterhin ein älterer Stand als GitHub `main`. Kein neuerer Deploy ist vorhanden.

### Rollenreview
- **Software Engineer (Architektur/API/Sicherheit):** Die PR-Sperre liegt an der richtigen Sicherheitsgrenze vor dem Engine-Aufruf. Risiko: `main` ist noch ungeschützt, solange PR #1 nicht integriert ist. Die SIM-Präfixklassifikation ist nur für die Demo geeignet und stellt keine Identitäts- oder Wahlberechtigungsprüfung dar. Empfehlung: PR-Testkonflikt zuerst beheben, nicht vor grüner CI mergen.
- **Implementierungsentwickler (Code/Algorithmus/Tests/Performance):** Der Algorithmuskern MES+ADD1U muss unverändert bleiben. Der PR-Testbestand ist widersprüchlich: gemischter Alt-Test erwartet 200, die Route liefert 409. Es fehlen der getrennte Manual-only-Erfolgs-/Audit-Test und ein erfolgreicher vollständiger Testlauf. Empfehlung: Alt-Test in einen Synthetic-only-Ablauf umstellen, Manual-only ergänzen, Mixed-409/kein-Audit beibehalten und danach die gesamte Suite ausführen.
- **Produktentwickler (Bürgerprozess/UX/Anforderungen):** Ein Demo-Prozess muss genau eine Stimmenquelle repräsentieren. Manuelle Stimmen sind ausdrücklich manuelle Teststimmen; SIM-Stimmen bleiben synthetische Simulationsstimmen. Keine der beiden Kategorien darf als echte Bürgerbeteiligung dargestellt werden.

### Gemeinsame Entscheidung
Vorrangig ist die Konsistenz des PR-Testbestands: Synthetic-only und Manual-only jeweils separat erfolgreich berechnen und auditieren; Mixed muss HTTP 409 liefern und darf keinen Audit-Datensatz erzeugen. MES+ADD1U bleibt die festgelegte und unveränderte Verteilungsgrundlage. Das System bleibt ein Demonstrator ohne echte Identitäts- oder Wahlberechtigungsprüfung.

### Umsetzung und Blockade
- In diesem Durchlauf wurde genau ein abgeschlossener Schritt umgesetzt: dieser verifizierte Reviewbefund wurde in `MEETING_LOG.md` dokumentiert.
- Keine Anwendungscode- oder Testdatei wurde verändert. In dieser Ausführungsumgebung ist kein Repository-Checkout mit Backend-Abhängigkeiten und ausführbarem `pytest` verfügbar; die GitHub-Dateifunktionen erlauben zwar Remote-Lesen und -Committen, aber keine Testausführung. Deshalb wäre eine Teständerung ohne Ausführung entgegen der vorgegebenen Freigaberegel unsicher.
- Es wurde kein spekulativer Code geändert und kein Deployment ausgelöst.

### Testergebnisse
- Tests in diesem Durchlauf: nicht ausgeführt.
- GitHub Actions Push-Runs für den geprüften Main-HEAD: keine vorhanden.
- Combined Commit Status: keine Statuschecks zurückgegeben.
- Statischer Befund: Der bestehende PR-End-to-End-Test erwartet HTTP 200 bei gemischten Quellen, während die PR-Implementierung HTTP 409 zurückgibt. PR #1 ist daher nicht freigabefähig.

### Commit und Deployment
- Nur `MEETING_LOG.md` wird auf `main` aktualisiert; Anwendungscode unverändert.
- Deployment nicht ausgelöst: Es gab keine Anwendungscodeänderung und keine bestandene Test-/Buildpipeline.
- Render bleibt auf `dep-dc88m3mq1p3s73cvu8cg` / Commit `160877877dc7f0403d2de03faa69c2dc0862c8e6` (`live`); neuer GitHub-HEAD ist nicht live.

### Nächster konkreter Schritt
1. Einen beschreibbaren Checkout des PR-Branches `automation/ballot-source-separation-20261202` in CI oder einer Python-Umgebung mit Backend-Abhängigkeiten bereitstellen.
2. Den gemischten Alt-E2E-Test in einen Synthetic-only-Erfolgsfall umstellen.
3. Einen separaten Manual-only-Erfolgs-/Audit-Test ergänzen; Mixed → HTTP 409 und Audit-404 beibehalten.
4. Vollständige Testsuite mit `PYTHONPATH=. pytest -q -p no:cacheprovider` ausführen.
5. Nur nach grüner Testsuite PR aktualisieren/mergen; danach Render-Build, Deploy und Live-Smoke-Test verifizieren.


## 2026-12-03 07:06 CET – Review: Stimmenquellen-Schutz auf aktuellem Main-Stand

### Ausgangsprüfung
- GitHub `main` vor dem Schritt: `f77afcdb181371232cfa988a57abf94dd389a45f`.
- PR #1: offen, nicht mergebar; PR-Basis-SHA `7d4a164327208d6a95bd4f19c49455bfd3ec1a5e` liegt hinter dem aktuellen Main-HEAD. PR-Head: `c03ceaf35ae7ecb6a9aa46f01bb4358c1621b8f3`.
- Der PR-Branch enthält die Stimmenquellen-Sperre, aber der ältere End-to-End-Test mischt weiterhin 250 SIM-Stimmen mit einer manuellen Teststimme und erwartet HTTP 200. Der PR-Testbestand enthält bereits Mixed→409/kein Audit und Synthetic-only-Audit, jedoch keinen Manual-only-Erfolgs-/Audit-Test.
- Aktueller Main-Branch hatte die Sperre in `POST /processes/{id}/result` noch nicht.
- Render-Service `demokratie-effizient-machen`, Branch `main`, Auto-Deploy `yes`. Letzter Deploy: `dep-dc88m3mq1p3s73cvu8cg`, Status `live`, Commit `160877877dc7f0403d2de03faa69c2dc0862c8e6`; kein neuerer Deploy vorhanden.
- Für den geprüften PR-Head gab es keine GitHub-Actions-Runs und keine Combined Status Checks.

### Rollenreview
- **Software Engineer (Architektur/API/Sicherheit):** Die bisherige PR-Basis ist veraltet und nicht mergebar. Der Schutz muss auf dem aktuellen Main-Stand neu aufgesetzt werden, statt den divergierten PR ungeprüft zu mergen. Die Quellenprüfung muss vor dem MES+ADD1U-Aufruf stattfinden. SIM-Präfix bleibt eine Demo-Klassifikation, keine Identitätsprüfung.
- **Implementierungsentwickler (Code/Algorithmus/Tests/Performance):** Der alte E2E-Test verletzt die Quellenregel. Der Synthetic-only-Test muss rein synthetisch bleiben; ein separater Manual-only-Test muss Berechnung und Audit prüfen; Mixed muss 409 und Audit-404 liefern. MES+ADD1U-Engine und Parameter bleiben unangetastet.
- **Produktentwickler (Bürgerprozess/UX/Anforderungen):** Ein Demo-Prozess repräsentiert genau eine Quelle. Manuelle Stimmen sind manuelle Teststimmen; SIM-Stimmen sind synthetische Simulationen. Keine Darstellung als echte Bürgerbeteiligung.

### Gemeinsame Entscheidung
Die Stimmenquellen-Trennung wird auf einem neuen Branch direkt vom aktuellen Main-HEAD aufgebaut. Es werden getrennte Synthetic-only- und Manual-only-Erfolgsfälle sowie Mixed→409/kein Audit abgesichert. MES+ADD1U bleibt die festgelegte Verteilungsgrundlage. System bleibt Demo ohne echte Identitäts- oder Wahlberechtigungsprüfung.

### Genau ein abgeschlossener Entwicklungsschritt
- Neuer Branch: `fix/ballot-source-isolation-20261203`, erstellt auf aktuellem Main.
- `backend/app/routers/processes.py`: Mixed-source-Prüfung vor dem Engine-Aufruf ergänzt; Audit-Snapshot und Ergebnis protokollieren Quellenklassifikation und getrennte Zähler.
- `backend/tests/test_api.py`: widersprüchlichen gemischten E2E-Ablauf in Synthetic-only geändert; Manual-only-Erfolgs-/Audit-Test ergänzt; vorhandener Mixed→409/kein Audit-Test beibehalten.
- `README.md`: Demo-Regel zur strikten Quellentrennung dokumentiert.
- `.github/workflows/backend-tests.yml`: Backend-Pytest-Workflow ergänzt, damit der Testlauf auf GitHub reproduzierbar ist.
- MES+ADD1U-Implementierung, Algorithmusversion und Parameter nicht verändert.

### Testergebnisse
- GitHub Actions Workflow `Backend tests`, Run `47047691305`, Head `8cba800c97bdf92dfd320d0d87b209c82aee51d5`.
- Letzter beobachteter Zustand während dieses Reviews: `in_progress`; Checkout und Python-Setup erfolgreich, Dependency-Installation lief, Pytest-Schritt noch ausstehend. Daher ist noch kein Testpass behauptet.
- Lokaler pytest-Lauf in dieser Ausführung nicht verfügbar. Der GitHub-Actions-Lauf ist die vorgesehene ausführbare Validierung.

### Commit und Deployment
- Branch-Commits: API-Schutz `54f830cd3b57196fb0af3481fb953efa29372748`; Tests `c36f040b043d789cda1ce6757b6aa605b69d3170`; README `f04789d306c78480a6277871dc8cc168c602c1e8`; CI-Workflow `8cba800c97bdf92dfd320d0d87b209c82aee51d5`.
- Meeting-Log wird als letzter Commit dieses Branches aktualisiert.
- Kein Deployment ausgelöst: Tests waren zum Prüfzeitpunkt noch nicht abgeschlossen. Render bleibt auf Deploy `dep-dc88m3mq1p3s73cvu8cg` / Commit `160877877dc7f0403d2de03faa69c2dc0862c8e6` (`live`).

### Nächster konkreter Schritt
1. GitHub-Actions-Run `47047691305` bis zum Abschluss beobachten.
2. Bei Fehlern Job-Logs auswerten und nur die Ursache korrigieren; bei Erfolg den neuen Branch gegen aktuellen Main als PR zur Prüfung öffnen.
3. Erst nach grünen Tests und erfolgreicher Integration den Main-Branch deployen; anschließend Render-Deploy-ID, deployed SHA und Live-Smoke-Test verifizieren.


### Nachtrag – CI-Validierung und gefundener Fixture-Fehler (03.12.2026)
- Erster GitHub-Actions-Lauf `47047691305` auf Commit `8cba800c97bdf92dfd320d0d87b209c82aee51d5`: Dependency-Installation erfolgreich; Pytest **43 bestanden, 1 fehlgeschlagen**.
- Fehler: `tests/test_mes_add1u.py::test_versioned_adversarial_fixture_catalog_is_complete_and_linked`. Das versionierte Fixture `tests/fixtures/adversarial_scenarios.json` referenziert `test_small_project_cost_estimation_change_can_change_selection`, die im Testmodul fehlte. Das ist ein vorhandener Katalog-/Regressionstest-Widerspruch, kein Fehler in MES+ADD1U oder der neuen Quellen-Sperre.
- Korrektur: fehlenden deterministischen Kostensensitivitäts-Regressionstest gemäß Fixture-Szenario ergänzt. Der Test vergleicht unveränderte Stimmprofile bei Projektkosten 22 und 23 und prüft die erwartete MES+ADD1U-Auswahl; Algorithmuscode wurde nicht verändert.
- Zweiter GitHub-Actions-Lauf `47047785976` auf Commit `60f7deb81251efde4b08d4464e8bb11dd92dae16`: zum letzten Prüfzeitpunkt `in_progress`; Checkout und Python-Setup erfolgreich, Dependency-Installation lief, Pytest noch ausstehend. Ergebnis deshalb noch offen.
- Das Review-Protokoll wurde nach dem zweiten Laufstatus aktualisiert. Kein Merge und kein Deployment, solange der zweite Testlauf nicht erfolgreich abgeschlossen ist.


### Abschließende CI-Auswertung (03.12.2026)
- Der korrigierte GitHub-Actions-Lauf `47047785976` auf Code-/Test-Commit `60f7deb81251efde4b08d4464e8bb11dd92dae16` wurde abgeschlossen: **45 passed, 1 warning, 0 failed** in 5,63 s.
- Die Warnung betrifft die Deprecation der Starlette-TestClient-Nutzung mit httpx; sie ist nicht testblockierend und wird als separates Wartungsthema geführt.
- Der vorherige Lauf `47047691305` bleibt als dokumentierter Fehllauf sichtbar (43 passed, 1 failed); Ursache war der fehlende, im Fixture-Katalog referenzierte Kostensensitivitätstest. Der fehlende Test wurde ergänzt und der vollständige Lauf danach erfolgreich wiederholt.
- CI-Erfolg ist für den Code-/Test-Commit `60f7deb81251efde4b08d4464e8bb11dd92dae16` verifiziert. Der anschließende reine Protokoll-Commit löste einen weiteren Lauf aus; dieser war bei der letzten Statusabfrage noch in Bearbeitung.
- Deployment weiterhin nicht ausgelöst. Es bleibt erforderlich, den neuen Branch über einen Pull Request zu integrieren und danach den tatsächlichen Render-Deploy sowie Live-Smoke-Test zu prüfen.


## 2026-12-03 08:03 CET – Review: Stimmenquellen-Isolation, CI und Release-Gate

### Ausgangsprüfung (Remote-Quellen)
- GitHub-Branches: main, fix/ballot-source-isolation-20261203, automation/ballot-source-separation-20261202.
- Offene Pull Requests: PR #2 „Enforce ballot source separation on current main“ sowie der ältere PR #1. PR #2 ist der aktuelle Kandidat; PR #1 bleibt historisch/veraltet und soll nicht als Integrationsbasis verwendet werden.
- main/backend/tests/test_api.py enthält weiterhin den alten gemischten E2E-Fall (250 synthetische + 1 manuelle Stimme, danach HTTP 200). Das zeigt, dass der Schutz noch nicht in main angekommen ist.
- Im Branch fix/ballot-source-isolation-20261203 ist der E2E-Test auf synthetic-only umgestellt; separate Tests decken mixed → HTTP 409 ohne Audit, synthetic-only mit Audit-Klassifikation und manual-only mit erfolgreichem Audit ab.
- Die Branch-Implementierung in backend/app/routers/processes.py prüft die Stimmenquelle vor run_mes_add1u; Audit-Snapshot und Ergebnis enthalten Klassifikation und getrennte Zähler.
- .github/workflows/backend-tests.yml führt bei Push auf main und dem Fix-Branch sowie bei Pull Requests die vollständige Backend-Pytest-Suite aus.
- MES+ADD1U-Engine, Referenz, Algorithmusversion und Parameter sind im geprüften Branch nicht verändert.

### Rollenreview
- Software Engineer (Architektur/API/Sicherheit): Die API-Grenze im Fix-Branch ist korrekt positioniert: gemischte Quellen werden vor dem Algorithmusaufruf abgewiesen. Das SIM-Präfix bleibt eine Demo-Klassifikation und bietet keinerlei Identitäts- oder Wahlberechtigungsprüfung. Hauptrisiko: main ist weiterhin der ungeschützte Live-Stand, bis PR #2 integriert und deployed ist.
- Implementierungsentwickler (Code/Algorithmus/Tests/Performance): Der Testbestand im Fix-Branch trennt Manual-only, Synthetic-only und Mixed. GitHub Actions Run 47047785976 ist abgeschlossen; Job pytest und der Schritt Run backend test suite haben Conclusion success. Das vorherige Protokoll dokumentiert 45 passed, 1 nicht blockierende Warnung, 0 failed und 5,63 s. Der vorherige CI-Lauf 47047691305 hatte 43 passed/1 failed; die fehlende Kostensensitivitäts-Regression wurde danach ergänzt. Die Warnung betrifft die Starlette-TestClient/httpx-Deprecation.
- Produktentwickler (Bürgerprozess/UX/Anforderungen): Ein Prozess repräsentiert genau eine Quelle. Manuelle Stimmen sind manuelle Teststimmen; SIM-Stimmen sind synthetische Simulationen. Beide bleiben klar als Testdaten bezeichnet. Die Anwendung darf nicht als echte Bürgerbeteiligungs- oder Wahlplattform präsentiert werden.

### Gemeinsame Entscheidung
PR #2 ist die richtige Integrationsbasis. Nächster Freigabeschritt ist die Prüfung des aktuellen PR-Head-Checks und anschließend die Integration ausschließlich bei grünem Pflichtstatus. Kein Algorithmuswechsel und keine Vermischung von Stimmenquellen.

### Genau ein abgeschlossener Schritt in diesem Meeting
- Dieses Review samt Rollenbeiträgen, aktuellem CI-Nachweis, Deployment-Befund und konkretem Release-Gate wird in diesem Protokoll festgehalten.
- Keine Anwendungscodeänderung und keine neue Teständerung in diesem Meeting: Die vorhandenen Remote-Tests im Fix-Branch decken die drei Quellenfälle bereits ab; es wurde keine zusätzliche Testlücke festgestellt.

### Testergebnisse
- GitHub Actions Run: https://github.com/davidgirten74-spec/demokratie-effizient-machen/actions/runs/47047785976
- Job pytest: completed / success; alle Job-Schritte einschließlich Dependency-Installation und Backend-Testschritt erfolgreich.
- Ergebnis laut CI-Protokoll: 45 passed, 1 warning, 0 failed, 5,63 s.
- Dieser Testnachweis gilt für Code-/Test-Commit 60f7deb81251efde4b08d4464e8bb11dd92dae16. Der zusätzliche Dokumentationscommit wurde nicht als neuer Anwendungstestlauf ausgegeben.
- Für den verkürzten SHA 81e1cab wurde kein eigener Push-Workflow-Run zurückgegeben. Daher wird kein zusätzlicher CI-Pass für diesen späteren Dokumentationsstand behauptet.

### Commit und Deployment
- Protokolländerung wird auf fix/ballot-source-isolation-20261203 committed; keine Änderung an main.
- Render-Service demokratie-effizient-machen: Branch main, Auto-Deploy yes, Frankfurt, nicht suspendiert.
- Neuester Render-Deploy im abgefragten Verlauf: dep-dc88m3mq1p3s73cvu8cg, Status live, Build beendet; deployed Commit 160877877dc7f0403d2de03faa69c2dc0862c8e6.
- Kein Deploy für PR #2 oder den aktuellen Fix-Branch. Es wurde kein manueller Deploy ausgelöst.
- Da PR #2 noch nicht integriert ist, bleibt der Live-Service auf dem alten Main-Stand.

### Nächster konkreter Schritt
1. PR #2 und seinen aktuellen Head-Status in GitHub prüfen; nur bei erfolgreichem erforderlichem CI-Status integrieren.
2. Nach Merge den Render-Auto-Deploy abwarten und Deploy-ID sowie deployed Commit-SHA erneut abrufen.
3. Erst danach Live-Smoke-Test für /health, /docs, Manual-only, Synthetic-only und Mixed (HTTP 409, kein Audit) ausführen.
4. Vor jeder echten Bürgerbeteiligung bleiben Identitäts-/Teilnahmeprüfung, Datenschutz, Persistenz und unabhängige Sicherheitsprüfung separate Blocker.

## 2026-12-03 09:06 CET – Review: Stimmenquellen-Trennung in main integriert

### Ausgangsprüfung
- GitHub `main` vor Integration: `f77afcdb181371232cfa988a57abf94dd389a45f`.
- Offener PR #2: „Enforce ballot source separation on current main“; Branch `fix/ballot-source-isolation-20261203`, 9 Commits vor `main`, kein Rückstand gegenüber `main`.
- Remote-Dateiprüfung bestätigte: `main` hatte noch keine Sperre in `POST /{process_id}/result`; der PR-Branch prüft gemischte Quellen vor dem Engine-Aufruf und schreibt Quellklassifikation sowie getrennte Zähler in Audit-Snapshot und Ergebnis.
- PR-Testdatei enthält getrennte Synthetic-only-, Manual-only- und Mixed-Source-Fälle. Mixed erwartet HTTP 409 und Audit-404; beide Einzelquellenfälle erwarten erfolgreiche MES+ADD1U-Berechnung und Audit.
- GitHub Actions: Workflow `Backend tests`, Run 47047785976, Conclusion `success`; dokumentierter Lauf: 45 bestanden, 0 fehlgeschlagen, 1 Warnung, 5,63 s. Der Lauf ist dem Code-/Test-Commit `60f7deb81251efde4b08d4464e8bb11dd92dae16` zugeordnet. Für den späteren Squash-Merge-Commit wurde kein separater CI-Status gemeldet.
- Render-Service `demokratie-effizient-machen`: Branch `main`, Auto-Deploy bei Commit aktiviert. Vor Integration letzter Live-Deploy `dep-dc88m3mq1p3s73cvu8cg`, Commit `160877877dc7f0403d2de03faa69c2dc0862c8e6`.

### Rollenreview
- **Software Engineer (Architektur/API/Sicherheit):** Die Quellenprüfung liegt vor `run_mes_add1u`; das ist die richtige Grenze. Die SIM-Präfixklassifikation ist ein Demo-Mechanismus, keine Identitäts- oder Wahlberechtigungsprüfung. Nach Merge bleibt die Live-Version bis zum erfolgreichen Render-Deploy separat zu verifizieren.
- **Implementierungsentwickler (Code/Algorithmus/Tests/Performance):** Der alte widersprüchliche Mixed-Test wurde in den PR-Änderungen bereinigt; Synthetic-only, Manual-only und Mixed sind getrennt abgedeckt. CI ist für den getesteten Code-Commit grün. MES+ADD1U-Code, Version und Parameter bleiben unangetastet.
- **Produktentwickler (Bürgerprozess/UX/Anforderungen):** Ein Prozess darf nur eine Stimmenquelle enthalten. Manuelle Stimmen bleiben manuelle Teststimmen; SIM-Stimmen bleiben synthetische Simulationen. Beide sind Demo-Daten und dürfen nicht als echte Bürgerbeteiligung erscheinen.

### Gemeinsame Entscheidung
PR #2 nach erfolgreicher CI integrieren. Danach Render-Auto-Deploy anhand des tatsächlichen Deploy-Commits kontrollieren. Keine weitere Algorithmus- oder UX-Änderung in diesem Schritt.

### Umsetzung – genau ein Entwicklungsschritt
- PR #2 wurde nach erfolgreichem CI-Lauf per Squash-Merge in `main` integriert.
- Merge-Commit: `22dc3c624fe9d429367ba28553e1e29de1333d9e`.
- Enthaltene Änderung: Schutz gegen gemischte Quellen vor MES+ADD1U, Quellenmetadaten im Audit/Ergebnis, Regressionstests für Synthetic-only, Manual-only und Mixed, README-Hinweis sowie Backend-Testworkflow.
- MES+ADD1U wurde nicht ersetzt, angenähert oder verändert.
- Dieses Protokoll dokumentiert den Merge; keine weiteren Anwendungscodeänderungen in diesem Durchlauf.

### Testergebnisse
- GitHub Actions Run 47047785976: **45 bestanden, 0 fehlgeschlagen, 1 Warnung**, Laufzeit 5,63 s.
- Testlauf erfolgte vor dem Squash-Merge auf dem zugehörigen PR-Code-Commit. Kein zusätzlicher lokaler pytest-Lauf in dieser Ausführung.
- Combined status für den Merge-Commit lieferte keine Statuschecks zurück; der erfolgreiche PR-Lauf bleibt der belegte Testnachweis.

### Commit und Deployment
- Anwendungscode/Teständerung wurde durch Merge-Commit `22dc3c624fe9d429367ba28553e1e29de1333d9e` in `main` integriert.
- Render-Auto-Deploy ist aktiviert. Unmittelbar nach Merge war in der Deploy-Liste noch kein neuer Deploy sichtbar; deshalb wird kein neues Live-Deployment behauptet.
- Letzter bestätigter Live-Deploy zum Prüfzeitpunkt: `dep-dc88m3mq1p3s73cvu8cg`, Commit `160877877dc7f0403d2de03faa69c2dc0862c8e6`, Status `live`.
- Kein manueller Deploy ausgelöst.

### Nächster konkreter Schritt
1. Render-Deploy-Liste erneut prüfen, bis ein Deploy für Merge-Commit `22dc3c624fe9d429367ba28553e1e29de1333d9e` abgeschlossen ist oder ein Fehler gemeldet wird.
2. Nach erfolgreichem Build den Live-Service mit getrennten isolierten Demo-Prozessen prüfen: Manual-only → Erfolg/Audit; Synthetic-only → Erfolg/Audit; Mixed → HTTP 409 und kein Audit.
3. Root/Health/OpenAPI sowie Audit-Hash-Validität kontrollieren. Keine echten personenbezogenen oder Wahl-Daten verwenden.

## 2026-12-03 10:08 CET – Review: Main-Integration, CI und Render-Release-Gate

### Ausgangsprüfung
- Repository: `davidgirten74-spec/demokratie-effizient-machen`, Default-Branch `main`; Schreibberechtigung vorhanden.
- Neuester dokumentationsbezogener Main-Commit vor diesem Meeting: `cb036fe096b8bd63a1cc263bc3f9c4e32a25d9db`.
- Code-Merge: `22dc3c624fe9d429367ba28553e1e29de1333d9e` (PR #2, Squash-Merge).
- PR #2 ist geschlossen und gemergt; Base `main`, Head `a4fc5baa1d0833976cde6d639d7945cdff53a912`.
- Aktuelle `backend/app/routers/processes.py` enthält den Mixed-Source-Guard vor `run_mes_add1u`; gemischte manuelle Teststimmen und synthetische `SIM-`-Stimmen führen zu HTTP 409.
- Aktuelle `backend/tests/test_api.py` enthält Tests für Synthetic-only, Manual-only und Mixed (HTTP 409 plus kein Audit). README kennzeichnet den Schutz als Demo-Schutz.
- GitHub Actions für Merge-Commit `22dc3c6`: Run `47063624953`, completed/success.
- GitHub Actions für aktuellen Main-Dokumentations-HEAD `cb036fe`: Run `47063660208`, completed/success. Job `pytest` sowie Checkout, Python-Setup, Dependency-Installation und Backend-Testschritt jeweils success.
- Render-Service `srv-dc887l15efls73dgqt40`: Branch `main`, Auto-Deploy `yes`, Trigger `commit`, URL https://demokratie-effizient-machen.onrender.com.
- Neuester von Render gelisteter Deploy bleibt `dep-dc88m3mq1p3s73cvu8cg`, Status `live`, deployed Commit `160877877dc7f0403d2de03faa69c2dc0862c8e6`; kein Deploy für `22dc3c6` oder `cb036fe` sichtbar.
- HTTP-Abruf von `/health` und `/docs` war über den verfügbaren Web-Abruf nicht möglich. Kein erfolgreicher Live-Smoke-Test behauptet.

### Rollenreview
- **Software Engineer (Architektur/API/Sicherheit):** Die Stimmenquellenprüfung liegt vor dem MES+ADD1U-Aufruf und der Mixed-Fall wird vor Anlage eines Audit-Ergebnisses abgewiesen. Die Render-Service-Konfiguration zeigt Auto-Deploy auf `main`, aber der tatsächliche Deploy-Verlauf hängt hinter dem GitHub-HEAD. Das `SIM-`-Präfix ist lediglich eine Demo-Klassifikation; es gibt keine Identitäts- oder Wahlberechtigungsprüfung.
- **Implementierungsentwickler (Code/Algorithmus/Tests/Performance):** PR #2 ist gemergt. Die Regressionstests decken Synthetic-only, Manual-only und Mixed ab. Zwei unabhängige Push-Workflows auf Merge-Commit und aktuellem Dokumentations-HEAD sind erfolgreich; die konkreten Job-Schritte des neueren Laufs sind sämtlich abgeschlossen und erfolgreich. MES+ADD1U-Engine, Version und Parameter wurden nicht geändert. Die aktuelle Blockade ist nicht der Testcode, sondern der fehlende Live-Deploy-Nachweis.
- **Produktentwickler (Bürgerprozess/UX/Anforderungen):** Manuelle Stimmen bleiben manuelle Teststimmen; SIM-markierte Stimmen bleiben synthetische Simulationsdaten. Jeder Prozess darf nur eine dieser Quellen enthalten. UI und Kommunikation müssen beide Varianten als Demo kennzeichnen; keine Aussage über echte Bürgerbeteiligung oder Wahlberechtigung.

### Gemeinsame Entscheidung
Als nächstes muss die bereits getestete Main-Version tatsächlich auf Render ausgerollt und anschließend live abgenommen werden. Kein weiterer Algorithmus- oder Stimmenquellen-Code wird parallel verändert. Der Deploy wird nicht blind erneut ausgelöst, weil Render Auto-Deploy auf Commit aktiviert ist und der GitHub-Push bereits erfolgt ist; zunächst ist die ausbleibende Auto-Deploy-Auslösung zu klären.

### Genau ein abgeschlossener Schritt in diesem Meeting
- Dieses Review samt verifizierten Branch-, PR-, Test- und Deploy-Befunden wurde in diesem Protokoll ergänzt.
- Keine Anwendungscodeänderung: die vorhandenen Quellenisolations-Tests sind bereits im Main-Branch und die CI ist erfolgreich.
- Keine neue Teständerung: die erforderlichen drei Quellenfälle sind bereits abgedeckt.
- Kein manueller Deploy, weil Auto-Deploy für Commits aktiviert ist und ein manuelles Auslösen den konfigurierten Release-Pfad umgehen würde.

### Testergebnisse
- Run `47063624953` auf Merge-Commit `22dc3c624fe9d429367ba28553e1e29de1333d9e`: completed / success.
- Run `47063660208` auf Main-HEAD `cb036fe096b8bd63a1cc263bc3f9c4e32a25d9db`: completed / success.
- Im neueren Run sind alle 11 Job-Schritte einschließlich `Run backend test suite` mit Conclusion `success` abgeschlossen.
- Die konkrete Pytest-Fallzahl wurde aus den verfügbaren Job-Metadaten nicht abgeleitet und wird daher hier nicht behauptet.
- Live-HTTP-Smoke-Test für `/health` und `/docs`: nicht möglich über den verfügbaren Web-Abruf; Live-API-Verhalten nicht bestätigt.

### Commit und Deployment
- Protokolländerung wird auf `main` committed.
- Render-Deploy weiterhin `dep-dc88m3mq1p3s73cvu8cg`, Status `live`, Commit `160877877dc7f0403d2de03faa69c2dc0862c8e6`.
- GitHub Main-HEAD vor Protokollupdate: `cb036fe096b8bd63a1cc263bc3f9c4e32a25d9db`.
- Kein Deploy für den aktuellen Main-HEAD sichtbar; kein manueller Deploy ausgelöst.

### Nächster konkreter Schritt
1. Render Auto-Deploy-/Webhook-Verknüpfung für den GitHub-Branch `main` prüfen und den fehlenden Commit-Deploy klären.
2. Nach erfolgreichem Build tatsächliche Deploy-ID und deployed Commit-SHA verifizieren.
3. Live-Smoke-Test für Root, Health und OpenAPI sowie getrennte Manual-only-, Synthetic-only- und Mixed-Prozesse durchführen; Mixed muss HTTP 409 liefern und darf keinen Audit-Datensatz erzeugen.
4. Vor jeder echten Bürgerbeteiligung bleiben Identitäts-/Teilnahmeprüfung, Datenschutz, Persistenz und unabhängige Sicherheitsprüfung separate Blocker.


### Deployment-Nachtrag (03.12.2026, 10:10 CET)
- Nach erfolgreicher GitHub-Actions-Prüfung wurde der zuvor fehlende Render-Deploy für Main manuell angestoßen, da Auto-Deploy trotz Merge und Commit-Push keinen neuen Deploy erzeugt hatte.
- Render-Deploy `dep-dc8j39ifngtc73979s4g` für Commit `c7799cb2da5bc0ffcf6b7f54fb180336c5370684`: Status **live**, Start 09:08:54 UTC, Abschluss 09:09:47 UTC am 03.12.2026.
- Der Deploy enthält den gemergten Anwendungscode aus `22dc3c6` sowie das Review-Protokoll. Render bestätigt den neuen Commit als live.
- Live-Smoke-Test konnte nicht abgeschlossen werden: Der verfügbare HTTP/Web-Abruf erreicht die Render-URL nicht (Root, `/health`, `/docs` nicht abrufbar). Daher werden keine Aussagen über erfolgreich getestete Live-API-Routen oder End-to-End-Prozesse getroffen.
- Nächster Schritt: Runtime-Logs bzw. ein geeigneter direkter HTTP-Testzugang verwenden und Root/Health/OpenAPI sowie Manual-only, Synthetic-only und Mixed (HTTP 409 ohne Audit) auf dem Live-Service prüfen.


## 2026-12-03 10:22 CET – Review: Simulationsergebnis sichtbar machen

### Ausgangsprüfung
- Repository: davidgirten74-spec/demokratie-effizient-machen, Default-Branch main; Schreibberechtigung vorhanden.
- README beschreibt den Ablauf und Ergebnis-/Audit-Endpunkte.
- POST /processes/{id}/result speichert das vollständige MES+ADD1U-Ergebnis unveränderlich in AuditRun.result_json.
- Kritischer UI/API-Befund: Das Dashboard erwartet in GET /processes/{id}/results ein Feld allocation, die Route lieferte jedoch dauerhaft allocation_status: not_run und kein Ergebnisobjekt. Dadurch blieb die Ergebnisanzeige nach erfolgreicher Berechnung leer, obwohl das Audit-Ergebnis gespeichert war.
- Render-Service Branch main, Auto-Deploy bei Commits aktiv. Letzter bestätigter Deploy: dep-dc8j39ifngtc73979s4g, Status live, Commit c7799cb2da5bc0ffcf6b7f54fb180336c5370684.
- Backend-Tests decken MES+ADD1U-Berechnung, Manual-only, Synthetic-only, Mixed-Source-409 und Audit-Hashes ab. Der Ergebnis-Endpunkt nach Berechnung war nicht getestet.

### Rollenreview
- Software Engineer: Ergebnis ist bereits korrekt im AuditRun persistiert. Der Ergebnis-Read-Endpunkt muss denselben gespeicherten Datensatz ausliefern, statt eine zweite Berechnung oder abweichende Kennzahlen abzuleiten.
- Implementierungsentwickler: GET /results ergänzt das gespeicherte JSON-Ergebnis und Audit-Metadaten. Ein Regressionstest gleicht Auswahlzeilen, Gesamtkosten, Restbudget, Reichweite und Result-Hash mit POST /result ab.
- Produktentwickler: Nach Berechnung müssen alle Projekte sichtbar sein, einschließlich nicht ausgewählter Vorhaben, Auswahlreihenfolge und Auswahlpfad. Budgetverbrauch, Restbudget, Reichweite und Audit-Link gehören in die Ergebnisansicht.

### Gemeinsame Entscheidung
Genau ein Entwicklungsschritt: den bereits persistierten MES+ADD1U-Output über GET /results verfügbar machen und im bestehenden Dashboard vollständig darstellen. Mehrfach-Projekterstellung wird als nächster separater Schritt vorgemerkt. Manuelle Teststimmen und synthetische Simulationsstimmen bleiben strikt getrennt; die Anwendung bleibt eine Demo ohne Identitäts-/Wahlberechtigungsprüfung.

### Änderungen
- backend/app/routers/processes.py: GET /results liest den vorhandenen AuditRun und liefert allocation, allocation_status und Hash-/Audit-Metadaten zurück. Keine Neuberechnung.
- backend/app/static/index.html: Ergebnisbereich zeigt alle Projekte, Auswahlstatus, Reihenfolge, MES-/ADD1U-Pfad, Budgetverbrauch, Restbudget, Stimmenreichweite und Audit-Hash.
- backend/tests/test_api.py: Regressionstest ergänzt, der Dashboard-Ausgabe gegen den gespeicherten POST /result-Output abgleicht.
- README.md: Ergebnisdatenvertrag und Anzeige dokumentiert.
- MES+ADD1U-Engine, Version, Parameter und Stimmensatz wurden nicht geändert.

### Testergebnisse
- Teständerung committed; GitHub Actions wird nach Push ausgeführt.
- Kein lokaler pytest-Lauf in dieser Ausführung.
- Kein Testergebnis wird vor Abschluss der CI behauptet.

### Commit und Deployment
- Änderungen auf Feature-Branch feature/simulation-results-dashboard-20261203.
- Render wird nicht manuell deployed; Auto-Deploy ist auf main konfiguriert. Erst nach Merge und erfolgreicher CI ist ein Live-Deploy zulässig.
- Letzter bestätigter Render-Deploy zum Reviewstart: dep-dc8j39ifngtc73979s4g, Status live, Commit c7799cb2da5bc0ffcf6b7f54fb180336c5370684.

### Nächster konkreter Schritt
1. GitHub Actions für diesen Branch vollständig erfolgreich abschließen.
2. PR öffnen und mergen.
3. Render-Auto-Deploy anhand Deploy-ID und Commit-SHA verifizieren.
4. Live-Ergebnisanzeige mit isoliertem Synthetic-only-Demoprozess testen.
5. Separater Folgeauftrag: Mehrfach-Projekterstellung mit validierter Batch-Eingabe und realistischen kleinen, mittleren und großen Projektvorschlägen.


## 2026-12-03 – Entwicklungsschritt: atomarer Mehrfach-Projektimport

### Rollenreview
- **Software Engineer:** Ein eigener Bulk-Endpunkt ist gegenüber mehreren Einzelrequests vorzuziehen: gemeinsame Validierung, feste Obergrenze von 100, Statusprüfung auf draft, Duplikatprüfung und eine Datenbanktransaktion. Fehler dürfen keine Teilmenge speichern.
- **Implementierungsentwickler:** Wiederverwendung des bestehenden ProjectCreate-Schemas stellt sicher, dass auch Bulk-Einträge positive ganzzahlige Kosten und dieselben Titel-/Beschreibungslimits einhalten. Positionswerte folgen der Eingabereihenfolge.
- **Produktentwickler:** Ein Tab-getrennter Editor erlaubt Copy/Paste aus Tabellenkalkulationen. Ein editierbares Beispielpaket deckt Bildung, Mobilität, Soziales und Umwelt ab; Modellkosten werden klar als unverbindliche Annahmen gekennzeichnet.

### Änderungen
- `backend/app/schemas/process.py`: ProjectBulkCreate mit 1–100 Projekten.
- `backend/app/routers/processes.py`: `POST /{process_id}/projects/bulk`, nur im Entwurfsstatus; case-insensitive Duplikatprüfung und atomarer Commit/Rollback.
- `backend/app/static/index.html`: Tab-getrennter Mehrfachimport, Vorschau, Summe und editierbares Beispielpaket mit zwölf Projekten.
- `backend/tests/test_api.py`: Tests für Reihenfolge, erfolgreiche Einfügung, Duplikate ohne Teilimport, ungültige Beträge, Statussperre und 100er-Grenze.
- MES+ADD1U-Engine und Algorithmusparameter unverändert.

### Validierung
- CI soll nach Commit laufen; kein Testergebnis wird vor Abschluss behauptet.


### CI-Korrektur
- Der erste CI-Lauf für den Bulk-Import ergab 48 bestandene und 1 fehlgeschlagenen Test.
- Ursache war ausschließlich die Testannahme zum JSON-Format von SQLAlchemy Numeric: Die API serialisiert Kosten konsistent mit zwei Dezimalstellen (z. B. `85000.00`), während der Test Ganzzahlstrings erwartete.
- Erwartungswert korrigiert; Produktivcode nicht geändert. Neuer CI-Lauf wird geprüft.


## 2026-12-03 11:04 CET – Rollenreview: konsistenter Duplikatschutz bei Einzelanlage

### Ausgangsprüfung
- GitHub Main-HEAD: `632d64bd15ff6eee56480d8779a20447691b8777`.
- Letzter Render-Deploy: `dep-dc8jq1afngtc7399238g`, Status `live`, Commit `632d64b` (03.12.2026, 09:58 CET).
- GitHub Actions für Main-HEAD: Run `47079391376`, abgeschlossen mit `success`; vorherige Suite meldete 51 bestanden, 1 Warnung.
- API-Tests decken bereits MES+ADD1U-Audit, Manual-only, Synthetic-only, Mixed-source-409, Bulk-Import und Projektmetadaten ab.
- Befund: Der Bulk-Endpunkt verhindert bereits case-insensitive doppelte Projekttitel. Der Einzelprojekt-Endpunkt ließ dagegen doppelte Titel zu. Damit hing Datenqualität davon ab, welchen UI-Weg Bürger-/Projektverantwortliche verwendeten.

### Rollenbeiträge
- **Software Engineer (Architektur/API/Sicherheit):** Unterschiedliches Duplikatverhalten der beiden Schreibwege ist ein API-Konsistenzfehler. Ein Konflikt muss vor dem Insert geprüft werden; der Prozessstatus bleibt weiterhin draft-only. Kein Eingriff in Stimm- oder Identitätslogik.
- **Implementierungsentwickler (Code/Algorithmus/Tests/Performance):** Die vorhandene Bulk-Regel lässt sich mit einer gezielten Abfrage plus casefold-Vergleich für den Einzelweg spiegeln. Ein Regressionstest muss Groß-/Kleinschreibung und äußere Leerzeichen abdecken und sicherstellen, dass kein zweiter Datensatz entsteht. MES+ADD1U bleibt unverändert.
- **Produktentwickler (Bürgerprozess/UX/Anforderungen):** Gleiche Titel sollen unabhängig davon, ob einzeln oder gesammelt angelegt, nicht doppelt in der Projektliste erscheinen. Die API liefert eine verständliche 422-Validierungsantwort; die UI kann sie direkt anzeigen.

### Gemeinsame Entscheidung
Genau ein Entwicklungsschritt: Duplikatschutz für die Einzelprojektanlage an die bereits vorhandene Bulk-Import-Regel angleichen. Kein Ausbau von Abhängigkeiten/Ausschlüssen in diesem Schritt. MES+ADD1U bleibt die festgelegte Verteilungsgrundlage; manuelle Teststimmen und synthetische SIM-Stimmen bleiben getrennt. Das Produkt bleibt ausdrücklich eine Demo ohne Identitäts- oder Wahlberechtigungsprüfung.

### Änderungen
- `backend/app/routers/processes.py`: Einzelanlage prüft vorhandene Titel im selben Prozess case-insensitive und ignoriert äußere Leerzeichen; Duplikate werden mit HTTP 422 abgewiesen.
- `backend/tests/test_api.py`: Regressionstest für unterschiedliche Groß-/Kleinschreibung, äußere Leerzeichen und unveränderte Projektanzahl ergänzt.
- `README.md`: Duplikatregel für Einzelanlage und Bulk-Import dokumentiert.
- `MEETING_LOG.md`: Dieses Review und die Ergebnisse dokumentiert.

### Testergebnisse
- Vorhandene Main-CI: Run `47079391376` erfolgreich (51 Tests bestanden, 1 Warnung).
- Neuer Regressionstest: zur Ausführung durch GitHub Actions nach PR-Merge vorgesehen; Ergebnis wird erst nach Abschluss behauptet.
- Keine Änderung an Engine, Algorithmusparametern, Audit-Snapshot, Stimmenquellen oder Simulationserzeugung.

### Commit und Deployment
- Feature-Branch: `fix/single-project-duplicate-guard-20261203`.
- Änderungen werden als PR zur Main-Branch-Prüfung eingereicht.
- Render-Deploy bei Meetingstart: `dep-dc8jq1afngtc7399238g`, `live`, Commit `632d64b`.
- Neuer Deploy nur nach erfolgreicher CI und Merge; Auto-Deploy-Verhalten wird anhand der echten Deploy-ID kontrolliert.

### Nächste konkrete Aufgabe
Projektbearbeitung über die UI (Ändern/Löschen im Entwurfsstatus) inklusive konsistenter Abhängigkeits-/Ausschlussmodellierung und klarer Trennung zwischen Metadaten und tatsächlich algorithmisch erzwungenen Nebenbedingungen.


## 2026-12-03 11:21 CET – Review: Projektgenerator und Massensimulation ohne 5.000er-Cap

### Ausgangsprüfung
- Repository: `davidgirten74-spec/demokratie-effizient-machen`, Default-Branch `main`; Schreibberechtigung vorhanden.
- Vorheriger offener PR #5 (Einzelprojekt-Duplikatschutz) hatte erfolgreichen GitHub-Actions-Check `pytest` (Run 47082584579, Conclusion success) und wurde vor Beginn dieser Änderung per Squash-Merge integriert: `94fe3a1b84454f8a50dd7b2150407818a361013e`.
- Aktueller API-Befund: `POST /projects/bulk` akzeptiert 1–100 Projekte; UI bietet nur ein statisches 12er-Beispielpaket bzw. manuelle Tab-Eingabe. Kein Generator für variantenreiche, plausible Vorschläge.
- Kritischer Simulationsbefund: Backend-Query und UI setzten `count <= 5000`; Backend hielt sämtliche ORM-Ballots samt Approval-Objekten bis zum Commit im Speicher.
- Algorithmusbefund: MES+ADD1U-Adapter verwendet nativ C++ ohne entsprechende 5.000-Grenze; der NumPy-Fallback hat weiterhin eine separate Grenze von 2.500 Stimmen und verlangt darüber einen C++-Compiler. Diese Engine-Grenze wird nicht als Simulationseingabegrenze missverstanden und nicht verändert.
- Render-Service `srv-dc887l15efls73dgqt40`: Branch `main`, Auto-Deploy `yes`, Region Frankfurt. Letzter vor Umsetzung gelisteter Live-Deploy: `dep-dc8jq1afngtc7399238g`, Commit `632d64b`. Nach dem Merge von PR #5 war zum Zeitpunkt der Umsetzung noch kein Deploy für `94fe3a1` bestätigt.

### Rollenbeiträge
- **Software Engineer (Architektur/API/Sicherheit):** Projektvorschläge sollen zunächst als nicht persistierte Vorschau zurückgegeben werden. Erst der bestehende atomare Bulk-Endpunkt schreibt nach Nutzerprüfung. Generator bleibt draft-only und respektiert vorhandene Titel. Massensimulation ohne 5.000er-Validierungslimit, aber mit begrenzten ORM-Batches innerhalb genau einer Transaktion; keine Teilpersistenz bei Fehlern.
- **Implementierungsentwickler (Code/Algorithmus/Tests/Performance):** Zufallsgenerator mit Seed, Themen-/Quartierskombinationen und ganzzahligen Modellkosten liefert bis zu 100 eindeutige Vorschläge. Simulation flush't 1.000 Ballots pro Batch und gibt Seed sowie Batchgröße zurück. Regressionstests decken reproduzierbare Vorschau, Duplikatvermeidung, draft-Sperre und 5.001 simulierte Stimmen ab. MES+ADD1U-Engine, C++-Port und Parameter bleiben unangetastet.
- **Produktentwickler (Bürgerprozess/UX/Anforderungen):** Eine Anzahl wählen, Paket generieren, Vorschläge im vorhandenen Editor prüfen und anschließend gesammelt importieren. Generierte Inhalte und Kosten sind sichtbar als synthetische Modellannahmen markiert. Simulationsoberfläche erlaubt größere Stimmenzahlen und optionalen Seed; manuelle Teststimmen bleiben davon getrennt.

### Gemeinsame Entscheidung
Ein zusammenhängender Entwicklungsschritt: die vorhandene Projektmassenanlage um einen reproduzierbaren Vorschau-Generator ergänzen und die Massensimulation vom willkürlichen 5.000er-Limit befreien, dabei ORM-Speicher durch 1.000er-Batches begrenzen und Transaktionsatomarität erhalten. Keine Änderung an MES+ADD1U, an der Stimmenquellentrennung oder am Demo-Status.

### Änderungen
- Neu: `backend/app/services/project_generator.py` mit 30 kommunalen Projektvorlagen, Quartiersvarianten, zufälligen ganzzahligen Modellkosten, Seed und Ausschluss bereits vorhandener Titel.
- `backend/app/routers/processes.py`: neuer draft-only Endpunkt `POST /{process_id}/projects/generate`; Vorschläge werden nicht automatisch persistiert. Simulation hat kein festes maximales `count`, optionalen Seed und speichert in 1.000er-Batches in einer gemeinsamen Transaktion.
- `backend/app/static/index.html`: UI-Generator (1–100 Projekte), Vorschau im editierbaren Bulk-Editor, Import erst nach Prüfung; Stimmenlimit aus Eingabefeld und Client-Validierung entfernt, optionaler Simulations-Seed ergänzt.
- `backend/tests/test_api.py`: Tests für Generator-Reproduzierbarkeit/Vielfalt/Preview-only/Import, vorhandene Titel und draft-Sperre sowie 5.001 Stimmen in mehreren Batches.
- `README.md`: API-Verträge, Generatorvorschau, Batch-Verhalten und verbleibende NumPy-Fallback-Grenze dokumentiert.
- MES+ADD1U bleibt die festgelegte Verteilungsgrundlage. Manuelle Teststimmen und synthetische `SIM-`-Stimmen bleiben strikt getrennt. Demo ohne Identitäts- oder Wahlberechtigungsprüfung.

### Testergebnisse
- Änderungen werden als einzelner Git-Commit auf dem Feature-Branch veröffentlicht; GitHub Actions führt die vollständige Backend-Testsuite aus.
- Kein lokaler Testlauf möglich: GitHub-Repository konnte aus der verfügbaren Containerumgebung nicht geklont werden (DNS-Auflösung für github.com fehlgeschlagen). Daher wird kein lokaler Pytest-Pass behauptet.
- CI-Ergebnis und Render-Build/Deploy werden nach Push anhand der tatsächlichen Statusdaten geprüft.

### Commit und Deployment
- Branch: `feature/project-generator-unlimited-simulation-20261203`.
- Basis: `94fe3a1b84454f8a50dd7b2150407818a361013e`.
- Render wird nicht manuell ausgelöst. Deploy nur nach erfolgreicher CI und Integration; tatsächlicher Commit/Status werden anschließend geprüft.

### Nächste konkrete Aufgabe
CI vollständig abwarten. Bei Erfolg PR integrieren, Render-Deploy für den neuen Main-Commit prüfen und Live-Smoke-Test ausführen. Für MES+ADD1U-Auswertungen über 2.500 Stimmen sicherstellen, dass der native C++-Compiler verfügbar ist; der NumPy-Fallback bleibt begrenzt.


### Nachtrag zur Seed-Reproduzierbarkeit (03.12.2026, 11:27 CET)
- Simulationskennungen werden bei gesetztem Seed nun aus Seed und laufender SIM-Stimmenanzahl deterministisch abgeleitet (weiterhin mit reserviertem `SIM-`-Präfix); UUIDs bleiben interne Datenbank-IDs.
- Dadurch sind bei identischem Ausgangszustand, Projektbestand und Seed auch die sortierte Stimmenreihenfolge und die Zustimmungsverteilung reproduzierbar. Wiederholte Simulationen im selben Prozess erhalten fortlaufende, kollisionsfreie SIM-Kennungen.
- Regressionstest vergleicht die Zustimmungsverteilung und Kantenanzahl zweier identischer Seed-Läufe.
- Der vorherige CI-Lauf für den ersten Feature-Commit war erfolgreich: 55 passed, 1 warning, 6.38 s. Der Nachtrag erhält einen eigenen CI-Lauf; kein weiterer Teststatus wird vor Abschluss behauptet.


### Abschlussnachtrag – 03.12.2026, 11:28 CET
- PR #6 wurde nach erfolgreichem PR-CI-Lauf in `main` integriert. Merge-Commit: `a4e0366b2889669dec50fdba46aa19239f3d9d7a`.
- Feature-Head-CI für `39b4a52cb0dd093189dd1e322bebf541cab6a374`: **56 passed, 1 warning, 9.25 s**, conclusion success.
- Main-CI für Merge-Commit `a4e0366b2889669dec50fdba46aa19239f3d9d7a`: **56 passed, 1 warning, 7.64 s**, conclusion success.
- Render-Service `srv-dc887l15efls73dgqt40` ist weiterhin auf `main` mit `autoDeploy=yes` konfiguriert. In der Deploy-Liste erschien nach Merge und erfolgreicher Main-CI jedoch kein Deploy für `a4e0366`.
- Letzter bestätigter Live-Deploy bleibt `dep-dc8jq1afngtc7399238g`, Status `live`, deployed Commit `632d64b`. Die neue Generator-/Massensimulationsversion ist deshalb **noch nicht als live bestätigt**.
- Kein manueller Deploy wurde ausgelöst, da der Service weiterhin Auto-Deploy aktiviert meldet und ein neuer Deploy nach dem Push nicht in der Render-Liste auftauchte. Nächster konkreter Schritt: Render-GitHub-Verknüpfung/Webhook und Ereignisprotokoll prüfen; erst nach bestätigtem Deploy-Commit Live-Smoke-Test für Projektgenerator und >5.000 Simulationen durchführen.
- Algorithmus MES+ADD1U unverändert; Quellenisolierung und Demo-Grenzen unverändert.


## 2026-12-03 – Review-Meeting (12:11 CET)

### Geprüfter Ausgangsstand
- GitHub-Default-Branch: `main`; README und Backend-Testdatei sind vorhanden. `backend/tests/test_api.py` enthält unter anderem End-to-End-Abdeckung für manuelle Teststimmen, synthetische `SIM-`-Stimmen, das Verbot gemischter Quellen, reproduzierbare Simulationen, Bulk-Projektimporte und MES+ADD1U-Auditresultate.
- Der aktuelle Simulationsendpunkt in `backend/app/routers/processes.py` hat auf `main` weiterhin `count: Query(default=1000, ge=1)` ohne obere Request-Grenze. Er schreibt ORM-Batches zu 1.000 Ballots in einer gemeinsamen Transaktion. Der README-Text behauptet ebenfalls weiterhin, es gebe kein festes 5.000-Stimmen-Limit.
- MES+ADD1U ist als versionierte Engine integriert; die Berechnung ist vom Simulationsendpunkt getrennt. Der NumPy-Fallback ist laut README auf 2.500 Stimmen begrenzt; größere Auswertungen benötigen den nativen C++-Pfad.
- Stimmenquellen sind bereits klar getrennt: manuelle Teststimmen dürfen nicht mit synthetischen `SIM-`-Stimmen in einer Allokation gemischt werden. Das System bleibt ausdrücklich eine Demo ohne Identitäts- oder Wahlberechtigungsprüfung.
- Render-Service `srv-dc887l15efls73dgqt40`: Free-Plan, eine Instanz, Branch `main`, Auto-Deploy aktiviert. Letzter gelisteter Deploy `dep-dc8kla6c6qcc73fap78g`, Status `live`, Commit `a93db5f4835ab070e39a1c732388addfb7e38c0b`. Render-Logs zeigen erfolgreichen App-Start und `GET /` mit HTTP 200. Ein erfolgreicher direkter `/health`-Aufruf wurde in diesem Review nicht nachgewiesen; die aktuelle Service-Konfiguration meldet keinen gesetzten Health-Check-Pfad.
- Für den aktuellen Default-Branch-HEAD wurde kein zugehöriger GitHub-Actions-Lauf gefunden. Die zuvor dokumentierten 56 erfolgreichen Tests beziehen sich auf den früheren PR-#6-Merge, nicht auf einen neu gestarteten Testlauf dieses Reviews. Die bekannte Pfadabfrage `.github/workflows/tests.yml` liefert 404; ein ausführbarer CI-/Testworkflow konnte mit den verfügbaren Repository-Funktionen nicht verifiziert werden.
- Ein früherer, noch nicht integrierter PR #7 betrifft SQLite-/Free-Tier-Änderungen und ein 10.000-Stimmen-Request-Limit. Diese Änderungen sind nicht Bestandteil des geprüften `main`-Heads und werden hier nicht als live oder getestet gewertet.

### Rollenbeiträge
- **Software Engineer (Architektur/API/Sicherheit):** Die Architektur trennt API, persistente Modelle, MES+ADD1U-Engine und Audit bereits sinnvoll. Das größte Betriebsrisiko bleibt SQLite auf einem ephemeren Free-Web-Service: Neustarts können Daten verlieren. Zusätzlich fehlt im aktuellen Render-Service ein explizit konfigurierter Health-Check-Pfad. Keine echten Bürger- oder Wahldaten verwenden; die Pseudonymkennung ist keine Identitätsprüfung.
- **Implementierungsentwickler (Code/Algorithmus/Tests/Performance):** Die vorhandenen API-Tests decken wesentliche Prozess- und Quelltrennungsfälle ab; der aktuelle Main-Stand enthält außerdem einen Test für 5.001 simulierte Stimmen. Der Simulationsrequest hat jedoch keine obere Schranke, obwohl der Free-Dienst begrenzte Ressourcen hat. MES+ADD1U darf nicht durch eine Näherung ersetzt werden. Vor einer Änderung an der Request-Grenze müssen Grenzwerte, reproduzierbare Seeds und die bestehende Batch-/Transaktionssemantik getestet werden.
- **Produktentwickler (Bürgerprozess/UX/Anforderungen):** Der Prozess von Projekterfassung über Abstimmungsschluss bis zur Ergebnis- und Auditansicht ist im Prototyp abgebildet. Die UX muss synthetische Vorschläge und Simulationsstimmen deutlich als künstliche Daten kennzeichnen. Für den kostenlosen Demo-Betrieb sind begrenzte, wiederholbare Simulationsläufe transparenter als ein unbeschränktes Eingabefeld.

### Gemeinsame Entscheidung
Die fachlich wichtigste nächste Codeaufgabe ist eine explizite, dokumentierte Obergrenze für die Anzahl synthetischer Stimmen je API-Aufruf, einschließlich Grenzwerttests und UI-Hinweis. Das reduziert das Risiko unkontrollierter Speicher-/Transaktionslast auf Render Free, ohne MES+ADD1U, die Stimmenquellentrennung oder das Datenmodell zu verändern.

### Umsetzung und Blockade
- In diesem Review wurde **kein funktionaler Code geändert**. Die vorhandene Testdatei konnte aus GitHub gelesen werden, aber es steht kein lokaler Checkout des Repositories zur Verfügung; die Containerumgebung enthält kein Repository. Die GitHub-Connector-Funktionen bieten in diesem Lauf keinen Test-Runner und für den aktuellen HEAD wurde kein CI-Workflow-Lauf gefunden.
- Ohne einen ausführbaren Testlauf wäre es nicht verantwortbar, die API-Grenze samt Regressionstests als abgeschlossenen Code-Schritt zu committen oder zu deployen. Insbesondere wäre ein bloßer Dokumentations-/UI-Limit-Patch ohne verifizierte Backend-Grenze unsicher.
- **Abgeschlossener Entwicklungsschritt dieses Meetings:** aktueller Architektur-, Test- und Deploy-Stand wurde geprüft und dieser Review samt konkreter Entscheidung und Blockade in diesem Log dokumentiert.
- Testergebnis dieses Meetings: keine Tests ausgeführt; daher kein Pass/Fail behauptet.
- Commit: wird durch diesen Log-Commit dokumentiert.
- Deploy: keiner ausgelöst. Der bestehende Deploy bleibt `dep-dc8kla6c6qcc73fap78g` (`live`); kein neuer Build nach dieser Dokumentation.

### Nächste konkrete Aufgabe
Einen ausführbaren Checkout oder GitHub-Actions-Testworkflow für den aktuellen `main`-HEAD bereitstellen bzw. wiederherstellen. Danach die 10.000-Stimmen-Grenze im Backend (nicht nur im UI) einführen, Tests für 1, 10.000 und 10.001 Stimmen ergänzen, README/API-Vertrag aktualisieren und die vollständige Suite ausführen. Erst bei erfolgreichem Testlauf mergen und den tatsächlichen Render-Deploy-Commit samt API-Smoke-Tests prüfen.


## 2026-12-03 12:27 CET – Verifikation der 10.000er-Simulationsgrenze und Live-Betriebsbefund

### Rollenreview
- **Software Engineer (Architektur/API/Sicherheit):** Der aktuelle Main-Commit begrenzt den Simulationsrequest serverseitig auf 10.000 Stimmen (ge=1, le=10000). Die SQLite-Konfiguration setzt 30 Sekunden Busy-Timeout, aktiviert Foreign Keys und WAL. Das reduziert typische Lock-Konflikte, garantiert aber keine parallelen Schreibzugriffe; SQLite erlaubt weiterhin nur einen Writer zur selben Zeit. Der Demo-Status ohne Identitäts-/Wahlberechtigungsprüfung bleibt unverändert.
- **Implementierungsentwickler (Code/Algorithmus/Tests/Performance):** GitHub Actions Run 47094368163, Job pytest, ist abgeschlossen mit success: **58 passed, 1 warning, 7.84 s**. Die Regressionstests weisen 10.001 Stimmen mit HTTP 422 und ohne Teilpersistenz zurück und akzeptieren exakt 10.000 Stimmen. MES+ADD1U wurde nicht verändert; manuelle Teststimmen und synthetische SIM-Stimmen bleiben getrennt. Im Live-Log wurde allerdings sqlite3.OperationalError: database is locked beobachtet; die Test-Suite deckt diesen Produktionskonflikt zwischen konkurrierenden Schreiboperationen noch nicht ab.
- **Produktentwickler (Bürgerprozess/UX/Anforderungen):** Das UI begrenzt Eingaben auf 10.000 und kommuniziert getrennte, reproduzierbare Simulationsläufe. Bei einem Fehler darf die UI einen Lauf nicht als erfolgreich darstellen. Ein geschlossener Prozess darf erst nach abgeschlossenem Simulationslauf verlässlich den eingefrorenen Stimmensatz bilden.

### Entscheidung
Der bereits integrierte 10.000er-Cap ist der abgeschlossene funktionale Schritt dieses Durchlaufs. Keine weitere spekulative Codeänderung oder ein zweiter Deploy wird vorgenommen, solange der konkrete SQLite-Lock-Konflikt nicht reproduziert und eingegrenzt ist. Nächste Priorität ist ein gezielter Regressionstest für konkurrierende Schreiboperationen (Simulation gegen Prozessabschluss bzw. weitere Simulation) und eine Entscheidung, ob die Demo auf SQLite mit serialisierten Writes bleiben kann oder eine persistente PostgreSQL-Datenbank benötigt. MES+ADD1U bleibt unverändert.

### Änderungen und Testergebnisse
- Bereits vorhandener Feature-Commit 4427e6ba6d22ca2c0c7f2c427c6ae01fb864e3b8: README.md, backend/app/db.py, backend/app/routers/processes.py, backend/app/static/index.html, backend/tests/test_api.py.
- Serverseitige Grenze: count zwischen 1 und 10.000; 1.000er-Batches bleiben in einer gemeinsamen Transaktion.
- SQLite: timeout=30, PRAGMA busy_timeout=30000, foreign_keys=ON, synchronous=NORMAL, WAL.
- CI: GitHub Actions Run 47094368163, Job 144211290875: **58 passed, 1 warning, 7.84 s**. Warnung: StarletteDeprecationWarning zur Verwendung von httpx mit starlette.testclient.
- Live-Logs: Prozess- und Bulk-Projektanlage für Prozess a4ca57a5-310b-4c1f-8898-d775e9900899 waren erfolgreich. Anschließende POST /close-Requests endeten am 03.12.2026 um 11:23:01Z, 11:23:14Z und 11:24:17Z mit HTTP 500. POST /simulate?count=1000&approval_probability=0.25 endete um 11:25:13Z mit HTTP 500. Der Trace enthält sqlite3.OperationalError: database is locked beim Insert in ballots um 11:25:18Z. Die genaue Ursache bzw. konkurrierende Gegenoperation ist mit den vorliegenden Logs noch nicht abschließend bewiesen; deshalb wird kein erfolgreicher Produktions-Simulationstest behauptet.

### Commit und Deploy
- Funktionaler Commit: 4427e6ba6d22ca2c0c7f2c427c6ae01fb864e3b8.
- Render Build und Deploy erfolgreich: dep-dc8kv88m7kps73dmq3qg, Status live, Commit 4427e6ba6d22ca2c0c7f2c427c6ae01fb864e3b8.
- Kein zusätzlicher Deploy nach diesem Verifikationsreview ausgelöst.
- Ein direkter HTTP-Smoke-Test über den verfügbaren Webzugriff war nicht möglich; die öffentliche URL war dort nicht abrufbar. Render meldet den Deploy als live, aber die geloggten API-500er verhindern eine uneingeschränkte Betriebsfreigabe.

### Nächster konkreter Schritt
Konkurrierende Schreibzugriffe auf demselben Prozess gezielt reproduzieren und absichern: Simulation muss entweder vollständig committen oder ohne Teilpersistenz abbrechen; Prozessabschluss darf nicht parallel dazu den Status ändern. Regressionstests ergänzen, vollständige Suite ausführen und erst nach erfolgreicher Verifikation neu deployen.


## 2026-12-03 – DE-018: SQLite-Schreibzugriffe serialisiert

### Änderung
- 30-Sekunden-Timeout entfernt: sqlite3 connection timeout auf 0,25 Sekunden und PRAGMA busy_timeout auf 250 ms reduziert.
- Neue prozessweite Schreibsperre als FastAPI-Dependency. Alle mutierenden Process-Endpunkte (Anlage, Projektimport, Öffnen, manuelle Stimmabgabe, Simulation, Schließen und Ergebnisberechnung) laufen innerhalb derselben Sperre. Leseendpunkte bleiben ungesperrt.
- Simulation und Prozessabschluss können im selben App-Prozess nicht mehr gleichzeitig SQLite-Schreibtransaktionen starten. Die Simulation bleibt atomar; ein Rollback bei Fehlern bleibt bestehen.
- WAL und Foreign-Key-Prüfung bleiben aktiviert; MES+ADD1U und Datenmodell werden nicht verändert.

### Regressionstest
- Neuer paralleler API-Test startet Simulation und Prozessabschluss gleichzeitig. Zulässige Ergebnisse: Simulation commitet vollständig und der Prozess schließt danach, oder der Prozess schließt zuerst und die Simulation wird mit 409 abgewiesen. HTTP 500 und Teilpersistenz sind nicht zulässig.
- Der Test prüft explizit busy_timeout=250 ms.
- Wichtig: Die Sperre gilt pro App-Prozess. Für mehrere Uvicorn-Worker oder mehrere Render-Instanzen ist SQLite als Mehrschreiber-Datenbank ungeeignet; dafür wäre PostgreSQL oder ein prozessübergreifender Lock nötig. Der Render-Service muss mit genau einem Worker laufen, solange SQLite genutzt wird.

### Status
- GitHub Actions Run 47096299071: **59 passed, 1 warning, 6.12 s** (erfolgreich).
- Render-Service: 1 Instanz, Startkommando `uvicorn app.main:app` ohne zusätzliche Worker; damit deckt die prozessweite Sperre die aktive App-Instanz ab.
- Änderungen sind auf `main` committed. Render-Auto-Deploy ist aktiviert, hat den neuen Commit zum Zeitpunkt dieses Log-Eintrags aber noch nicht als Deploy übernommen. Produktionsverifikation und Smoke-Test stehen daher noch aus; keine erfolgreiche Live-Freigabe behauptet.



## 2026-12-03 – DE-019: Spitzen-Speicherbedarf der Massensimulation reduziert

### Produktionsbefund
- Während des manuellen 10.000-Stimmen-Tests stieg der Render-RAM-Verbrauch der Free-Instanz auf rund 534 MB bei einem Limit von 512 MiB (nahezu 100 %).
- Render meldete um 11:46:54 UTC einen Neustart der Instanz. Der App-Prozess startete anschließend wieder erfolgreich.
- Im untersuchten Logfenster wurden keine 5xx- oder Python-Fehlermeldungen gefunden. Ein OOM-Kill ist aufgrund des RAM-Limits und des Neustarts plausibel, aber nicht abschließend bewiesen.
- Im Logfenster war kein abgeschlossener 10.000er-Simulationsrequest protokolliert. Die Speicherung und der genaue Zustand des vom Nutzer gestarteten Testprozesses sind daher nicht verifiziert.
- Die bisherige Implementierung erzeugte ORM-Objekte für jeden Ballot und jede Approval-Kante. Bei 10.000 Stimmen und 100 Projekten können dabei rund 250.000 Approval-Objekte entstehen. Das ist der zentrale vermeidbare Python-Speicherverbrauch.

### Umsetzung im PR #8
- Simulationsschreibvorgang auf SQLAlchemy-Core-Executemany umgestellt: Ballots und Approval-Kanten werden als einfache Mapping-Datensätze eingefügt, ohne vollständige ORM-Objektgraphen aufzubauen.
- Batchgröße von 1.000 auf 250 Stimmen reduziert. Die Approval-Datensätze werden je Chunk geschrieben und die Python-Listen anschließend freigegeben.
- Die gesamte Simulation bleibt eine einzige atomare Datenbanktransaktion. Bei einem Fehler wird der gesamte Lauf zurückgerollt; Seed-basierte SIM-Kennungen und die Stimmenquellentrennung bleiben erhalten.
- 10.000-Stimmen-Regressionstest erweitert: 100 Projekte, 10.000 Stimmen und deterministisch erwartete 249.637 Approval-Kanten.
- UI und README an die tatsächliche 250er-Core-Batch-Implementierung angepasst. Die veraltete README-Aussage zum 30-Sekunden-SQLite-Timeout korrigiert; tatsächlicher Notfall-Busy-Timeout ist 250 ms.
- MES+ADD1U, seine Parameter und das Auditformat wurden nicht verändert.

### Aufräumen und Datensicherheit
- Keine Datenbankzeilen und keine bestehenden Prozesse wurden gelöscht. Ein unbekannter Testprozess darf nicht ohne verifizierte Prozess-ID und Prüfung der gespeicherten Stimmen entfernt werden.
- Die Simulation arbeitet weiterhin atomar. Ein beim Instanzneustart nicht committeter Lauf sollte durch SQLite-Rollback vollständig verworfen werden; ob und wie viele Stimmen des konkreten UI-Prozesses bereits committed wurden, ist ohne direkten Datenbankzugriff nicht feststellbar.
- Keine Löschung oder Bereinigung produktiver/benutzergenerierter Testdaten durchgeführt.

### Verifikation und Deployment
- PR: https://github.com/davidgirten74-spec/demokratie-effizient-machen/pull/8
- Die verfügbare Repository-Integration meldet für den neuen Head derzeit keine Workflow-Runs oder Statuschecks; die üblichen Workflow-Dateien waren auf dem Main-Branch nicht auffindbar. Daher wurde kein Pytest-Ergebnis behauptet.
- Kein Merge und kein Render-Deploy ausgelöst. Die Änderung bleibt bis zu einer ausführbaren Testverifikation außerhalb des Live-Dienstes.
- Nächster Schritt: Tests für 10.000 Stimmen mit 100 Projekten auf einem ausführbaren CI-/Checkout ausführen; danach PR integrieren und erst dann Render deployen. Nach Deploy RAM-Spitze und tatsächliche 10.000er-Simulation erneut messen.


## 2026-12-03 14:10 CET – DE-020: Review manuelle Testschlüssel und Live-Speicherfehler

### Rollenreview
- **Software Engineer (Architektur/API/Sicherheit):** PR #9 normalisiert `voter_key` bereits im Pydantic-Eingabemodell mit `strip()`. Dadurch laufen Reservierung des `SIM-`-Präfixes und Datenbank-Duplikatprüfung auf dem kanonischen Wert. Das bleibt eine pseudonyme Testkennung, keine Identitäts- oder Wahlberechtigungsprüfung. Der Service ist weiterhin eine einzelne Render-Free-Instanz mit 512 MiB.
- **Implementierungsentwickler (Code/Algorithmus/Tests/Performance):** PR #9 enthält die Normalisierung, einen API-Regressionstest für getrimmte Kennungen, Duplikate und ein mit Leerzeichen umgebenes `SIM-`-Präfix sowie eine README-Ergänzung. MES+ADD1U ist nicht geändert. Der letzte nachweisbare erfolgreiche CI-Lauf ist Backend tests #47 für den Main-Stand vor PR #9; er validiert die PR-Änderung nicht. Für den PR-Head konnte in dieser Prüfung kein zugehöriger Testlauf nachgewiesen werden; ein lokaler Checkout zum Ausführen von pytest stand nicht zur Verfügung.
- **Produktentwickler (Bürgerprozess/UX/Anforderungen):** Manuelle Teststimmen und synthetische `SIM-`-Stimmen bleiben strikt getrennt. Die Eingabenormalisierung macht das Verhalten bei Leerzeichen vorhersehbar. Das Produkt bleibt ausdrücklich eine Demo ohne echte Identitäts- oder Wahlberechtigungsprüfung.

### Gemeinsame Entscheidung
- Die Normalisierung manueller Testschlüssel ist der abgegrenzte nächste Integritätsschritt. PR #9 bleibt offen, bis die vollständige Backend-Testsuite nachweislich für den PR-Head erfolgreich gelaufen ist.
- Keine Änderung am MES+ADD1U-Verfahren, an bestehenden Stimmen oder an Audit-Datensätzen.

### Änderungen
- Bereits im PR-Branch `fix/normalize-manual-voter-keys` vorhanden: `backend/app/schemas/process.py`, `backend/tests/test_api.py`, `README.md`.
- Diese Meetingnotiz ergänzt das Protokoll; keine weiteren Anwendungscodeänderungen in diesem Review.

### Prüfungen
- GitHub Main-Commit: `9162c41ee370f3cbd0771c3ee2bc0a08940dd122`.
- GitHub Actions Backend tests Run **#47 / 47100581842**: erfolgreich für den damaligen Main-Stand; nicht als PR-Validierung zu werten.
- PR #9: fünf Commits voraus gegenüber `main`; die geänderten Dateien sind `MEETING_LOG.md`, `README.md`, `backend/app/schemas/process.py` und `backend/tests/test_api.py`.
- Vollständige Tests für den PR-Head: **nicht ausgeführt/nicht nachgewiesen**. Grund: In dieser Ausführung war kein lokaler Repository-Checkout bzw. ausführbarer Test-Runner verfügbar und es ließ sich kein CI-Lauf für den PR-Head verifizieren. Deshalb kein Merge und kein Deploy.

### Render-Status
- Letzter erfolgreicher Deploy: `dep-dc8livjrjlhs73fn8aj0`, Commit `9162c41`, Status `live`.
- Render-Event um **2026-12-03 12:15:43 UTC** meldet `server_failed` mit `oomKilled.memoryLimit=512Mi`; der vorherige Instanzneustart war somit tatsächlich ein OOM-Kill.
- Render meldete die Instanz um **12:16:10 UTC** wieder als verfügbar. Der Deploy selbst blieb der zuvor erfolgreiche Deploy auf `9162c41`; PR #9 wurde nicht deployed.

### Commit und nächster Schritt
- Meetingnotiz wird auf dem PR-Branch committed. Anwendungscode bleibt bis zur erfolgreichen PR-Testausführung unverändert.
- Nächster konkreter Schritt: PR-Branch lokal auschecken oder CI-Lauf für dessen aktuellen Head herstellen und `cd backend && PYTHONPATH=. pytest -q` ausführen. Nur bei erfolgreichem vollständigem Lauf PR #9 mergen; danach Render-Deploy und tatsächlichen Live-Status prüfen.
