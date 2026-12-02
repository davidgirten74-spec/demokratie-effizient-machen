# Demokratie effizient machen

MVP-Prototyp für kommunale Bürgerbudgets mit proportionaler Projektfinanzierung.

## Status
Technischer Prototyp, kein Produktivsystem und nicht für echte Wahlen geeignet. Es gibt keine echte Identitäts- oder Wahlberechtigungsprüfung.

## Architektur
- FastAPI / Python
- SQLAlchemy mit SQLite lokal; PostgreSQL über `DATABASE_URL`
- Algorithmusmodul MES + ADD1U
- Audit-/Ergebnisfunktionen und Browseroberfläche

## Lokal starten
```bash
cd backend
pip install -e ".[dev]"
uvicorn app.main:app --reload
```
Öffne anschließend http://127.0.0.1:8000/ . API-Dokumentation: http://127.0.0.1:8000/docs .

## Deployment
Render-Konfiguration: `render.yaml`. Die Demo darf keine echten personenbezogenen Wahl- oder Abstimmungsdaten verarbeiten.
