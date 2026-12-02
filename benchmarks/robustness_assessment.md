# MES+ADD1U – technischer und demokratischer Robustheitsbericht

**Status:** interne Synthese / Review-Entwurf  
**Algorithmus:** MES+ADD1U, Version `peters-mes-js-port-cpp-1.1.0`  
**Einsatzgrenze:** ausschließlich Demonstrator und synthetische Tests; keine echte Abstimmung oder Mittelbindung.

## 1. Kurzfazit

Die bisherige Evidenz zeigt zwei unterschiedliche Eigenschaften, die getrennt bewertet werden müssen:

1. **Reproduzierbarkeit bei unveränderten Eingaben:** Die Pabulib-Originaldatensätze blieben in neun getesteten Eingabereihenfolge-Permutationen bei gleicher Auswahlmenge und gleichen Gesamtausgaben. C++-Engine und Python-Fallback stimmten auf den archivierten Referenz-Fixtures überein. Das spricht für technische Deterministik in den geprüften Fällen.
2. **Empfindlichkeit gegenüber veränderten Eingaben:** Synthetische Tests zeigen, dass zusätzliche Identitäten, koordinierte oder strategische Zustimmungsänderungen, Projektaufspaltung/-zusammenlegung und kleine Kosten- oder Budgetänderungen die Auswahl verändern können. Die Auswahl ist daher nicht manipulationssicher und nicht allgemein input-robust.

**Gesamtbewertung:** MES+ADD1U ist als nachvollziehbarer Verteilungsbaustein für einen Demonstrator weiter prüfenswert. Es ist aber allein kein vollständiges demokratisches Verfahren. Identitäts-/Einmalteilnahme, Projektmoderation, Kostenprüfung, Datenschutz, Stimmgeheimnis und Einspruchsregeln sind eigenständige zwingende Schutzschichten.

## 2. Evidenzbasis

| Prüfbereich | Beobachtung | Aussagegrenze |
|---|---|---|
| Referenztreue | C++ und NumPy stimmen auf den archivierten Referenz-Fixtures überein; zusätzlich 100/100 zufällige Differentialfälle laut dokumentiertem Testlauf | Kein Ersatz für eine externe formale oder unabhängige Codeprüfung |
| Reihenfolge | 9/9 Permutationsläufe über drei Pabulib-Datensätze behalten Auswahlmenge und Gesamtkosten | Beweist keine allgemeine Reihenfolgeunabhängigkeit für alle Instanzen |
| Sybil-/Identitätsinflation | 11 zusätzliche Kennungen ändern im synthetischen 100-Stimmen-Fall p0+p1 zu p0+p2 | Demonstriert die fehlende Identitätsprüfung der Demo, nicht ein reales Angriffsereignis |
| Approval-Strategien | Vier selektiv geänderte Stimmzettel oder fünf überinklusive Stimmzettel ändern im 40-Stimmen-Fall die Auswahl | Ein konstruierter Mechanismustest, keine Häufigkeitsschätzung realen Verhaltens |
| Koalition | Sechs von 100 bestehenden Stimmen reichen im konstruierten Fall zur Auswahländerung | Koordination ist nicht automatisch illegitim; politische Organisation ist ein normaler Teil demokratischer Prozesse |
| Projektaufspaltung/-zusammenlegung | Aufteilen oder Zusammenführen von Vorhaben verändert die Auswahl in den getesteten Fällen | Benötigt klare Einreichungs- und Moderationsregeln; kein Beweis, dass jede Aufteilung problematisch ist |
| Kostenschätzung | Änderung einer Projektkostenschätzung um eine Einheit verändert in einem Testfall die Auswahl | Ergebnis hängt von konkreter Budgetgrenze und Portfolio ab |
| Sensitivität | 150 Läufe mit Kosten-, Zustimmungs- und Budgetperturbationen zeigen teils hohe Auswahländerungsraten | Ein synthetisches Baseline-Profil mit festem Seed; nicht auf alle Bürgerbudgets verallgemeinerbar |

## 3. Zentrale technische Befunde

### 3.1 Reproduzierbarkeit ist nicht Manipulationsresistenz

Ein Algorithmus kann bei identischen Eingaben deterministisch sein und dennoch stark auf strategisch veränderte Eingaben reagieren. Die bisherige Reihenfolge-Robustheit beantwortet nur die Frage, ob dieselben Daten in anderer Reihenfolge dieselbe Auswahl ergeben. Sie beantwortet nicht, ob die Daten selbst vertrauenswürdig oder strategisch beeinflusst sind.

### 3.2 Eingabeintegrität ist ein Systemproblem

Die Sybil-Simulation zeigt, dass eindeutige Zeichenketten als `voter_key` keine Identität oder Teilnahmeberechtigung beweisen. Vor einem Pilot ist ein Verfahren zur einmaligen Teilnahme notwendig. Die Prüfung der Teilnahmeberechtigung muss von der konkreten Stimmabgabe getrennt werden, damit kein unnötiger Link zwischen Person und Präferenz entsteht.

