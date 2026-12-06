"""Database connection shared by the ingestion scripts."""

import os

import psycopg
from dotenv import load_dotenv


def connect():
    """Open a database connection using the settings in the .env file."""
    load_dotenv()
    return psycopg.connect(
        host=os.environ.get("POSTGRES_HOST", "127.0.0.1"),
        port=int(os.environ.get("POSTGRES_PORT", "5433")),
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        dbname=os.environ["POSTGRES_DB"],
    )
