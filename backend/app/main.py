from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from app.db import Base, engine
from app import models  # register SQLAlchemy models
from app.routers import health, processes

Base.metadata.create_all(bind=engine)
app = FastAPI(title="Demokratie effizient machen API", version="0.2.0",
              description="Prototyp für transparente kommunale Bürgerbudgets.")
static_dir = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get("/", include_in_schema=False)
def frontend():
    return FileResponse(static_dir / "index.html")

app.include_router(health.router, tags=["health"])
app.include_router(processes.router, prefix="/processes", tags=["processes"])
