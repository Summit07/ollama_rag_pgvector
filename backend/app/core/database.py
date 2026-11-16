import logging
from typing import Generator
from app.core.config import settings

logger = logging.getLogger(__name__)

try:
    from sqlalchemy import create_engine, text
    from sqlalchemy.orm import declarative_base, sessionmaker, Session

    engine = create_engine(
        settings.get_database_url(),
        pool_pre_ping=True,
        pool_size=10,
        max_overflow=20,
    )
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base = declarative_base()
    HAS_SQLALCHEMY = True
except ImportError:
    HAS_SQLALCHEMY = False
    engine = None
    SessionLocal = None
    Base = object
    Session = None
    logger.warning("SQLAlchemy not installed. Please run: pip install -r requirements.txt")


def get_db():
    """Dependency that provides a transactional database session."""
    if not HAS_SQLALCHEMY or SessionLocal is None:
        raise RuntimeError("Database driver not installed. Please run: pip install -r requirements.txt")
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """
    Initialize pgvector extension and create tables if they do not exist.
    Matches Laravel's migration schema.
    """
    if not HAS_SQLALCHEMY or engine is None:
        logger.warning("Skipping DB initialization: SQLAlchemy is not installed.")
        return

    try:
        from app.models.document import Document  # Ensure Document model is registered with Base.metadata
        with engine.connect() as conn:
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
            conn.commit()
            logger.info("pgvector extension verified or created.")
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables initialized successfully.")
    except Exception as e:
        logger.warning(
            f"Could not initialize database automatically on startup: {e}. "
            "Please ensure PostgreSQL with pgvector is running."
        )
