"""
Database initialization utilities.
Creates all tables based on ORM models. In production, prefer using
Alembic migrations; this is provided for quick bootstrap / Docker startup.
"""
import logging
import time

from sqlalchemy.exc import OperationalError

from app.database.session import Base, engine
# Import all models so they are registered on Base.metadata before create_all
from app.models import candidate, job, resume, match  # noqa: F401

logger = logging.getLogger(__name__)


def wait_for_db(max_retries: int = 15, delay_seconds: int = 2) -> None:
    """Wait for the database to become available (useful for docker-compose startup ordering)."""
    for attempt in range(1, max_retries + 1):
        try:
            conn = engine.connect()
            conn.close()
            logger.info("Database connection established.")
            return
        except OperationalError:
            logger.warning(
                "Database not ready yet (attempt %d/%d). Retrying in %ds...",
                attempt, max_retries, delay_seconds,
            )
            time.sleep(delay_seconds)
    raise RuntimeError("Could not connect to the database after multiple retries.")


def init_db() -> None:
    """Create all database tables if they do not already exist."""
    wait_for_db()
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created/verified successfully.")
