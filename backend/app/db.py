import os
from threading import Lock

from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./demokratie_effizient.db")
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql+psycopg://", 1)
elif DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+psycopg://", 1)

is_sqlite = DATABASE_URL.startswith("sqlite")
# SQLite has one writer at a time. Serialize every application write request
# instead of making each connection wait for an arbitrary 30-second busy timeout.
_SQLITE_WRITE_LOCK = Lock()
connect_args = {"check_same_thread": False, "timeout": 0.25} if is_sqlite else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args, future=True)


def sqlite_write_lock():
    """FastAPI dependency that serializes SQLite mutations in this app process."""
    if not is_sqlite:
        yield
        return
    _SQLITE_WRITE_LOCK.acquire()
    try:
        yield
    finally:
        _SQLITE_WRITE_LOCK.release()


if is_sqlite:
    @event.listens_for(engine, "connect")
    def configure_sqlite_connection(dbapi_connection, _connection_record):
        cursor = dbapi_connection.cursor()
        # A short emergency fallback only; normal in-process contention is queued
        # by sqlite_write_lock before a write transaction starts.
        cursor.execute("PRAGMA busy_timeout=250")
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA synchronous=NORMAL")
        cursor.close()

    # WAL improves reader/writer coexistence for this single-instance demo.
    with engine.begin() as connection:
        connection.exec_driver_sql("PRAGMA journal_mode=WAL")

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
