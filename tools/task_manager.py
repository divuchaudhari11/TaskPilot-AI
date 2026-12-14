
from database.db import get_connection


def add_task(title: str, description: str = "") -> str:
    """Add a new task to the database."""

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO tasks (title, description) VALUES (?, ?)",
        (title, description)
    )

    task_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return f"Task added successfully. Task ID: {task_id}"


def get_tasks() -> list:
    """Get all saved tasks."""

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM tasks ORDER BY id DESC")
    tasks = cursor.fetchall()

    conn.close()

    return [dict(task) for task in tasks]


def complete_task(task_id: int) -> str:
    """Mark a task as completed."""

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE tasks SET status = 'Completed' WHERE id = ?",
        (task_id,)
    )

    updated = cursor.rowcount
    conn.commit()
    conn.close()

    if updated:
        return f"Task {task_id} marked as completed."

    return f"Task {task_id} not found."
