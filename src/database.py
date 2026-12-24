
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv(override=True)

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL missing from .env")

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)

def get_connection():
    """Return an active PostgreSQL connection."""
    return engine.connect()

def test_connection():
    """Verify Supabase PostgreSQL connectivity."""
    with get_connection() as connection:
        result = connection.execute(text("SELECT version()"))
        return result.fetchone()[0]
