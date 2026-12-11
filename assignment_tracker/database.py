import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "tracker.db")

SUBJECTS = [
    "Mathematics",
    "Science",
    "English",
    "History",
    "Geography",
    "Computer Science",
    "Physics",
    "Chemistry",
    "Biology",
    "Art",
    "Music",
    "Physical Education",
    "Other",
]


def get_db():
    """Open a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # access columns by name
    return conn


def init_db():
    """Create the assignments table if it doesn't exist."""
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS assignments (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            title        TEXT    NOT NULL,
            subject      TEXT    NOT NULL,
            description  TEXT,
            due_date     TEXT    NOT NULL,
            is_done      INTEGER DEFAULT 0,
            created_at   TEXT    DEFAULT (datetime('now'))
        )
    """)
    conn.commit()
    conn.close()


def get_all_assignments():
    """Return all assignments ordered by due date (soonest first)."""
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM assignments ORDER BY is_done ASC, due_date ASC"
    ).fetchall()
    conn.close()
    return rows


def get_assignment(id):
    """Return a single assignment by id."""
    conn = get_db()
    row = conn.execute(
        "SELECT * FROM assignments WHERE id = ?", (id,)
    ).fetchone()
    conn.close()
    return row


def add_assignment(title, subject, description, due_date):
    """Insert a new assignment row."""
    conn = get_db()
    conn.execute(
        "INSERT INTO assignments (title, subject, description, due_date) VALUES (?, ?, ?, ?)",
        (title, subject, description, due_date),
    )
    conn.commit()
    conn.close()


def update_assignment(id, title, subject, description, due_date):
    """Update an existing assignment's fields."""
    conn = get_db()
    conn.execute(
        """UPDATE assignments
           SET title = ?, subject = ?, description = ?, due_date = ?
           WHERE id = ?""",
        (title, subject, description, due_date, id),
    )
    conn.commit()
    conn.close()


def toggle_done(id):
    """Flip the is_done flag for an assignment."""
    conn = get_db()
    row = conn.execute(
        "SELECT is_done FROM assignments WHERE id = ?", (id,)
    ).fetchone()
    if row:
        new_status = 0 if row["is_done"] else 1
        conn.execute(
            "UPDATE assignments SET is_done = ? WHERE id = ?", (new_status, id)
        )
        conn.commit()
    conn.close()


def delete_assignment(id):
    """Delete an assignment by id."""
    conn = get_db()
    conn.execute("DELETE FROM assignments WHERE id = ?", (id,))
    conn.commit()
    conn.close()


def get_stats():
    """Return counts: total, pending, done, overdue."""
    conn = get_db()
    total   = conn.execute("SELECT COUNT(*) FROM assignments").fetchone()[0]
    done    = conn.execute("SELECT COUNT(*) FROM assignments WHERE is_done = 1").fetchone()[0]
    pending = conn.execute("SELECT COUNT(*) FROM assignments WHERE is_done = 0").fetchone()[0]
    overdue = conn.execute(
        "SELECT COUNT(*) FROM assignments WHERE is_done = 0 AND due_date < date('now')"
    ).fetchone()[0]
    conn.close()
    return {"total": total, "done": done, "pending": pending, "overdue": overdue}
