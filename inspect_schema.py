import sqlite3
from pathlib import Path

db = Path("smart_campus.db")
conn = sqlite3.connect(db)
cur = conn.cursor()

tables = ["users", "courses", "enrollments", "attendance", "announcements"]

for table in tables:
    print(f"\n===== {table.upper()} =====")

    cur.execute(f'PRAGMA table_info("{table}")')
    for column in cur.fetchall():
        print("COLUMN:", column[1], "| TYPE:", column[2], "| NOT NULL:", column[3], "| PRIMARY KEY:", column[5])

    cur.execute(f'PRAGMA foreign_key_list("{table}")')
    for fk in cur.fetchall():
        print("FOREIGN KEY:", fk)

print("\n===== USER RECORDS (NO PASSWORDS) =====")
cur.execute("SELECT id, name, email, role FROM users ORDER BY id")
for row in cur.fetchall():
    print(row)

print("\n===== COURSE RECORDS =====")
cur.execute("SELECT * FROM courses ORDER BY id")
for row in cur.fetchall():
    print(row)

conn.close()
