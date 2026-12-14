
from datetime import datetime

from database.db import get_connection


def add_reminder(title: str, reminder_time: str) -> str:
    """Save a reminder after validating its date and time."""

    title = title.strip()
    reminder_time = reminder_time.strip()

    if not title:
        return "Error: Reminder title is required."

    if not reminder_time:
        return "Error: Reminder date and time are required."

    # Validate strict YYYY-MM-DD HH:MM format
    try:
        parsed_time = datetime.strptime(
            reminder_time,
            "%Y-%m-%d %H:%M"
        )

        if parsed_time.strftime("%Y-%m-%d %H:%M") != reminder_time:
            return (
                "Error: Invalid date/time format. "
                "Use YYYY-MM-DD HH:MM, for example "
                "2026-12-14 10:00."
            )

    except ValueError:
        return (
            "Error: Invalid date or time. "
            "Use YYYY-MM-DD HH:MM, for example "
            "2026-12-14 10:00."
        )

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id FROM reminders
        WHERE LOWER(TRIM(title)) = LOWER(?)
        AND reminder_time = ?
        """,
        (title, reminder_time)
    )

    existing_reminder = cursor.fetchone()

    if existing_reminder:
        reminder_id = existing_reminder["id"]
        conn.close()

        return (
            f"Duplicate reminder detected. "
            f"Existing Reminder ID: {reminder_id}. "
            f"No new reminder was created."
        )

    cursor.execute(
        """
        INSERT INTO reminders (title, reminder_time)
        VALUES (?, ?)
        """,
        (title, reminder_time)
    )

    reminder_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return (
        f"Reminder created successfully. "
        f"Reminder ID: {reminder_id}"
    )


def get_reminders() -> list:
    """Get all saved reminders."""

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM reminders ORDER BY reminder_time ASC"
    )

    reminders = cursor.fetchall()
    conn.close()

    return [dict(reminder) for reminder in reminders]