### 3.3 Projektdefinitionen beeinflussen die Verteilung

Projektaufspaltung und -zusammenlegung verändern die Menge der Alternativen, auf die Zustimmungen verteilt werden. Deshalb braucht es vor der Abstimmung ein transparentes Regelwerk für inhaltlich überlappende Projekte, Teilprojekte, gemeinsame Trägerschaft und Änderungen am Projektumfang.

### 3.4 Kosten- und Budgetschwellen sind politisch relevant

Die Sensitivitätsanalyse zeigt im untersuchten synthetischen Profil hohe Änderungsraten bereits bei kleinen Budget- und Kostenvariationen. Das ist bei diskreten Auswahlentscheidungen nicht überraschend, aber für die Praxis bedeutsam: Kostenschätzungen müssen plausibilisiert, Änderungen dokumentiert und Schwellenfälle erklärt werden.

## 4. Empfohlene Schutzmaßnahmen

| Risiko | Schutzmaßnahme | Muss vor echtem Pilot? |
|---|---|---|
| Mehrfachteilnahme / Sybil | Datenschutzfreundlicher Einmal-Token oder geeignetes anonymes Berechtigungsverfahren; Identitätsprüfung strikt von Stimmzettel trennen | Ja |
| Bots und Massenabgaben | Rate-Limits, Abuse-Monitoring, sichere Ausgabe/Einlösung von Teilnahmeberechtigungen und nachvollziehbare Incident-Regeln | Ja |
| Projektaufspaltung / Dubletten | Öffentliche Förderfähigkeits- und Ähnlichkeitsregeln, Moderationsprüfung, dokumentierte Einspruchsmöglichkeit | Ja |
| Unplausible Kosten | Fachliche Kostenvorprüfung, standardisierte Kostenelemente, Änderungsprotokoll und Regeln für Nachkalkulation | Ja |
| Strategische Zustimmungsabgabe | Bürger verständlich über das Abstimmungsformat informieren; Auswirkungen transparent simulieren; keine Behauptung von Strategy-Proofness | Ja, als Verfahrensinformation |
| Budgetnahe Auswahl | Sensitivitätsindikator und alternative Szenarien im Auditbericht zeigen; nahe Schwellenfälle kennzeichnen | Empfohlen |
| Intransparente Ergebnisse | Eingabe-Snapshot, Algorithmusversion, Auswahlreihenfolge, Budgetreste und unabhängige Nachrechnung bereitstellen | Ja |

## 5. Offene Prüfungen und Blocker

1. **Unabhängige fachliche Prüfung:** DE-020 ist ausdrücklich noch nicht abgeschlossen. Die internen Differentialtests ersetzen keine unabhängige mathematische und softwaretechnische Prüfung.
2. **Externe Robustheitsprüfung:** Die hier vorliegende Synthese ist ein interner Review-Entwurf. Eine fachliche Freigabe durch unabhängige Personen steht aus.
3. **Identität und Stimmgeheimnis:** Es existiert noch kein pilotfähiger Nachweis für Einmalteilnahme ohne Offenlegung der individuellen Stimmabgabe.
4. **Sicherheit und Datenschutz:** Bedrohungsmodell, Rollen-/Rechtekonzept, DSFA-Prüfung, Löschregeln und Penetrationstest sind offen.
5. **Persistenz und Betrieb:** Dauerhafte Datenbank, getestete Backups/Restores und belastbare Betriebsüberwachung müssen vor Pilotbetrieb vorhanden sein.
6. **Recht und Governance:** Verbindlichkeit, kommunalrechtliche Zulässigkeit, Zuständigkeiten, Beschwerden und Aufsicht sind noch nicht freigegeben.

## 6. Entscheidung

- **Weiterentwicklung des Demonstrators:** Ja.
- **Öffentliche technische Demo mit klar gekennzeichneten synthetischen Daten:** Ja, nach erfolgreicher Live-Abnahme.
- **Kommunaler Parallel-/Schattenpilot ohne echte Mittelbindung:** Erst nach Datenschutz-, Sicherheits- und Governance-Prüfung.
- **Verbindliche Abstimmung oder echte Mittelverteilung:** Nein, solange die genannten Pilot-Blocker nicht geschlossen und unabhängig geprüft sind.

## 7. Reproduktion

- Manipulations- und Szenario-Runner: `backend/scripts/*scenarios.py` sowie die zugehörigen Benchmark-Skripte.
- Adversariale Fixture-Übersicht: `backend/tests/fixtures/adversarial_scenarios.json`.
- Sensitivitätslauf: `PYTHONPATH=. python scripts/parameter_sensitivity_analysis.py --replicates 10 --seed 20261202`.
- Sensitivitätsbericht: [parameter_sensitivity.md](parameter_sensitivity.md).
- Pabulib- und Reihenfolge-Benchmarks: [README.md](README.md).

**Hinweis:** Dieser Bericht ist eine interne technische Synthese. Er ist keine Rechtsberatung, keine Datenschutzfreigabe und keine unabhängige Zertifizierung.
