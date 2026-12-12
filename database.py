
import sqlite3
from pathlib import Path

# Store the database inside the CampusPass folder
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "campuspass.db"


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS fest_passes (
            pass_id INTEGER PRIMARY KEY AUTOINCREMENT,
            college_id TEXT UNIQUE NOT NULL,
            student_name TEXT NOT NULL,
            qr_token TEXT UNIQUE NOT NULL,
            sub_event TEXT NOT NULL,
            status TEXT DEFAULT 'UNUSED',
            scanned_at TEXT NULL
        )
    """)

    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    print("CampusPass database created successfully!")
