"""Fetch and display records from the collaborative platform schema."""

import os
import sys

import psycopg2
from dotenv import load_dotenv
from psycopg2 import OperationalError
from psycopg2.extras import RealDictCursor


def get_connection_config():
    """Return either DATABASE_URL or individual connection settings."""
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
    """Connect to PostgreSQL and use dict-like rows for easier display."""
    config = get_connection_config()
    try:
        if isinstance(config, str):
            return psycopg2.connect(config, cursor_factory=RealDictCursor)
        return psycopg2.connect(**config, cursor_factory=RealDictCursor)
    except OperationalError as error:
        print("Could not connect to PostgreSQL.")
        print(f"Reason: {error}")
        sys.exit(1)


def print_records(title, records):
    """Print query results in a simple readable format."""
    print(f"\n{title}")
    print("-" * len(title))

    if not records:
        print("No records found.")
        return

    for record in records:
        for key, value in record.items():
            print(f"{key}: {value}")
        print()


def main():
    load_dotenv()

    with connect() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                  u.email AS owner_email,
                  w.name AS workspace_name,
                  r.name AS repository_name,
                  r.default_branch,
                  f.path AS file_path,
                  f.language,
                  f.updated_at AS file_updated_at
                FROM users u
                JOIN workspaces w ON w.owner_id = u.id
                JOIN repositories r ON r.workspace_id = w.id
                JOIN files f ON f.repository_id = r.id
                ORDER BY w.name, r.name, f.path;
                """
            )
            platform_records = cursor.fetchall()

            cursor.execute(
                """
                SELECT
                  f.path AS file_path,
                  s.suggestion_text,
                  s.status,
                  u.email AS suggested_by_email,
                  s.created_at
                FROM ai_suggestions s
                JOIN files f ON f.id = s.file_id
                LEFT JOIN users u ON u.id = s.suggested_by
                ORDER BY s.created_at DESC;
                """
            )
            suggestion_records = cursor.fetchall()

    print_records("Workspace Repository Files", platform_records)
    print_records("AI Suggestions", suggestion_records)


if __name__ == "__main__":
    main()
