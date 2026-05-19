git"""Create schema objects and insert beginner-friendly sample data."""

import os
import sys
from pathlib import Path

import psycopg2
from dotenv import load_dotenv
from psycopg2 import OperationalError, sql


ROOT_DIR = Path(__file__).resolve().parent
SCHEMA_FILE = ROOT_DIR / "schema.sql"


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
    """Connect to PostgreSQL and exit cleanly if the connection fails."""
    config = get_connection_config()
    try:
        if isinstance(config, str):
            return psycopg2.connect(config)
        return psycopg2.connect(**config)
    except OperationalError as error:
        print("Could not connect to PostgreSQL.")
        print(f"Reason: {error}")
        sys.exit(1)


def run_schema(cursor):
    """Run schema.sql to create tables, indexes, triggers, and sample rows."""
    schema_sql = SCHEMA_FILE.read_text(encoding="utf-8")
    cursor.execute(schema_sql)


def insert_extra_test_data(cursor):
    """Add one extra repository, file, and suggestion from Python code."""
    cursor.execute(
        """
        INSERT INTO repositories (workspace_id, name, default_branch, is_private)
        SELECT id, %s, %s, %s
        FROM workspaces
        WHERE slug = %s
        ON CONFLICT (workspace_id, name) DO NOTHING
        RETURNING id;
        """,
        ("docs-site", "main", False, "research-lab"),
    )
    repository_row = cursor.fetchone()

    if repository_row:
        repository_id = repository_row[0]
    else:
        cursor.execute(
            """
            SELECT r.id
            FROM repositories r
            JOIN workspaces w ON w.id = r.workspace_id
            WHERE w.slug = %s AND r.name = %s;
            """,
            ("research-lab", "docs-site"),
        )
        repository_id = cursor.fetchone()[0]

    cursor.execute(
        """
        INSERT INTO files (repository_id, path, language, content, created_by)
        SELECT %s, %s, %s, %s, u.id
        FROM users u
        WHERE u.email = %s
        ON CONFLICT (repository_id, path) DO UPDATE
        SET content = EXCLUDED.content,
            language = EXCLUDED.language
        RETURNING id;
        """,
        (
            repository_id,
            "README.md",
            "markdown",
            "# Docs Site\n\nWelcome to the collaborative docs site.",
            "ada@example.com",
        ),
    )
    file_id = cursor.fetchone()[0]

    suggestion_text = "Add a quickstart section for new contributors."
    cursor.execute(
        """
        INSERT INTO ai_suggestions (file_id, suggested_by, suggestion_text, status)
        SELECT %s, u.id, %s, %s
        FROM users u
        WHERE u.email = %s
          AND NOT EXISTS (
            SELECT 1
            FROM ai_suggestions existing
            WHERE existing.file_id = %s
              AND existing.suggestion_text = %s
          );
        """,
        (
            file_id,
            suggestion_text,
            "pending",
            "grace@example.com",
            file_id,
            suggestion_text,
        ),
    )


def print_table_counts(cursor):
    """Print row counts for each core table."""
    for table_name in ["users", "workspaces", "repositories", "files", "ai_suggestions"]:
        cursor.execute(sql.SQL("SELECT COUNT(*) FROM {};").format(sql.Identifier(table_name)))
        count = cursor.fetchone()[0]
        print(f"{table_name}: {count} row(s)")


def main():
    load_dotenv()

    with connect() as connection:
        with connection.cursor() as cursor:
            run_schema(cursor)
            insert_extra_test_data(cursor)
            connection.commit()
            print("Schema created and test data inserted.")
            print_table_counts(cursor)


if __name__ == "__main__":
    main()
