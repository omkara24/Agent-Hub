
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Locate the AgentHub project directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Create local storage directory
DATABASE_DIR = BASE_DIR / "storage"
DATABASE_DIR.mkdir(parents=True, exist_ok=True)

# SQLite database location
DATABASE_PATH = DATABASE_DIR / "agenthub.db"

DATABASE_URL = f"sqlite:///{DATABASE_PATH.as_posix()}"

# Initialize database engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# Create database sessions
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base class for database models
Base = declarative_base()


# Database session dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
