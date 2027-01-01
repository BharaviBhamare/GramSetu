
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine, text
from sqlalchemy.orm import sessionmaker


# Project root: C:\VYOM\GramSetu
PROJECT_ROOT = Path(__file__).resolve().parents[3]

# Add project root before importing database models
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# Load environment variables (existing env vars take precedence in production)
ENV_FILE = PROJECT_ROOT / "database" / ".env"
if ENV_FILE.exists():
    load_dotenv(ENV_FILE, override=False)


# PostgreSQL configuration: prefer DATABASE_URL in production, fallback to DB_* vars
RAW_DATABASE_URL = os.getenv("DATABASE_URL")

if RAW_DATABASE_URL:
    if RAW_DATABASE_URL.startswith("postgres://"):
        DATABASE_URL = RAW_DATABASE_URL.replace(
            "postgres://", "postgresql+psycopg://", 1
        )
    elif RAW_DATABASE_URL.startswith("postgresql://"):
        DATABASE_URL = RAW_DATABASE_URL.replace(
            "postgresql://", "postgresql+psycopg://", 1
        )
    else:
        DATABASE_URL = RAW_DATABASE_URL
else:
    DB_USER = os.getenv("DB_USER", "postgres")
    DB_PASSWORD = os.getenv("DB_PASSWORD")
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = int(os.getenv("DB_PORT", "5432"))
    DB_NAME = os.getenv("DB_NAME", "gramsetu_db")

    if not DB_PASSWORD:
        raise RuntimeError(
            "Database password is missing. Check database/.env or DATABASE_URL"
        )

    # SQLAlchemy connection
    DATABASE_URL = URL.create(
        drivername="postgresql+pg8000",
        username=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
    )

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    echo=False,
)


# Database sessions
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)


# FastAPI database dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Database connection check
def check_database_connection():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return True
    except Exception as error:
        print("Database connection error:", error)
        return False


# Import SQLAlchemy Base
from database.models.base import Base


__all__ = [
    "engine",
    "SessionLocal",
    "get_db",
    "check_database_connection",
    "Base",
]
