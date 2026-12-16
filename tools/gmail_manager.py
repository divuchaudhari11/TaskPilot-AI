
import base64
from email.mime.text import MIMEText

from googleapiclient.discovery import build
from tools.google_auth import get_google_credentials


def get_gmail_service():
    """Create Gmail API service using connected Google credentials."""
    credentials = get_google_credentials()

    if not credentials:
        return None

    return build(
        "gmail",
        "v1",
        credentials=credentials,
        cache_discovery=False
    )


def search_gmail_messages(query: str, max_results: int = 10):
    """Search Gmail messages using a Gmail search query."""
    service = get_gmail_service()

    if not service:
        return "Error: Connect your Google account first."

    try:
        if not 1 <= max_results <= 20:
            return "Error: max_results must be between 1 and 20."

        result = service.users().messages().list(
            userId="me",
            q=query,
            maxResults=max_results
        ).execute()

        messages = result.get("messages", [])

        if not messages:
            return "No matching Gmail messages found."

        output = []

        for message in messages:
            details = service.users().messages().get(
                userId="me",
                id=message["id"],
                format="metadata",
                metadataHeaders=["From", "Subject", "Date"]
            ).execute()

            headers = details.get("payload", {}).get("headers", [])
            header_map = {
                item["name"].lower(): item["value"]
                for item in headers
            }

            output.append(
                f"From: {header_map.get('from', 'Unknown')}\n"
                f"Subject: {header_map.get('subject', 'No subject')}\n"
                f"Date: {header_map.get('date', 'Unknown')}\n"
                f"Snippet: {details.get('snippet', '')}"
            )

        return "\n\n---\n\n".join(output)

    except Exception as error:
        return f"Error: Could not search Gmail: {error}"


def create_gmail_draft(to: str, subject: str, body: str):
    """Create a Gmail draft. This function does not send the email."""
    service = get_gmail_service()

    if not service:
        return "Error: Connect your Google account first."

    try:
        if not to.strip() or "@" not in to:
            return "Error: Please provide a valid recipient email address."

        if not subject.strip():
            return "Error: Email subject cannot be empty."

        if not body.strip():
            return "Error: Email body cannot be empty."

        message = MIMEText(body)
        message["to"] = to.strip()
        message["subject"] = subject.strip()

        encoded_message = base64.urlsafe_b64encode(
            message.as_bytes()
        ).decode()

        draft = service.users().drafts().create(
            userId="me",
            body={
                "message": {
                    "raw": encoded_message
                }
            }
        ).execute()

        return (
            "Success: Gmail draft created.\n"
            f"To: {to}\n"
            f"Subject: {subject}\n"
            f"Draft ID: {draft.get('id')}\n"
            "The email has NOT been sent. Review it in Gmail before sending."
        )

    except Exception as error:
        return f"Error: Could not create Gmail draft: {error}"
