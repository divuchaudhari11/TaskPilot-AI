
import sqlite3
from config import DATABASE_PATH


def get_connection():
    """Create and return a database connection."""

    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    """Create all required database tables."""

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reminders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            reminder_time TEXT NOT NULL,
            status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tool_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tool_name TEXT NOT NULL,
            user_request TEXT,
            status TEXT NOT NULL,
            result TEXT,
            executed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            duration_ms REAL DEFAULT 0
        )
    """)

    # Add duration column to an existing database if missing
    cursor.execute("PRAGMA table_info(tool_history)")
    columns = [column["name"] for column in cursor.fetchall()]

    if "duration_ms" not in columns:
        cursor.execute("""
            ALTER TABLE tool_history
            ADD COLUMN duration_ms REAL DEFAULT 0
        """)

    conn.commit()
    conn.close()
