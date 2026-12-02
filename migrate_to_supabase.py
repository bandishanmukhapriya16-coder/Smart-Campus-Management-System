
import os
import sqlite3
from pathlib import Path

from dotenv import load_dotenv
from supabase import create_client

# Load environment variables
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env", override=True)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SECRET_KEY = os.getenv("SUPABASE_SECRET_KEY")

DATABASE = BASE_DIR / "smart_campus.db"

TABLES = [
    "users",
    "courses",
    "enrollments",
    "attendance",
    "announcements"
]


def migrate():
    if not SUPABASE_URL or not SUPABASE_SECRET_KEY:
        print("ERROR: Supabase URL or secret key is missing in .env")
        return

    if not DATABASE.exists():
        print("ERROR: SQLite database was not found.")
        return

    try:
        supabase = create_client(
            SUPABASE_URL,
            SUPABASE_SECRET_KEY
        )

        connection = sqlite3.connect(DATABASE)
        connection.row_factory = sqlite3.Row

        print("\n===== SMART CAMPUS MIGRATION =====")

        for table in TABLES:
            cursor = connection.execute(
                f'SELECT * FROM "{table}" ORDER BY id'
            )

            records = [
                dict(row)
                for row in cursor.fetchall()
            ]

            print(f"\nMigrating {table}: {len(records)} records")

            if records:
                supabase.table(table).upsert(
                    records,
                    on_conflict="id"
                ).execute()

            # Verify destination record count
            result = supabase.table(table).select("id").execute()
            destination_count = len(result.data)

            print("SQLite records:", len(records))
            print("Supabase records:", destination_count)

            if destination_count < len(records):
                raise Exception(
                    f"Record verification failed for {table}"
                )

        connection.close()

        print("\n===== MIGRATION COMPLETED =====")
        print("All five tables were processed.")
        print("SQLite database was not modified.")

    except Exception as error:
        print("\nMIGRATION FAILED!")
        print("Error:", error)
        print("Correct the issue before trying again.")


if __name__ == "__main__":
    migrate()
