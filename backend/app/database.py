"""Database session management with SQLModel and Neon Serverless PostgreSQL.

Uses NullPool for serverless environment to avoid stale connections.
Supports SQLite for local testing.
"""

from sqlmodel import create_engine, Session, SQLModel
from sqlalchemy.pool import NullPool, StaticPool
from app.config import config


# Determine engine configuration based on database type
is_sqlite = config.DATABASE_URL.startswith("sqlite://")

if is_sqlite:
    # SQLite configuration for local testing
    engine = create_engine(
        config.DATABASE_URL,
        connect_args={"check_same_thread": False},  # Required for SQLite with FastAPI
        poolclass=StaticPool,  # Use StaticPool for SQLite
        echo=config.APP_ENV == "development",
    )
else:
    # PostgreSQL/Neon configuration with NullPool for serverless
    engine = create_engine(
        config.DATABASE_URL,
        poolclass=NullPool,  # No connection pooling for serverless
        echo=config.APP_ENV == "development",  # Log SQL in development
    )


def init_db() -> None:
    """Initialize the database by creating all tables.

    This should be called once on application startup or via script.
    Creates all tables defined in SQLModel models.
    """
    # Import models to register them with SQLModel metadata
    from app.models.task import Task  # noqa: F401
    SQLModel.metadata.create_all(engine)


def get_db():
    """Dependency for database sessions.

    Yields:
        Session: SQLModel database session.

    Usage:
        @app.get("/endpoint")
        def my_endpoint(db: Session = Depends(get_db)):
            # Use db here
            pass
    """
    with Session(engine) as session:
        yield session
