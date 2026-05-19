"""Test a PostgreSQL connection using environment variables."""

import os
import sys

import psycopg2
from dotenv import load_dotenv
from psycopg2 import OperationalError


def get_connection_config():
    """Return either DATABASE_URL or a dictionary of PostgreSQL settings."""
    database_url = os.getenv("DATABASE_URL")
    if database_url:
        return database_url

    return {
        "host": os.getenv("PGHOST"),
        "port": os.getenv("PGPORT", "5432"),
        "dbname": os.getenv("PGDATABASE"),
        "user": os.getenv("PGUSER"),
        "password": os.getenv("PGPASSWORD"),
        "sslmode": os.getenv("PGSSLMODE", "require"),
    }


def connect():
    """Create a PostgreSQL connection with clear error handling."""
    config = get_connection_config()
    try:
        if isinstance(config, str):
            return psycopg2.connect(config)
        return psycopg2.connect(**config)
    except OperationalError as error:
        print("Could not connect to PostgreSQL.")
        print(f"Reason: {error}")
        sys.exit(1)


def main():
    load_dotenv()

    with connect() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT version();")
            version = cursor.fetchone()[0]

    print("Connection successful.")
    print(f"PostgreSQL version: {version}")


if __name__ == "__main__":
    main()
