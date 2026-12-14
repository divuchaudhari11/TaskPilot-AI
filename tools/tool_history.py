
import time
from functools import wraps

from database.db import get_connection


def save_tool_history(
    tool_name,
    user_request,
    status,
    result="",
    duration_ms=0
):
    """Save AI tool execution details in database."""

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO tool_history
        (tool_name, user_request, status, result, duration_ms)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            tool_name,
            user_request,
            status,
            str(result),
            duration_ms
        )
    )

    conn.commit()
    conn.close()


def get_tool_history(limit=50):
    """Get recent tool execution history."""

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT * FROM tool_history
        ORDER BY executed_at DESC, id DESC
        LIMIT ?
        """,
        (limit,)
    )

    history = cursor.fetchall()
    conn.close()

    return [dict(item) for item in history]


def clear_tool_history():
    """Delete all tool execution history."""

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM tool_history")

    conn.commit()
    conn.close()

    return "Tool history cleared successfully."


def create_logged_tool(tool_function, user_request):
    """Wrap a tool and record its execution time."""

    @wraps(tool_function)
    def wrapper(*args, **kwargs):

        tool_name = tool_function.__name__
        start_time = time.perf_counter()

        try:
            result = tool_function(*args, **kwargs)

            duration_ms = (
                time.perf_counter() - start_time
            ) * 1000

            status = "Success"

            if isinstance(result, str) and result.strip().lower().startswith(
                ("error:", "failed:")
            ):
                status = "Failed"

            try:
                save_tool_history(
                    tool_name,
                    user_request,
                    status,
                    result,
                    duration_ms
                )
            except Exception as log_error:
                print(f"History logging error: {log_error}")

            return result

        except Exception as error:

            duration_ms = (
                time.perf_counter() - start_time
            ) * 1000

            try:
                save_tool_history(
                    tool_name,
                    user_request,
                    "Failed",
                    str(error),
                    duration_ms
                )
            except Exception as log_error:
                print(f"History logging error: {log_error}")

            raise

    return wrapper

def get_tool_analytics():
    """Get overall tool execution analytics."""

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            COUNT(*) AS total_executions,
            SUM(CASE WHEN status = 'Success' THEN 1 ELSE 0 END)
                AS successful,
            SUM(CASE WHEN status = 'Failed' THEN 1 ELSE 0 END)
                AS failed,
            AVG(duration_ms) AS average_duration
        FROM tool_history
    """)

    summary = dict(cursor.fetchone())

    cursor.execute("""
        SELECT tool_name, COUNT(*) AS usage_count
        FROM tool_history
        GROUP BY tool_name
        ORDER BY usage_count DESC, tool_name ASC
    """)

    tool_usage = [
        dict(row) for row in cursor.fetchall()
    ]

    cursor.execute("""
        SELECT
            DATE(executed_at) AS execution_date,
            COUNT(*) AS total
        FROM tool_history
        GROUP BY DATE(executed_at)
        ORDER BY execution_date ASC
    """)

    daily_usage = [
        dict(row) for row in cursor.fetchall()
    ]

    conn.close()

    summary["total_executions"] = summary["total_executions"] or 0
    summary["successful"] = summary["successful"] or 0
    summary["failed"] = summary["failed"] or 0
    summary["average_duration"] = summary["average_duration"] or 0

    return {
        "summary": summary,
        "tool_usage": tool_usage,
        "daily_usage": daily_usage
    }
