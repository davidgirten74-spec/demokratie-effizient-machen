# Demokratie effizient machen

Prototyp für kommunale Bürgerbudgets: Projekte einreichen, Zustimmung erfassen, Stimmensätze simulieren und eine nachvollziehbare MES+ADD1U-Auswertung erzeugen.

## Status und Grenzen

Dies ist eine technische Demo, **kein Wahl- oder Bürgerentscheid-System**. Es gibt keine echte Identitäts- oder Wahlberechtigungsprüfung. Manuelle Stimmen sind Teststimmen; synthetische Stimmen werden mit dem reservierten Präfix `SIM-` gekennzeichnet und im Dashboard getrennt gezählt. Der kostenlose Web-Service kann ohne dauerhafte Datenbank bei Neustarts Daten verlieren.

## Ablauf

1. Budgetprozess mit Budget und Währung anlegen.
2. Projekte mit ganzzahligen Kosten in der gewählten Währung eintragen.
3. Abstimmung öffnen.
4. Teststimmen einzeln erfassen oder synthetische Stimmen gesammelt erzeugen.
5. Abstimmung schließen.
6. Im Dashboard **MES + ADD1U berechnen** ausführen.
7. Ergebnis, Auswahlreihenfolge, Budgetverbrauch, Reichweite und Audit-Prüfsummen ansehen.

## API

- `GET /health` – Status
- `GET /docs` – interaktive API-Dokumentation
- `POST /processes` – Prozess anlegen
- `POST /processes/{id}/projects` – Projekt anlegen
- `POST /processes/{id}/projects/generate?count=24&seed=123` – reproduzierbare, zufällige Projektvorschläge (1–100) als nicht gespeicherte Vorschau
- `POST /processes/{id}/open` – Abstimmung öffnen
- `POST /processes/{id}/ballots` – manuelle Teststimme (äußere Leerzeichen im Testschlüssel werden vor Reservierungs- und Duplikatprüfung entfernt)
- `POST /processes/{id}/simulate?count=10000&approval_probability=0.25&seed=123` – Massensimulation mit maximal 10.000 Stimmen pro Request; größere Experimente in getrennten, reproduzierbaren Läufen ausführen
- `GET /processes/{id}/results` – Dashboard-Daten
- `POST /processes/{id}/close` – Stimmensatz schließen
- `POST /processes/{id}/result` – MES+ADD1U einmalig berechnen und Audit-Datensatz speichern
- `GET /processes/{id}/audit` – Snapshot und SHA-256-Integritätsprüfung

## Algorithmus

Die Engine ist als versionierter Adapter implementiert (`MES+ADD1U`). Sie nutzt einen nativen C++-Port der archivierten JavaScript-Referenz, wenn ein C++-Compiler verfügbar ist, und einen vektorisierten NumPy-Fallback für bis zu 2.500 Stimmen. Für größere Stimmensätze ist ein C++-Compiler erforderlich. Eingaben verwenden ganzzahlige Währungseinheiten; Nachkommabeträge werden beim Anlegen abgewiesen.

Gleichstände bei identischen MES-Scores und bei identischer Zustimmungszahl in der utilitaristischen Ergänzung werden stabil anhand der eingefrorenen Projekt-Reihenfolge aufgelöst. Die Reihenfolge ist Teil des Audit-Snapshots und macht die Auswahl reproduzierbar. Diese Regel entspricht der stabilen Sortierung der Referenzimplementierung; sie ist keine zusätzliche Fairnessregel.

Jeder Audit-Datensatz protokolliert zusätzlich Engine-Pfad (C++ oder NumPy-Fallback), Compiler-/Runtime-Versionen, Geldrepräsentation sowie die verwendeten Reihenfolge- und Tie-Breaking-Regeln. Algorithmusparameter und Projekt-/Stimmzettelreihenfolge sind Teil des gehashten Snapshots bzw. Ergebnisses.

Referenz: https://gist.github.com/DominikPeters/5eb217aced7e4355ed1745c7f38eb206

## Lokal starten

