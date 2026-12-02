
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "smart_campus.db"


def check_database():
    print("\n===== SMART CAMPUS DATABASE CHECK =====\n")

    if not DATABASE.exists():
        print("ERROR: smart_campus.db was not found!")
        return

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    # Display all database tables
    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        ORDER BY name
    """)

    tables = [row[0] for row in cursor.fetchall()]

    print("DATABASE TABLES:")
    for table in tables:
        print("✔", table)

    # Display record counts without changing anything
    print("\nRECORD COUNTS:")

    for table in tables:
        if table == "sqlite_sequence":
            continue

        cursor.execute(f'SELECT COUNT(*) FROM "{table}"')
        count = cursor.fetchone()[0]
        print(f"{table}: {count}")

    # Display student accounts without password information
    if "users" in tables:
        columns = [
            row[1] for row in
            cursor.execute('PRAGMA table_info("users")').fetchall()
        ]

        if "name" in columns and "email" in columns:
            print("\nREGISTERED USERS:")

            cursor.execute("""
                SELECT name, email
                FROM users
                ORDER BY name
            """)

            for user in cursor.fetchall():
                print(user)

    # Display available courses
    if "courses" in tables:
        columns = [
            row[1] for row in
            cursor.execute('PRAGMA table_info("courses")').fetchall()
        ]

        if "course_name" in columns and "course_code" in columns:
            print("\nCOURSE DETAILS:")

            cursor.execute("""
                SELECT course_name, course_code
                FROM courses
                ORDER BY course_code
            """)

            for course in cursor.fetchall():
                print(course)

    connection.close()

    print("\n===== DATABASE CHECK COMPLETED =====")


if __name__ == "__main__":
    check_database()
