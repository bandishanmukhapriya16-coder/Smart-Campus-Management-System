
import sqlite3
from pathlib import Path

db_path = Path(__file__).resolve().parent / "smart_campus.db"
con = sqlite3.connect(db_path)
con.row_factory = sqlite3.Row
cur = con.cursor()

for table in ["enrollments", "attendance"]:
    print(f"\n===== {table.upper()} =====")

    print("Columns:")
    for row in cur.execute(f'PRAGMA table_info("{table}")'):
        print(dict(row))

    print("Foreign keys:")
    for row in cur.execute(f'PRAGMA foreign_key_list("{table}")'):
        print(dict(row))

    print("Existing records:")
    for row in cur.execute(f'SELECT * FROM "{table}"'):
        print(dict(row))

con.close()
