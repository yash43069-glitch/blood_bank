
import pandas as pd
from sqlalchemy import text, inspect

def get_tables(connection):
    """Get all table names from Supabase PostgreSQL."""
    inspector = inspect(connection)
    return inspector.get_table_names(schema="public")


def get_columns(connection, table_name):
    """Get table column information."""
    inspector = inspect(connection)

    return inspector.get_columns(
        table_name,
        schema="public"
    )


def read_table(connection, table_name, limit=5000):
    """Read records from a PostgreSQL table."""

    tables = get_tables(connection)

    if table_name not in tables:
        raise ValueError(f"Unknown table: {table_name}")

    query = text(
        f'SELECT * FROM public."{table_name}" LIMIT :limit'
    )

    return pd.read_sql(
        query,
        connection,
        params={"limit": limit}
    )


def count_rows(connection, table_name):
    """Count records in a table."""

    tables = get_tables(connection)

    if table_name not in tables:
        raise ValueError(f"Unknown table: {table_name}")

    query = text(
        f'SELECT COUNT(*) FROM public."{table_name}"'
    )

    return connection.execute(query).scalar()


def find_table(tables, keywords):
    """Find a table using partial name matching."""
    return next(
        (
            table for table in tables
            if any(
                keyword.lower() in table.lower()
                for keyword in keywords
            )
        ),
        None
    )
