import pandas as pd

def get_tables(connection):
    cursor = connection.cursor()
    try:
        cursor.execute("SHOW TABLES")
        return [row[0] for row in cursor.fetchall()]
    finally:
        cursor.close()

def get_columns(connection, table_name):
    available = set(get_tables(connection))
    if table_name not in available:
        raise ValueError("Unknown table")
    cursor = connection.cursor()
    try:
        cursor.execute(f"SHOW COLUMNS FROM `{table_name}`")
        return cursor.fetchall()
    finally:
        cursor.close()

def read_table(connection, table_name, limit=5000):
    available = set(get_tables(connection))
    if table_name not in available:
        raise ValueError("Unknown table")
    cursor = connection.cursor()
    try:
        cursor.execute(f"SELECT * FROM `{table_name}` LIMIT %s", (limit,))
        rows = cursor.fetchall()
        columns = [item[0] for item in cursor.description]
        return pd.DataFrame(rows, columns=columns)
    finally:
        cursor.close()

def count_rows(connection, table_name):
    available = set(get_tables(connection))
    if table_name not in available:
        raise ValueError("Unknown table")
    cursor = connection.cursor()
    try:
        cursor.execute(f"SELECT COUNT(*) FROM `{table_name}`")
        return cursor.fetchone()[0]
    finally:
        cursor.close()

def find_table(tables, keywords):
    return next((t for t in tables if any(k in t.lower() for k in keywords)), None)
