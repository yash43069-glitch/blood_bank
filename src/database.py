import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv(override=True)

def get_connection():
    password = os.getenv("DB_PASSWORD")
    if password is None:
        raise RuntimeError("DB_PASSWORD is missing. Create a .env file from .env.example.")
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=password,
        database=os.getenv("DB_NAME", "BloodBankDB"),
        connection_timeout=8,
    )
