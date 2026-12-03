from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse
from sqlalchemy import inspect, text
from fastapi.staticfiles import StaticFiles
from app.db import Base, engine
from app import models  # register SQLAlchemy models
from app.routers import health, processes

Base.metadata.create_all(bind=engine)

# Additive migration for existing SQLite and PostgreSQL demo databases.
def migrate_project_metadata():
    columns = {column["name"] for column in inspect(engine).get_columns("projects")}
    with engine.begin() as connection:
        if "category" not in columns:
            connection.execute(text("ALTER TABLE projects ADD COLUMN category VARCHAR(32) NOT NULL DEFAULT 'other'"))
        if "size_class" not in columns:
            connection.execute(text("ALTER TABLE projects ADD COLUMN size_class VARCHAR(16) NOT NULL DEFAULT 'medium'"))

migrate_project_metadata()
app = FastAPI(title="Demokratie effizient machen API", version="0.2.0",
              description="Prototyp für transparente kommunale Bürgerbudgets.")
static_dir = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get("/", include_in_schema=False)
def frontend():
    return FileResponse(static_dir / "index.html")

app.include_router(health.router, tags=["health"])
app.include_router(processes.router, prefix="/processes", tags=["processes"])
