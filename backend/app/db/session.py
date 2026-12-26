"""Database connection. Settings come from the .env file."""
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

load_dotenv(Path(__file__).resolve().parents[3] / ".env")


def database_url():
    if url := os.getenv("DATABASE_URL"):  # the tests use this
        return url
    return (
        f"postgresql+psycopg://{os.environ['POSTGRES_USER']}:{os.environ['POSTGRES_PASSWORD']}"
        f"@localhost:{os.environ['POSTGRES_PORT']}/{os.environ['POSTGRES_DB']}"
    )


class Base(DeclarativeBase):
    pass


engine = create_engine(database_url())
SessionLocal = sessionmaker(engine)


def get_db():
    """One database session per request."""
    with SessionLocal() as session:
        yield session
