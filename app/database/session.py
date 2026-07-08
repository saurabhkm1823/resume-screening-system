"""
Database session management using SQLAlchemy.
Provides an engine, a session factory, a declarative Base, and a
FastAPI dependency (`get_db`) that yields a request-scoped session.
"""
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings

_db_url = settings.sqlalchemy_database_url
_engine_kwargs = {"pool_pre_ping": True, "future": True}

# SQLite (used for local testing) does not support the pool_size /
# max_overflow arguments that apply to server-based databases like
# PostgreSQL, so only pass them for non-SQLite backends.
if not _db_url.startswith("sqlite"):
    _engine_kwargs.update(pool_size=10, max_overflow=20)
else:
    from sqlalchemy.pool import StaticPool
    _engine_kwargs.update(connect_args={"check_same_thread": False}, poolclass=StaticPool)

engine = create_engine(_db_url, **_engine_kwargs)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)


class Base(DeclarativeBase):
    """Declarative base class for all ORM models."""
    pass


def get_db() -> Generator:
    """FastAPI dependency that yields a database session and ensures it is closed."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
