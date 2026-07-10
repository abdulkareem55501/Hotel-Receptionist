"""
SQLAlchemy database initialization and session management.

Handles:
- SQLite engine creation with connection pooling
- Session factory for thread-safe DB access
- Database initialization (creates tables)
- FastAPI dependency injection for sessions

Architecture:
- Engine: Connection to SQLite with pooling
- SessionLocal: Factory for creating sessions (one per request)
- get_db(): FastAPI dependency that provides session to endpoints

Production Notes:
- SQLite is file-based (zero configuration)
- Connection pooling improves performance under load
- Echo mode logs SQL queries (useful for debugging)
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
from typing import Generator
import logging

from models import Base

logger = logging.getLogger(__name__)

# Database configuration
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./hotel_receptionist.db")
ECHO_SQL = os.getenv("ECHO_SQL", "false").lower() == "true"

# SQLite-specific configuration
# StaticPool: single connection for SQLite (no pooling needed for file-based DB)
# For production with PostgreSQL, use QueuePool with pool_size=10, max_overflow=20
engine = create_engine(
    DATABASE_URL,
    echo=ECHO_SQL,  # Log all SQL queries if enabled
    connect_args={"check_same_thread": False},  # SQLite-specific setting
    poolclass=StaticPool,  # Use StaticPool for SQLite
)

# Session factory: creates new sessions
SessionLocal = sessionmaker(
    autocommit=False,  # Explicit commit required
    autoflush=False,   # Manual flush control
    bind=engine
)


def get_db() -> Generator[Session, None, None]:
    """
    FastAPI dependency for database session injection.

    Usage in FastAPI endpoints:
        @app.get("/rooms")
        def get_rooms(db: Session = Depends(get_db)):
            rooms = db.query(Room).all()
            return rooms

    Ensures session is properly closed after request completes.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """
    Initialize database: create all tables.

    Called once on application startup.
    - Creates tables if they don't exist (idempotent)
    - Does NOT drop existing tables (safe for production)
    - Logs success/errors
    """
    try:
        logger.info(f"Initializing database: {DATABASE_URL}")
        Base.metadata.create_all(bind=engine)
        logger.info(" Database initialized successfully")
    except Exception as e:
        logger.error(f" Database initialization failed: {str(e)}")
        raise


def drop_db() -> None:
    """
    Drop all tables (DESTRUCTIVE - use only for testing/development).

    WARNING: This deletes all data. Only use in development.
    """
    try:
        logger.warning("  Dropping all database tables...")
        Base.metadata.drop_all(bind=engine)
        logger.warning(" All tables dropped")
    except Exception as e:
        logger.error(f" Database drop failed: {str(e)}")
        raise


def get_session() -> Session:
    """
    Get a new database session (for scripts/tools outside FastAPI).

    Usage in tools or background tasks:
        db = get_session()
        rooms = db.query(Room).filter(...).all()
        db.close()

    Returns:
        SQLAlchemy Session
    """
    return SessionLocal()
