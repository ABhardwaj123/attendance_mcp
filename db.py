import sqlite3
from pathlib import Path

#__file__ represents db.py
#.parent returns directory containing db.py
#finding path by joining it with /attendance.db
DB_PATH = Path(__file__).parent / "attendance.db"


#SQLite return query results as tuples
SCHEMA = """
CREATE TABLE IF NOT EXISTS courses(
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE COLLATE NOCASE,
    total INTEGER NOT NULL,
    held INTEGER NOT NULL,
    attended INTEGER NOT NULL,
    required_percent INTEGER NOT NULL DEFAULT 75
)
"""

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    #setting row_factory to sqlite3.Row allows you to access columns using their names instead of just their indices
    conn.row_factory = sqlite3.Row
    conn.execute(SCHEMA)   # no-op if the table already exists
    return conn

def init_db():
    get_conn().close()


def add_course(name, total, held, attended, required_percent=75):
    name = name.strip()
    conn = get_conn()

    try:
        with conn:
            conn.execute(
                """
                INSERT into courses (name, total, held, attended, required_percent)
                VALUES (? , ? , ? , ? , ?)
                """, (name , total , held , attended , required_percent)
            )
    except sqlite3.IntegrityError:
        raise ValueError(f"Course '{name}' already exists")
    finally:
        conn.close()



def get_course(name):
    conn = get_conn()
    row = conn.execute(
        "SELECT * FROM courses WHERE name = ?", (name.strip(),)
    ).fetchone()
    conn.close()
    return dict(row) if row else None



def update_counts(name , held , attended):

    conn = get_conn()
    with conn:
        cur = conn.execute(
            "UPDATE courses SET held = ?, attended = ? WHERE name = ?",
            (held, attended, name.strip()),
        )
    changed = cur.rowcount  # number of rows updated; 0 means no such course
    conn.close()
    if changed == 0:
        raise ValueError(f"Course '{name}' not found. Add it first.")




def update_limits(name , total , required_percent):
    conn = get_conn()
    with conn:
        cur = conn.execute(
            "UPDATE courses SET total = ?, required_percent = ? WHERE name = ?",
            (total, required_percent, name.strip()),
        )
    changed = cur.rowcount
    conn.close()
    if changed == 0:
        raise ValueError(f"Course '{name}' not found. Add it first.")