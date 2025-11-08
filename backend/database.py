"""
Database Configuration and Setup

This module handles SQLAlchemy database engine creation, session management,
and database initialization for the PromptQA application.
"""

import os
from typing import Generator
from sqlalchemy import create_engine, event
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

# Database configuration
from config.settings import settings
DATABASE_URL = settings.database_url

# SQLite-specific configuration
connect_args = {}
poolclass = None

if DATABASE_URL.startswith("sqlite"):
    # Enable foreign key support for SQLite
    connect_args = {"check_same_thread": False}
    # Use StaticPool for SQLite to avoid connection issues
    poolclass = StaticPool

# Create SQLAlchemy engine
engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    poolclass=poolclass,
    echo=os.getenv("SQL_ECHO", "false").lower() == "true"
)

# Enable foreign keys for SQLite
if DATABASE_URL.startswith("sqlite"):
    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_conn, connection_record):
        """Enable foreign key constraints in SQLite."""
        cursor = dbapi_conn.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

# Create SessionLocal class for database sessions
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create Base class for declarative models
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """
    Database session dependency for FastAPI.

    Yields:
        Session: SQLAlchemy database session

    Example:
        @app.get("/items")
        def get_items(db: Session = Depends(get_db)):
            return db.query(Item).all()
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """
    Initialize the database by creating all tables.

    This function should be called when the application starts to ensure
    all necessary database tables exist. It's safe to call multiple times
    as it only creates tables that don't already exist.

    Example:
        from database import init_db
        from models import database_models  # Import models to register them

        init_db()
    """
    # Import all models to ensure they are registered with Base
    from models import database_models  # noqa: F401

    # Create tables
    Base.metadata.create_all(bind=engine)
    print(f"Database initialized at: {DATABASE_URL}")


def get_db_context() -> Session:
    """
    Get a database session context (for use outside of FastAPI dependency injection).

    Returns:
        Session: SQLAlchemy database session

    Example:
        with get_db_context() as db:
            items = db.query(Item).all()
    """
    return SessionLocal()


def reset_db() -> None:
    """
    Drop all tables and recreate them.

    WARNING: This will delete all data in the database. Use only for testing
    or development purposes.

    Example:
        from database import reset_db

        reset_db()  # Be careful - this deletes all data!
    """
    from models import database_models  # noqa: F401

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    print(f"Database reset at: {DATABASE_URL}")


def check_db_connection() -> bool:
    """
    Check if database connection is working.

    Returns:
        bool: True if connection is successful, False otherwise

    Example:
        if check_db_connection():
            print("Database is accessible")
        else:
            print("Database connection failed")
    """
    try:
        with engine.connect() as conn:
            conn.execute("SELECT 1")
        return True
    except Exception as e:
        print(f"Database connection failed: {e}")
        return False
