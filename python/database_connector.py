import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row


# Load environment variables from the project root
BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")


def get_connection():
    """Establish a read-only connection to the OpsPilot database."""

    return psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        connect_timeout=10,
        options="-c default_transaction_read_only=on",
        row_factory=dict_row
    )


def test_connection():
    """Verify PostgreSQL connectivity."""

    try:
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT
                        current_database() AS database_name,
                        current_user AS username,
                        current_setting('transaction_read_only') AS read_only;
                """)

                result = cursor.fetchone()

                print("PostgreSQL connection successful!")
                print(f"Database: {result['database_name']}")
                print(f"User: {result['username']}")
                print(f"Read-only mode: {result['read_only']}")

    except psycopg.Error as error:
        print(f"Database connection failed: {error}")
        raise SystemExit(1)


if __name__ == "__main__":
    test_connection()