
import sqlite3
import shutil
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "smart_campus.db"

# 1. Create a backup before making any changes
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
BACKUP_PATH = BASE_DIR / f"smart_campus_backup_{timestamp}.db"

if not DB_PATH.exists():
    raise FileNotFoundError("smart_campus.db was not found!")

shutil.copy2(DB_PATH, BACKUP_PATH)
print(f"Backup created: {BACKUP_PATH.name}")

con = sqlite3.connect(DB_PATH)

try:
    cur = con.cursor()

    # 2. Find the original course ID for each course code
    cur.execute("""
        SELECT code, MIN(id)
        FROM courses
        GROUP BY code
    """)
    canonical_courses = dict(cur.fetchall())

    # Do not continue if course codes are missing
    if not canonical_courses or any(
        code is None or str(code).strip() == ""
        for code in canonical_courses
    ):
        raise ValueError("Missing course codes. No cleanup was performed.")

    # 3. Build a mapping from duplicate IDs to original IDs
    cur.execute("SELECT id, code FROM courses ORDER BY id")
    all_courses = cur.fetchall()

    course_id_map = {}

    for course_id, code in all_courses:
        canonical_id = canonical_courses[code]

        if course_id != canonical_id:
            course_id_map[course_id] = canonical_id

    print("\nDuplicate course records to clean:", len(course_id_map))

    # 4. Check that every referenced course exists
    for table in ("enrollments", "attendance"):
        cur.execute(f"""
            SELECT DISTINCT course_id
            FROM {table}
            WHERE course_id IS NOT NULL
        """)

        referenced_ids = {row[0] for row in cur.fetchall()}
        existing_ids = {row[0] for row in all_courses}

        missing_ids = referenced_ids - existing_ids

        if missing_ids:
            raise ValueError(
                f"{table} contains unknown course IDs: {missing_ids}"
            )

    # 5. Remap enrollment and attendance records
    for old_id, new_id in course_id_map.items():
        cur.execute(
            "UPDATE enrollments SET course_id = ? WHERE course_id = ?",
            (new_id, old_id)
        )

        cur.execute(
            "UPDATE attendance SET course_id = ? WHERE course_id = ?",
            (new_id, old_id)
        )

    # 6. Delete duplicate course rows only
    for old_id in course_id_map:
        cur.execute(
            "DELETE FROM courses WHERE id = ?",
            (old_id,)
        )

    # 7. Ensure course codes cannot be duplicated again
    cur.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_courses_code_unique
        ON courses(code)
    """)

    # 8. Verify the final course records
    cur.execute("""
        SELECT id, name, code, instructor, credits
        FROM courses
        ORDER BY id
    """)

    remaining_courses = cur.fetchall()

    if len(remaining_courses) != len(canonical_courses):
        raise RuntimeError("Course count verification failed.")

    con.commit()

    print("\n===== CLEANUP SUCCESSFUL =====")
    print("Remaining courses:", len(remaining_courses))

    for course in remaining_courses:
        print(course)

    for table in ("enrollments", "attendance"):
        cur.execute(f"SELECT COUNT(*) FROM {table}")
        print(f"{table.capitalize()} records preserved:", cur.fetchone()[0])

    print("\nUnique course-code index created successfully.")

except Exception as error:
    con.rollback()
    print("\nCLEANUP FAILED:", error)
    print("Changes were rolled back.")
    print("Your backup is available:", BACKUP_PATH.name)
    raise

finally:
    con.close()
