# Entwicklungstagebuch – Demokratie effizient machen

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
