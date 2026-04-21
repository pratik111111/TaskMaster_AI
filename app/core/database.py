# app/core/database.py
# ─────────────────────────────────────────────
# This file sets up the database connection.
# SQLAlchemy talks to SQLite (a file-based SQL DB).
# SessionLocal is a "factory" — call it to get a DB session.
# ─────────────────────────────────────────────

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# SQLite file will be created at ./taskmaster.db
DATABASE_URL = "sqlite:///./taskmaster.db"

# connect_args is needed only for SQLite (threading fix)
engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)

# Each request gets its own DB session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# All models will inherit from this Base class
Base = declarative_base()


def get_db():
    """
    FastAPI dependency — yields a DB session per request,
    then closes it automatically when the request is done.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
