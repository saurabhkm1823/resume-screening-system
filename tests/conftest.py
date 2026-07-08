"""
Pytest fixtures.
Uses an isolated SQLite database for fast, dependency-free test runs
(the production system uses PostgreSQL; SQLAlchemy's abstraction lets
the same models run against SQLite for testing purposes). JSONB columns
are swapped for JSON automatically by SQLAlchemy's generic type fallback
is NOT automatic for postgres dialect types, so this conftest patches
the Base metadata to use a SQLite-compatible engine via a variant type.
"""
import os
import sys

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

os.environ.setdefault("EMAIL_ENABLED", "false")
os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")

# Patch JSONB -> JSON for SQLite compatibility before models are imported.
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy import JSON
JSONB.__init__ = JSON.__init__  # type: ignore

from app.database.session import Base, get_db
from app.main import app

TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function", autouse=True)
def setup_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def db_session():
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
