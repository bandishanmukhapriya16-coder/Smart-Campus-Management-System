
import sqlite3
from pathlib import Path

DATABASE = Path(__file__).resolve().parent / "smart_campus.db"

connection = sqlite3.connect(DATABASE)
connection.row_factory = sqlite3.Row
cursor = connection.cursor()

print("\n===== COURSE DUPLICATE CHECK =====")

columns = [
    row["name"]
    for row in cursor.execute("PRAGMA table_info(courses)")
]

print("\nCOURSE TABLE COLUMNS:")
print(columns)

name_column = (
    "course_name" if "course_name" in columns
    else "name" if "name" in columns
    else None
)

code_column = (
    "course_code" if "course_code" in columns
    else "code" if "code" in columns
    else None
)

if not name_column:
    print("\nCould not identify the course name column.")
else:
    print("\nREPEATED COURSE NAMES:")

    query = f"""
        SELECT TRIM("{name_column}") AS course_name,
               COUNT(*) AS total
        FROM courses
        GROUP BY LOWER(TRIM("{name_column}"))
        HAVING COUNT(*) > 1
        ORDER BY total DESC
    """

    duplicates = cursor.execute(query).fetchall()

    if not duplicates:
        print("No duplicate course names found.")
    else:
        for row in duplicates:
            print(f'{row["course_name"]} - {row["total"]} records')

    print("\nALL COURSE RECORDS:")

    selected_columns = ["id", name_column]

    if code_column:
        selected_columns.append(code_column)

    if "instructor" in columns:
        selected_columns.append("instructor")

    query = "SELECT " + ", ".join(
        f'"{column}"' for column in selected_columns
    ) + ' FROM courses ORDER BY "' + name_column + '"'

    for row in cursor.execute(query).fetchall():
        print(dict(row))

connection.close()

print("\n===== CHECK COMPLETED =====")
