
from datetime import datetime
from zoneinfo import ZoneInfo

from apscheduler.schedulers.background import BackgroundScheduler

from database.db import get_connection


_scheduler = None

INDIA_TIMEZONE = ZoneInfo("Asia/Kolkata")


def initialize_notification_table():
    """Create notification table if it does not exist."""

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reminder_notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            title_key TEXT NOT NULL,
            reminder_time TEXT NOT NULL,
            notified_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_read INTEGER DEFAULT 0,
            UNIQUE(title_key, reminder_time)
        )
    """)

    conn.commit()
    conn.close()


def check_due_reminders():
    """Find due reminders using Indian Standard Time."""

    conn = get_connection()
    cursor = conn.cursor()

    current_time = datetime.now(
        INDIA_TIMEZONE
    ).strftime("%Y-%m-%d %H:%M")

    cursor.execute("""
        SELECT id, title, reminder_time
        FROM reminders
        WHERE status = 'Pending'
        AND reminder_time <= ?
    """, (current_time,))

    due_reminders = cursor.fetchall()

    for reminder in due_reminders:
        title = reminder["title"].strip()
        title_key = title.casefold()

        cursor.execute("""
            INSERT OR IGNORE INTO reminder_notifications
            (title, title_key, reminder_time)
            VALUES (?, ?, ?)
        """, (
            title,
            title_key,
            reminder["reminder_time"]
        ))

    conn.commit()
    conn.close()


def start_scheduler():
    """Start the background reminder scheduler only once."""

    global _scheduler

    if _scheduler is not None and _scheduler.running:
        return

    initialize_notification_table()

    _scheduler = BackgroundScheduler(
        timezone=INDIA_TIMEZONE
    )

    _scheduler.add_job(
        check_due_reminders,
        trigger="interval",
        seconds=10,
        id="reminder_checker",
        max_instances=1,
        coalesce=True
    )

    _scheduler.start()


def get_unread_notifications():
    """Return all unread reminder notifications."""

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM reminder_notifications
        WHERE is_read = 0
        ORDER BY reminder_time ASC
    """)

    notifications = cursor.fetchall()
    conn.close()

    return [dict(item) for item in notifications]


def mark_notification_read(notification_id: int):
    """Mark a notification as read."""

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE reminder_notifications
        SET is_read = 1
        WHERE id = ?
    """, (notification_id,))

    conn.commit()
    conn.close()