```bash
cd backend
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows: .venv\\Scripts\\activate
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

Tests:

```bash
cd backend
PYTHONPATH=. pytest -q
```

## Hosting

Render Free in Frankfurt; Konfiguration siehe `render.yaml`. SQLite auf einem ephemeren Free-Web-Service ist nicht dauerhaft. Für produktionsähnliche Tests wird eine persistente PostgreSQL-Datenbank benötigt. Keine personenbezogenen oder echten Wahl-Daten eingeben.


## Benchmarks

Neue Neuberechnungen auf drei Pabulib-Originaldatensätzen: [`benchmarks/README.md`](benchmarks/README.md) und [`benchmarks/mes_add1u_pabulib_benchmarks_2026-12-02.csv`](benchmarks/mes_add1u_pabulib_benchmarks_2026-12-02.csv).


Weiterführend: [Vergleich der MES+ADD1U-Auswahl mit den historischen Pabulib-Markierungen](benchmarks/selection_comparison.md).


Stadtteilbezogene Reichweitenanalyse für Warszawa: [Analyse](benchmarks/neighborhood_reach.md) und [CSV](benchmarks/neighborhood_reach_2026-12-02.csv).

Strategische Mehrfachstimmen-/Sybil-Angriffe: [synthetischer Manipulationsbericht](benchmarks/strategic_manipulation.md) und [Sweep-CSV](benchmarks/strategic_sybil_sweep.csv).

Strategische Approval-Ballot-Varianten: [Bericht](benchmarks/approval_strategy_scenarios.md) und [Ergebnis-CSV](benchmarks/approval_strategy_results.csv).

Koalitions- und Blockverhalten: [Bericht](benchmarks/coalition_block_scenarios.md) und [Sweep-CSV](benchmarks/coalition_block_sweep.csv).

Projektaufspaltung: [synthetischer Bericht](benchmarks/project_splitting_scenarios.md) und [Ergebnis-CSV](benchmarks/project_splitting_results.csv).

Projektzusammenlegung: [synthetischer Bericht](benchmarks/project_merging_scenarios.md) und [Ergebnis-CSV](benchmarks/project_merging_results.csv).

Kostenschätzungs-Sensitivität: [Bericht](benchmarks/cost_estimation_sensitivity.md) und [Sweep-CSV](benchmarks/cost_estimation_sensitivity.csv).

Skalierung kleiner/mittlerer/großer Portfolios: [Benchmark-Bericht](benchmarks/portfolio_scale_benchmark.md) und [CSV](benchmarks/portfolio_scale_benchmark.csv).


## Ballot-source separation (demo safety)

A process may contain either manual test ballots or synthetic `SIM-` simulation ballots, but never both when calculating an allocation. `POST /processes/{id}/result` returns HTTP 409 for a mixed-source process. Create separate demo processes for manual test ballots and synthetic simulation runs. The audit snapshot and result record the source classification and source-specific counts. This is a demo safeguard only: manual test ballots are not identity-checked, and synthetic ballots are never real votes.


## Simulationsergebnis im Dashboard

Nach dem Schließen eines Prozesses und dem einmaligen Aufruf von POST /processes/{id}/result liefert GET /processes/{id}/results das gespeicherte MES+ADD1U-Ergebnis unter allocation zurück. Das Dashboard zeigt alle Projekte mit Auswahlstatus, Reihenfolge, Zustimmungen und Auswahlpfad (MES oder ADD1U), außerdem Budgetverbrauch, Restbudget, Stimmenreichweite und den Audit-Hash. Vor einer Berechnung ist allocation null und allocation_status gleich not_run. Die Ergebnisanzeige verwendet ausschließlich den unveränderten, gespeicherten Engine-Output.


## Bulk project import

Draft processes support `POST /processes/{id}/projects/bulk` with a `projects` array containing 1–100 entries. Each entry uses the same validation as the single-project endpoint: title, description and positive whole-unit cost. Duplicate titles within the batch or against existing projects are rejected case-insensitively. All rows are inserted in one transaction; the request either adds the complete ordered batch or adds nothing. The dashboard offers a tab-separated editor and an editable example package. Example costs are illustrative only and are not municipal cost estimates.


## Projektkategorien und Größenklassen

Jedes Projekt speichert eine fachliche Kategorie (`education`, `mobility`, `social`, `environment`, `culture`, `health`, `housing`, `digital`, `public_space`, `other`) sowie eine explizit angegebene Größenklasse (`small`, `medium`, `large`). Die Größenklasse ist bewusst keine automatische Kostenschwelle: identische Kosten können je nach Kommune, Standort und Leistungsumfang unterschiedliche Projektgrößen bedeuten. Bestehende Datenbankeinträge erhalten bei der additiven Startmigration die neutralen Werte `other` und `medium`. Diese Metadaten ändern die MES+ADD1U-Berechnung nicht.


## Duplikatschutz bei Projekten

Sowohl die Einzelanlage als auch der Mehrfachimport weisen Projekttitel zurück, die innerhalb desselben Entwurfsprozesses bereits vorhanden sind. Der Vergleich ignoriert Groß-/Kleinschreibung und äußere Leerzeichen. Ein abgewiesener Einzel- oder Batch-Request erzeugt keine zusätzlichen Projekte.


## Zufallsgenerierte Projektpakete und skalierte Massensimulation

Das Dashboard kann 1–100 unterschiedliche, synthetische Projektvorschläge aus mehreren kommunalen Themenfeldern und Quartiersvarianten erzeugen. Die Vorschläge werden zunächst nur als Vorschau in den tab-getrennten Editor geladen; erst nach Prüfung und Klick auf den Sammelimport werden sie gespeichert. Ein Seed kann über die API zur Reproduktion angegeben werden. Titel vorhandener Projekte werden bei der Generierung ausgeschlossen. Beispielkosten sind ausschließlich Modellannahmen und müssen fachlich geprüft werden.

Die Massensimulation ist auf maximal 10.000 Stimmen pro Request begrenzt. Die Ballot- und Approval-Zeilen werden über SQLAlchemy Core executemany in 250er-Batches geschrieben. Dadurch werden keine vollständigen ORM-Objektgraphen für zehntausende Stimmen im Session-Speicher aufgebaut. Alle Batches bleiben Teil einer einzigen Datenbanktransaktion; bei Fehlern wird der gesamte Lauf zurückgerollt. Der Seed macht Läufe reproduzierbar. SQLite-Schreibzugriffe werden im einzelnen App-Prozess serialisiert; der SQLite-Busy-Timeout beträgt 250 ms als Notfall-Fallback, WAL verbessert die Koexistenz von Lese- und Schreibzugriffen. Diese Maßnahmen reduzieren den Spitzen-Speicherbedarf und Lock-Fehler, ersetzen aber keine persistente Datenbank und garantieren keine beliebig großen Läufe auf dem Free-Tier. Für spätere MES+ADD1U-Auswertungen größerer Stimmensätze ist weiterhin der native C++-Compiler erforderlich; der NumPy-Fallback bleibt bewusst auf 2.500 Stimmen begrenzt. MES+ADD1U selbst wird nicht verändert.
