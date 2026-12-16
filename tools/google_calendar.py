
from datetime import datetime, timedelta, timezone

from googleapiclient.discovery import build

from tools.google_auth import get_google_credentials


def get_calendar_service():
    """Connect to Google Calendar API."""

    credentials = get_google_credentials()

    if not credentials:
        return None

    return build(
        "calendar",
        "v3",
        credentials=credentials,
        cache_discovery=False
    )


def create_calendar_event(
    title: str,
    start_time: str,
    end_time: str,
    description: str = ""
):
    """
    Create a Google Calendar event.

    start_time and end_time must be ISO 8601 timestamps
    with timezone, for example:
    2026-12-20T10:00:00+05:30
    """

    service = get_calendar_service()

    if not service:
        return "Error: Connect your Google account first."

    try:
        start = datetime.fromisoformat(start_time)
        end = datetime.fromisoformat(end_time)

        if start.tzinfo is None or end.tzinfo is None:
            return "Error: Please provide timezone-aware timestamps."

        if end <= start:
            return "Error: End time must be after start time."

        event = {
            "summary": title,
            "description": description,
            "start": {
                "dateTime": start.isoformat()
            },
            "end": {
                "dateTime": end.isoformat()
            }
        }

        created_event = service.events().insert(
            calendarId="primary",
            body=event
        ).execute()

        return (
            "Success: Calendar event created. "
            f"Title: {created_event.get('summary')}. "
            f"Event ID: {created_event.get('id')}"
        )

    except Exception as error:
        return f"Error: Could not create calendar event: {error}"


def get_calendar_events(max_results: int = 10):
    """Get upcoming events from the primary Google Calendar."""

    service = get_calendar_service()

    if not service:
        return "Error: Connect your Google account first."

    try:
        if not 1 <= max_results <= 50:
            return "Error: max_results must be between 1 and 50."

        now = datetime.now(timezone.utc).isoformat()

        result = service.events().list(
            calendarId="primary",
            timeMin=now,
            maxResults=max_results,
            singleEvents=True,
            orderBy="startTime"
        ).execute()

        events = result.get("items", [])

        if not events:
            return "No upcoming calendar events found."

        output = []

        for event in events:
            start = event.get("start", {}).get(
                "dateTime",
                event.get("start", {}).get("date", "")
            )

            output.append(
                f"Title: {event.get('summary', 'Untitled')}\n"
                f"Start: {start}\n"
                f"Description: {event.get('description', 'None')}"
            )

        return "\n\n".join(output)

    except Exception as error:
        return f"Error: Could not retrieve calendar events: {error}"
