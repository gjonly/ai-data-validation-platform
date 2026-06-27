"""
db_loader.py
Handles SQLAlchemy connections to source and reporting databases.
Supports PostgreSQL (prod) and SQLite (local dev/testing).
"""

import pandas as pd
from sqlalchemy import create_engine, inspect, text
from config import SOURCE_DB_URL, REPORTING_DB_URL


def get_engine(db_url: str):
    """Create and return a SQLAlchemy engine."""
    return create_engine(db_url)


def list_tables(db_url: str) -> list[str]:
    """Return list of table names in the given database."""
    engine = get_engine(db_url)
    inspector = inspect(engine)
    return inspector.get_table_names()


def load_table(db_url: str, table_name: str) -> pd.DataFrame:
    """Load an entire table into a DataFrame."""
    engine = get_engine(db_url)
    with engine.connect() as conn:
        df = pd.read_sql_table(table_name, conn)
    return df


def run_query(db_url: str, query: str) -> pd.DataFrame:
    """Run a raw SQL query and return results as DataFrame."""
    engine = get_engine(db_url)
    with engine.connect() as conn:
        df = pd.read_sql(text(query), conn)
    return df


def get_row_count(db_url: str, table_name: str) -> int:
    """Return row count for a specific table."""
    result = run_query(db_url, f"SELECT COUNT(*) AS cnt FROM {table_name}")
    return int(result["cnt"].iloc[0])


def test_connection(db_url: str) -> tuple[bool, str]:
    """Test DB connection. Returns (success: bool, message: str)."""
    try:
        engine = get_engine(db_url)
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True, "Connection successful"
    except Exception as e:
        return False, str(e)
